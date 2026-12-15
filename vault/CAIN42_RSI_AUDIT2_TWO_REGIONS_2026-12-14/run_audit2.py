#!/usr/bin/env python3
"""RSI-AUDIT-2 driver — two hidden-region types: ontology gaps vs cover gaps.

Declared ontology + BOUND-1 cover.  Audit pools:
  CAND  = D \\ union(S_i)            (ontology gap)
  COVER = D \\ cover_probe_indices   (cover gap)
  PORT  = 2 CAND + 2 COVER
Held-out geometries: length band, magnitude band, head, sparse mod-7, two-band.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import audit_regions as R  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402

OUT = REPO / "CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14"
ROWS = OUT / "AUDIT2_ROWS.partial.jsonl"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99911, 99912, 99913)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | \
    set(range(900001, 900041)) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698} | \
    {82163, 77205, 50744, 28810, 26816, 75765, 37755, 68412, 62758, 55641, 23029, 74183,
     59773, 26365, 71315, 85535} | {64037, 71360, 49385, 33759, 74948, 59979, 38600, 55783,
                                    85030, 27256, 37102, 46682} | \
    {33922, 73023, 48562, 85702, 50177, 28652, 77708, 72558, 78753, 42303, 48270, 35402} | \
    {55812, 23704, 42808, 47421, 57536, 51553, 82349, 75047, 30026, 44572, 65761, 23158}
N_TEST = 12
PER_FAM = 16
DECL = O.get_families()
HELD = R.held_families()
FAMS = DECL + HELD
TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]
BAND = [f.name for f in DECL if f.axis == "band"]
GROUPS = {"tail": TAIL, "band": BAND, "coincident": ["COINCIDENT"], "head": ["HEAD_ONLY"]}
W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
DIV_A = {"tail": 0.5, "band": 0.5}
DIV_B = {"tail": 0.75, "band": 0.25}
POLS = ("DP4A", "DP4B", "CAND4A", "CAND4B", "COVER4A", "COVER4B",
        "PORT4A", "PORT4B", "EXT16", "ORACLE1")


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def summarise(rows, fam):
    S = [r for r in rows if r["family"] == fam]
    out = {"n": len(S)}
    for pol in POLS:
        det = sum(1 for r in S if r["arms"][pol]["detected"])
        aud = sum(1 for r in S if r["arms"][pol].get("audit_detected", False))
        fc = sum(1 for r in S if r["arms"][pol]["false_commit"])
        cor = sum(1 for r in S if r["arms"][pol]["correct"])
        out[pol] = {
            "detect_rate": round(det / max(len(S), 1), 6),
            "audit_rate": round(aud / max(len(S), 1), 6),
            "false_rate": round(fc / max(len(S), 1), 6),
            "solve": round(cor / max(len(S), 1), 6),
            "labels": round(st.fmean(r["arms"][pol]["labels"] for r in S), 4) if S else 0.0,
            "ops": round(st.fmean(r["arms"][pol]["ops"] for r in S), 2) if S else 0.0,
        }
    return out


def combine(per_fam, div_weights, cost_weights):
    out = {}
    for pol in POLS:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in GROUPS[g])
                  for g, w in div_weights.items())
        fc = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in GROUPS[g])
                 for g, w in div_weights.items())
        lab = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in GROUPS[g])
                  for g, w in cost_weights.items())
        out[pol] = {"detection": round(det, 6), "false": round(fc, 6), "labels": round(lab, 4)}
    return out


def pred_detect(S, pool, a):
    K = len(S & set(pool))
    N = len(pool)
    if K == 0:
        return 0.0
    if N - K < a:
        return 1.0
    return 1.0 - math.comb(N - K, a) / math.comb(N, a)


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "AUDIT2_PREREGISTRATION.json"
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorA = L.prior_weights(fams_dom, W_A)
    priorB = L.prior_weights(fams_dom, W_B)
    _, polA = L.dp(priorA, pats, R=4)
    _, polB = L.dp(priorB, pats, R=4)
    blind = R.blind_spot(sets)
    coverA = R.cover_complement(polA, pats, R=4)
    coverB = R.cover_complement(polB, pats, R=4)
    dom_pool = list(range(len(dom)))
    held_info = {}
    for fam in HELD:
        S = {j for j, x in enumerate(dom) if fam.predicate(x)}
        held_info[fam.name] = {"size": len(S), "cand": len(S & set(blind)),
                               "cover": len(S & set(coverB)),
                               "pred_cand4": round(pred_detect(S, blind, 4), 6),
                               "pred_cover4": round(pred_detect(S, coverB, 4), 6)}

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        print("RESUMED", psha[:16], seeds, flush=True)
    else:
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|audit2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 70000 + 20000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_audit2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-AUDIT-2-TWO-REGIONS",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("AUDIT-1 audited the candidate-complement.  Is an error that sits inside "
                         "a declared candidate but outside the cover's probes a distinct hidden "
                         "region, and can any single audit pool cover both?"),
            "pools": {"cand_size": len(blind), "cover_size": len(coverB),
                      "cover_probes": R.cover_probes(polB, pats, R=4),
                      "portfolio": "2 CAND + 2 COVER"},
            "held_out": held_info,
            "policies": {
                "DP4A/B": "BOUND-1 cover",
                "CAND4A/B": "cover + 4 candidate-complement probes",
                "COVER4A/B": "cover + 4 cover-complement probes",
                "PORT4A/B": "cover + 2 candidate + 2 cover probes",
                "EXT16": "fixed hedge",
                "ORACLE1": "diagnostic in-band probe",
            },
            "hypotheses": {
                "H1": ("Ontology gaps: CAND4B false <= 0.30 on BAND_LEN_20_38 and "
                       "HELD_HEAD_1_10; DP4B false 1.0."),
                "H2": ("Cover gap: CAND4B detection <= 0.10 on HELD_MAG_20_38 and COVER4B "
                       "detection >= CAND4B + 0.20."),
                "H3": ("Coverage law: for LEN, MAG, HEAD, TWO, observed CAND4B/COVER4B detection "
                       "is within +/-0.10 of 1 - C(N-K,4)/C(N,4)."),
                "H4": ("No universal pool: no single pool (CAND/COVER/PORT) has false <= 0.30 on "
                       "all five held-out types."),
                "H5": ("Cover-aligned case (descriptive): HELD_SPARSE_MOD7_3 has DP4B detection "
                       ">= 0.50; the cover itself catches it."),
                "H6": ("Declared B cost: CAND4B/COVER4B/PORT4B divergent detection >= 0.98 and "
                       "labels <= DP4B + 1.0."),
                "H7": ("Boundaries: coincident false 1.0 for every arm; head-only false 0.0 and "
                       "solve 1.0."),
            },
            "decision": ("TWO_REGION_TAXONOMY_SUPPORTED iff H1, H2, H3, H4, H6, H7; PARTIAL "
                         "otherwise.  H5 is descriptive."),
            "sample": {"n_test_seeds": N_TEST, "tasks_per_family_per_seed": PER_FAM,
                       "n_families": len(FAMS), "test_seeds_derived_from": beacon},
            "test_seeds": seeds,
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/audit_regions.py": sha(REPO / "cain/meta_evo_v10/audit_regions.py"),
                "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
                "cain/meta_evo_v10/ontology_audit.py": sha(REPO / "cain/meta_evo_v10/ontology_audit.py"),
                "cain/meta_evo_v10/probe_policy.py": sha(REPO / "cain/meta_evo_v10/probe_policy.py"),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, seeds, flush=True)

    done, rows = set(), []
    if ROWS.exists():
        for line in ROWS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done.add(r["seed"])
        print("resume", len(rows), flush=True)
    for s in seeds:
        if s in done:
            continue
        buf = []
        for fam in FAMS:
            for i in range(PER_FAM):
                t = P.build_task(fam, s * 100 + i)
                arms = {
                    "DP4A": L.evaluate_dp(t, polA, pats, R=4),
                    "DP4B": L.evaluate_dp(t, polB, pats, R=4),
                    "CAND4A": R.audit_evaluate_pools(t, polA, pats, 4, [blind], s, R=4),
                    "CAND4B": R.audit_evaluate_pools(t, polB, pats, 4, [blind], s, R=4),
                    "COVER4A": R.audit_evaluate_pools(t, polA, pats, 4, [coverA], s, R=4),
                    "COVER4B": R.audit_evaluate_pools(t, polB, pats, 4, [coverB], s, R=4),
                    "PORT4A": R.audit_evaluate_pools(t, polA, pats, 4, [blind, coverA], s, R=4),
                    "PORT4B": R.audit_evaluate_pools(t, polB, pats, 4, [blind, coverB], s, R=4),
                    "EXT16": P.evaluate(t, "EXT16", s),
                    "ORACLE1": P.evaluate(t, "ORACLE1", s),
                }
                buf.append({"seed": s, "family": fam.name, "axis": fam.axis, "f": fam.f,
                            "i": i, "arms": arms})
        with ROWS.open("a") as fh:
            for r in buf:
                fh.write(json.dumps(r) + "\n")
        rows.extend(buf)
        print("seed", s, "done", flush=True)

    per_fam = {f.name: summarise(rows, f.name) for f in FAMS}
    test_A = combine(per_fam, DIV_A, W_A)
    test_B = combine(per_fam, DIV_B, W_B)
    held = {f.name: per_fam[f.name] for f in HELD}

    h1 = (held["BAND_LEN_20_38"]["CAND4B"]["false_rate"] <= 0.30
          and held["HELD_HEAD_1_10"]["CAND4B"]["false_rate"] <= 0.30
          and held["BAND_LEN_20_38"]["DP4B"]["false_rate"] == 1.0)
    h2 = (held["HELD_MAG_20_38"]["CAND4B"]["detect_rate"] <= 0.10
          and held["HELD_MAG_20_38"]["COVER4B"]["detect_rate"]
          >= held["HELD_MAG_20_38"]["CAND4B"]["detect_rate"] + 0.20)
    law_types = ("BAND_LEN_20_38", "HELD_MAG_20_38", "HELD_HEAD_1_10", "HELD_TWO_20_25_60_65")
    h3 = True
    for name in law_types:
        info = held_info[name]
        h3 = h3 and abs(held[name]["CAND4B"]["detect_rate"] - info["pred_cand4"]) <= 0.10
        h3 = h3 and abs(held[name]["COVER4B"]["detect_rate"] - info["pred_cover4"]) <= 0.10
    h4 = not any(all(held[name][pool]["false_rate"] <= 0.30 for name in held)
                 for pool in ("CAND4B", "COVER4B", "PORT4B"))
    h5 = held["HELD_SPARSE_MOD7_3"]["DP4B"]["detect_rate"] >= 0.50
    h6 = (test_B["CAND4B"]["detection"] >= 0.98 and test_B["CAND4B"]["labels"] <= test_B["DP4B"]["labels"] + 1.0
          and test_B["COVER4B"]["detection"] >= 0.98 and test_B["COVER4B"]["labels"] <= test_B["DP4B"]["labels"] + 1.0
          and test_B["PORT4B"]["detection"] >= 0.98 and test_B["PORT4B"]["labels"] <= test_B["DP4B"]["labels"] + 1.0)
    h7 = (all(per_fam["COINCIDENT"][p]["false_rate"] == 1.0 for p in POLS)
          and all(per_fam["HEAD_ONLY"][p]["false_rate"] == 0.0
                  and per_fam["HEAD_ONLY"][p]["solve"] == 1.0 for p in POLS))
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6, "H7": h7}
    verdict = ("TWO_REGION_TAXONOMY_SUPPORTED"
               if all(H[k] for k in ("H1", "H2", "H3", "H4", "H6", "H7")) else "PARTIAL")

    stats = {
        "schema": "cain42.rsi_audit2.stats.v1",
        "study_id": "RSI-AUDIT-2-TWO-REGIONS",
        "pools": pre["pools"], "held_info": held_info,
        "test_A": test_A, "test_B": test_B,
        "held_out": {name: {p: {"detect": held[name][p]["detect_rate"],
                                "false": held[name][p]["false_rate"],
                                "labels": held[name][p]["labels"]} for p in POLS}
                     for name in held},
        "flags": H,
    }
    res = {
        "schema": "cain42.rsi_audit2.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-AUDIT-2-TWO-REGIONS",
        "prereg_sha256": psha, "test_seeds": seeds,
        "n_tasks": len(rows), "n_arms": len(POLS),
        "per_family": per_fam, "stats": stats, "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][p]["ops"] for r in rows for p in POLS),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "AUDIT2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "AUDIT2_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
