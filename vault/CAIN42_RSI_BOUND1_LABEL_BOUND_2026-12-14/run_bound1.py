#!/usr/bin/env python3
"""RSI-BOUND-1 driver — exact belief-state DP cover vs fixed hedge, with a held-out ontology.

Declared families: 12 nonempty + coincident + head.  The DP is exact over the declared candidate
sets and the mixture prior.  A held-out interior band (len 20..38) is NOT in the declared
ontology; it measures whether the cover generalizes.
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
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402

OUT = REPO / "CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14"
ROWS = OUT / "BOUND1_ROWS.partial.jsonl"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99801, 99802, 99803)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | \
    set(range(900001, 900041)) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698} | \
    {82163, 77205, 50744, 28810, 26816, 75765, 37755, 68412, 62758, 55641, 23029, 74183,
     59773, 26365, 71315, 85535} | {64037, 71360, 49385, 33759, 74948, 59979, 38600, 55783,
                                    85030, 27256, 37102, 46682} | \
    {33922, 73023, 48562, 85702, 50177, 28652, 77708, 72558, 78753, 42303, 48270, 35402}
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
POLICIES = ("BASE", "EXT8", "EXT16", "SEQ8T25", "DP4A", "DP4B", "ORACLE_POLICY",
            "ADAPT_RIVAL", "ORACLE1")


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def summarise(rows, fam):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R)}
    for pol in POLICIES:
        det = sum(1 for r in R if r["arms"][pol]["detected"])
        fc = sum(1 for r in R if r["arms"][pol]["false_commit"])
        cor = sum(1 for r in R if r["arms"][pol]["correct"])
        out[pol] = {
            "detect_rate": round(det / max(len(R), 1), 6),
            "false_rate": round(fc / max(len(R), 1), 6),
            "solve": round(cor / max(len(R), 1), 6),
            "labels": round(st.fmean(r["arms"][pol]["labels"] for r in R), 4) if R else 0.0,
            "ops": round(st.fmean(r["arms"][pol]["ops"] for r in R), 2) if R else 0.0,
        }
    return out


def combine(per_fam, div_weights, cost_weights, groups):
    out = {}
    for pol in POLICIES:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in groups[g])
                  for g, w in div_weights.items())
        false = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in groups[g])
                    for g, w in div_weights.items())
        labels = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in groups[g])
                     for g, w in cost_weights.items())
        ops = sum(w * st.fmean(per_fam[f][pol]["ops"] for f in groups[g])
                  for g, w in cost_weights.items())
        out[pol] = {"detection": round(det, 6), "false": round(false, 6),
                    "labels": round(labels, 4), "ops": round(ops, 2),
                    "detection_per_label": round(det / labels, 6) if labels > 0 else 0.0}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "BOUND1_PREREGISTRATION.json"
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorA = L.prior_weights(fams_dom, W_A)
    priorB = L.prior_weights(fams_dom, W_B)
    VA, polA = L.dp(priorA, pats, R=4)
    VB, polB = L.dp(priorB, pats, R=4)
    full = (1 << len(fams_dom)) - 1
    curveA = L.curve(VA, full)
    curveB = L.curve(VB, full)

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
            s = int.from_bytes(hashlib.sha256(bb + b"|bound1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 70000 + 20000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_bound1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-BOUND-1-BELIEF-STATE-COVER",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("What is the minimum label cost of detecting a divergence when the "
                         "error type is unidentifiable, and does an exact belief-state DP over "
                         "the declared error ontology beat the fixed hedge?"),
            "mechanism": ("Finite-horizon DP over the subset of declared divergence candidates "
                          "still possible; V_r(S)=max_p[q+(1-q)V_{r-1}(S\\H_p)].  V_4(full) is the "
                          "maximum detection probability with 4 labels under the declared prior."),
            "declared_ontology": {f.name: {"axis": f.axis, "f": round(f.f, 6),
                                           "n_div": len(s)} for f, s in zip(fams_dom, sets)},
            "held_out": {"name": HELD.name, "axis": HELD.axis, "f": round(HELD.f, 6),
                         "note": "not in the DP candidate sets"},
            "unique_patterns": len(pats),
            "dp_curve_A": curveA, "dp_curve_B": curveB,
            "priors": {"A": W_A, "B": W_B},
            "policies": {
                "BASE": "no gate",
                "EXT8": "extremal + 7 random",
                "EXT16": "extremal + 15 random",
                "SEQ8T25": "POL-1 sequential stopping, max 8",
                "DP4A": "4-label DP policy under prior A",
                "DP4B": "4-label DP policy under prior B",
                "ORACLE_POLICY": "family-aware diagnostic upper bound",
                "ADAPT_RIVAL": "label-free rival score (POL-1)",
                "ORACLE1": "in-band probe diagnostic",
            },
            "hypotheses": {
                "H1": ("DP cover: curve_A[4] == nonempty mass A (0.6) and curve_B[4] == 0.8; "
                       "DP4A/DP4B divergent-task detection >= 0.98."),
                "H2": ("Efficiency: DP4A test-A labels <= ORACLE_POLICY labels + 0.5 and <= "
                       "EXT16 labels - 2.0; divergent detection >= EXT16 - 0.02."),
                "H3": ("Paired label reduction: DP4A - EXT16 mean labels <= -2.0 on the declared "
                       "A mixture."),
                "H4": ("Upper bound: no empirical policy has (labels <= 4, detection > DP4A + 0.02) "
                       "on test A."),
                "H5": ("Boundaries: COINCIDENT every policy false 1.0; HEAD_ONLY false 0.0, solve 1.0."),
                "H6": ("Mixture shift: DP4B on test B has divergent detection >= 0.98 and labels "
                       "<= ORACLE_POLICY + 0.5."),
                "H7": ("Ontology boundary: on the held-out band, DP4A/DP4B detection <= 0.10 while "
                       "EXT16 detection >= 0.50.  The cover is ontology-specific."),
            },
            "decision": ("COVER_SUPPORTED_ONTOLOGY_BOUNDED iff H1-H7; COVER_SUPPORTED iff H1-H6 "
                         "and not H7; PARTIAL otherwise."),
            "sample": {"n_test_seeds": N_TEST, "tasks_per_family_per_seed": PER_FAM,
                       "n_families": len(FAMS), "test_seeds_derived_from": beacon},
            "test_seeds": seeds,
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
                "cain/meta_evo_v10/probe_policy.py": sha(REPO / "cain/meta_evo_v10/probe_policy.py"),
                "cain/meta_evo_v10/separating_certificate.py": sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
                "cain/meta_evo_v10/query_or_invent.py": sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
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
                base = O.identify(t)
                arms = {}
                for pol in ("BASE", "EXT8", "EXT16", "SEQ8T25", "ORACLE_POLICY",
                            "ADAPT_RIVAL", "ORACLE1"):
                    arms[pol] = P.evaluate(t, pol, s, base)
                arms["DP4A"] = L.evaluate_dp(t, polA, pats, R=4)
                arms["DP4B"] = L.evaluate_dp(t, polB, pats, R=4)
                buf.append({"seed": s, "family": fam.name, "axis": fam.axis, "f": fam.f,
                            "i": i, "held_out": fam.name == HELD.name, "arms": arms})
        with ROWS.open("a") as fh:
            for r in buf:
                fh.write(json.dumps(r) + "\n")
        rows.extend(buf)
        print("seed", s, "done", flush=True)

    per_fam = {f.name: summarise(rows, f.name) for f in FAMS}
    test_A = combine(per_fam, DIV_A, W_A, GROUPS)
    test_B = combine(per_fam, DIV_B, W_B, GROUPS)
    held = per_fam[HELD.name]

    nonempty_A = sum(W_A[g] for g in ("tail", "band"))
    nonempty_B = sum(W_B[g] for g in ("tail", "band"))
    H = {
        "H1": (abs(curveA[4] - nonempty_A) < 1e-9 and abs(curveB[4] - nonempty_B) < 1e-9
               and test_A["DP4A"]["detection"] >= 0.98
               and test_B["DP4B"]["detection"] >= 0.98),
        "H2": (test_A["DP4A"]["labels"] <= test_A["ORACLE_POLICY"]["labels"] + 0.5
               and test_A["DP4A"]["labels"] <= test_A["EXT16"]["labels"] - 2.0
               and test_A["DP4A"]["detection"] >= test_A["EXT16"]["detection"] - 0.02),
        "H3": (test_A["DP4A"]["labels"] - test_A["EXT16"]["labels"] <= -2.0),
        "H4": all(not (test_A[p]["labels"] <= 4.0
                       and test_A[p]["detection"] > test_A["DP4A"]["detection"] + 0.02)
                  for p in POLICIES if p != "DP4A"),
        "H5": (all(per_fam["COINCIDENT"][p]["false_rate"] == 1.0 for p in POLICIES)
               and all(per_fam["HEAD_ONLY"][p]["false_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["solve"] == 1.0 for p in POLICIES)),
        "H6": (test_B["DP4B"]["detection"] >= 0.98
               and test_B["DP4B"]["labels"] <= test_B["ORACLE_POLICY"]["labels"] + 0.5),
        "H7": (held["DP4A"]["detect_rate"] <= 0.10 and held["DP4B"]["detect_rate"] <= 0.10
               and held["EXT16"]["detect_rate"] >= 0.50),
    }
    if all(H[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")):
        verdict = "COVER_SUPPORTED_ONTOLOGY_BOUNDED"
    elif all(H[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6")):
        verdict = "COVER_SUPPORTED"
    else:
        verdict = "PARTIAL"

    stats = {
        "schema": "cain42.rsi_bound1.stats.v1",
        "study_id": "RSI-BOUND-1-BELIEF-STATE-COVER",
        "dp_curve_A": curveA, "dp_curve_B": curveB,
        "nonempty_mass_A": nonempty_A, "nonempty_mass_B": nonempty_B,
        "test_A": test_A, "test_B": test_B,
        "held_out": {"name": HELD.name,
                     **{p: {"detect": held[p]["detect_rate"], "false": held[p]["false_rate"],
                            "labels": held[p]["labels"]} for p in POLICIES}},
        "unique_patterns": len(pats),
        "flags": H,
    }
    res = {
        "schema": "cain42.rsi_bound1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-BOUND-1-BELIEF-STATE-COVER",
        "prereg_sha256": psha, "test_seeds": seeds,
        "n_tasks": len(rows), "n_arms": len(POLICIES),
        "per_family": per_fam, "stats": stats, "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][p]["ops"] for r in rows for p in POLICIES),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "BOUND1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "BOUND1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
