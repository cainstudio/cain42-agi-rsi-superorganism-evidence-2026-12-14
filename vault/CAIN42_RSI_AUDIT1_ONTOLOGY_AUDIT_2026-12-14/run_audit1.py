#!/usr/bin/env python3
"""RSI-AUDIT-1 driver — ontology-complement audit after the BOUND-1 cover.

The audit pool is the declared ontology's blind spot D \\ union(S_i).  A held-out interior band
lives there; a random-D audit is the control.  The audit converts a silent undeclared-type false
commit into safe refusal (abstain).  It is not a solver.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import ontology_audit as A  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402

OUT = REPO / "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14"
ROWS = OUT / "AUDIT1_ROWS.partial.jsonl"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99901, 99902, 99903)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | \
    set(range(900001, 900041)) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698} | \
    {82163, 77205, 50744, 28810, 26816, 75765, 37755, 68412, 62758, 55641, 23029, 74183,
     59773, 26365, 71315, 85535} | {64037, 71360, 49385, 33759, 74948, 59979, 38600, 55783,
                                    85030, 27256, 37102, 46682} | \
    {33922, 73023, 48562, 85702, 50177, 28652, 77708, 72558, 78753, 42303, 48270, 35402}
ATTEMPT1 = OUT / "ATTEMPT1_INVALID"
if ATTEMPT1.exists() and (ATTEMPT1 / "AUDIT1_PREREGISTRATION.json").exists():
    _old = json.loads((ATTEMPT1 / "AUDIT1_PREREGISTRATION.json").read_text())
    USED_SEEDS |= set(_old.get("test_seeds", []))
N_TEST = 12
PER_FAM = 16
DECL = O.get_families()
HELD = O._band(20, 38)
FAMS = DECL + [HELD]
TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]
BAND = [f.name for f in DECL if f.axis == "band"]
GROUPS = {"tail": TAIL, "band": BAND, "coincident": ["COINCIDENT"], "head": ["HEAD_ONLY"]}
W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
DIV_A = {"tail": 0.5, "band": 0.5}
DIV_B = {"tail": 0.75, "band": 0.25}
POLS = ("DP4A", "DP4B", "AU2A", "AU2B", "AU4A", "AU4B", "AD2A", "AD2B", "AD4A", "AD4B",
        "EXT16", "ORACLE1")


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def summarise(rows, fam):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R)}
    for pol in POLS:
        det = sum(1 for r in R if r["arms"][pol]["detected"])
        aud = sum(1 for r in R if r["arms"][pol].get("audit_detected", False))
        fc = sum(1 for r in R if r["arms"][pol]["false_commit"])
        cor = sum(1 for r in R if r["arms"][pol]["correct"])
        out[pol] = {
            "detect_rate": round(det / max(len(R), 1), 6),
            "audit_rate": round(aud / max(len(R), 1), 6),
            "false_rate": round(fc / max(len(R), 1), 6),
            "solve": round(cor / max(len(R), 1), 6),
            "labels": round(st.fmean(r["arms"][pol]["labels"] for r in R), 4) if R else 0.0,
            "ops": round(st.fmean(r["arms"][pol]["ops"] for r in R), 2) if R else 0.0,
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
        out[pol] = {"detection": round(det, 6), "false": round(fc, 6),
                    "labels": round(lab, 4)}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "AUDIT1_PREREGISTRATION.json"
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorA = L.prior_weights(fams_dom, W_A)
    priorB = L.prior_weights(fams_dom, W_B)
    VA, polA = L.dp(priorA, pats, R=4)
    VB, polB = L.dp(priorB, pats, R=4)
    blind = A.blind_spot(sets)
    held_set = [j for j, x in enumerate(dom) if HELD.predicate(x)]
    held_in_blind = [j for j in held_set if j in set(blind)]
    hit_blind = len(held_in_blind) / max(len(blind), 1)
    hit_dom = len(held_set) / max(len(dom), 1)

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
            s = int.from_bytes(hashlib.sha256(bb + b"|audit1b|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 70000 + 20000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_audit1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-AUDIT-1-ONTOLOGY-COMPLEMENT",
            "attempt": 2,
            "invalidated_attempt": ("ATTEMPT1_INVALID: belief-state width was taken from the "
                                    "horizon list, collapsing the mask to 2 bits; fixed to the "
                                    "state-table width.  Fresh seeds exclude attempt 1."),
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a post-cover audit of the declared ontology's blind spot convert "
                         "an undeclared-type silent false commit into safe refusal at acceptable "
                         "label cost?"),
            "blind_spot": {"size": len(blind), "held_out_size": len(held_set),
                           "held_out_in_blind": len(held_in_blind),
                           "per_probe_hit_blind": round(hit_blind, 6),
                           "per_probe_hit_domain": round(hit_dom, 6)},
            "held_out": {"name": HELD.name, "axis": HELD.axis, "f": round(HELD.f, 6)},
            "dp_curves": {"A": L.curve(VA, (1 << len(fams_dom)) - 1),
                          "B": L.curve(VB, (1 << len(fams_dom)) - 1)},
            "policies": {
                "DP4A/B": "BOUND-1 4-label cover under prior A/B",
                "AU2A/B": "cover + 2 blind-spot audit probes",
                "AU4A/B": "cover + 4 blind-spot audit probes",
                "AD2A/B": "cover + 2 random-domain audit probes (control)",
                "AD4A/B": "cover + 4 random-domain audit probes (control)",
                "EXT16": "fixed hedge",
                "ORACLE1": "in-band diagnostic",
            },
            "hypotheses": {
                "H1": ("Blind-spot efficiency: held-out per-probe hit rate >= 0.30 and at least "
                       "1.5x the random-domain rate."),
                "H2": ("Held-out safety: AU4B false-commit rate <= 0.30, vs DP4B 1.00."),
                "H3": ("Declared cost on B: AU4B divergent detection >= 0.98 and labels <= DP4B + "
                       "1.0.  The A cost is reported separately (no-error prevalence 0.4 makes the "
                       "audit more expensive)."),
                "H4": ("Causal pool: AU4B held-out detection >= AD4B detection + 0.20."),
                "H5": ("Boundaries: coincident false 1.0 for every arm (the audit cannot detect "
                       "f=0); head-only false 0.0 and solve 1.0."),
                "H6": ("Frontier: report AU1..AU4 cost/safety; the selected budget is the largest "
                       "that satisfies H2/H3 on B."),
            },
            "decision": ("ONTOLOGY_AUDIT_SUPPORTED iff H1, H2, H3, H4, H5; PARTIAL otherwise."),
            "sample": {"n_test_seeds": N_TEST, "tasks_per_family_per_seed": PER_FAM,
                       "n_families": len(FAMS), "test_seeds_derived_from": beacon},
            "test_seeds": seeds,
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/ontology_audit.py": sha(REPO / "cain/meta_evo_v10/ontology_audit.py"),
                "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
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
                    "AU2A": A.audit_evaluate(t, polA, pats, 2, blind, s, R=4),
                    "AU2B": A.audit_evaluate(t, polB, pats, 2, blind, s, R=4),
                    "AU4A": A.audit_evaluate(t, polA, pats, 4, blind, s, R=4),
                    "AU4B": A.audit_evaluate(t, polB, pats, 4, blind, s, R=4),
                    "AD2A": A.audit_evaluate(t, polA, pats, 2, list(range(len(dom))), s, R=4),
                    "AD2B": A.audit_evaluate(t, polB, pats, 2, list(range(len(dom))), s, R=4),
                    "AD4A": A.audit_evaluate(t, polA, pats, 4, list(range(len(dom))), s, R=4),
                    "AD4B": A.audit_evaluate(t, polB, pats, 4, list(range(len(dom))), s, R=4),
                    "EXT16": P.evaluate(t, "EXT16", s),
                    "ORACLE1": P.evaluate(t, "ORACLE1", s),
                }
                buf.append({"seed": s, "family": fam.name, "axis": fam.axis, "f": fam.f,
                            "i": i, "held_out": fam.name == HELD.name, "arms": arms})
        with ROWS.open("a") as fh:
            for r in buf:
                fh.write(json.dumps(r) + "\n")
        rows.extend(buf)
        print("seed", s, "done", flush=True)

    per_fam = {f.name: summarise(rows, f.name) for f in FAMS}
    test_A = combine(per_fam, DIV_A, W_A)
    test_B = combine(per_fam, DIV_B, W_B)
    held = per_fam[HELD.name]

    H = {
        "H1": hit_blind >= 0.30 and hit_blind >= 1.5 * hit_dom,
        "H2": held["AU4B"]["false_rate"] <= 0.30 and abs(held["DP4B"]["false_rate"] - 1.0) < 1e-9,
        "H3": (test_B["AU4B"]["detection"] >= 0.98
               and test_B["AU4B"]["labels"] <= test_B["DP4B"]["labels"] + 1.0),
        "H4": held["AU4B"]["detect_rate"] >= held["AD4B"]["detect_rate"] + 0.20,
        "H5": (all(per_fam["COINCIDENT"][p]["false_rate"] == 1.0 for p in POLS)
               and all(per_fam["HEAD_ONLY"][p]["false_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["solve"] == 1.0 for p in POLS)),
    }
    verdict = "ONTOLOGY_AUDIT_SUPPORTED" if all(H.values()) else "PARTIAL"

    stats = {
        "schema": "cain42.rsi_audit1.stats.v1",
        "study_id": "RSI-AUDIT-1-ONTOLOGY-COMPLEMENT",
        "blind_spot": pre["blind_spot"],
        "test_A": test_A, "test_B": test_B,
        "held_out": {"name": HELD.name,
                     **{p: {"detect": held[p]["detect_rate"], "audit": held[p]["audit_rate"],
                            "false": held[p]["false_rate"], "labels": held[p]["labels"]}
                        for p in POLS}},
        "flags": H,
    }
    res = {
        "schema": "cain42.rsi_audit1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-AUDIT-1-ONTOLOGY-COMPLEMENT",
        "prereg_sha256": psha, "test_seeds": seeds,
        "n_tasks": len(rows), "n_arms": len(POLS),
        "per_family": per_fam, "stats": stats, "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][p]["ops"] for r in rows for p in POLS),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "AUDIT1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "AUDIT1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
