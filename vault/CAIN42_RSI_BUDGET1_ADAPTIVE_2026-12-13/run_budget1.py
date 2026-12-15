#!/usr/bin/env python3
"""RSI-BUDGET-1 driver — adaptive query budget from version-space complexity."""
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
from cain.meta_evo_v10 import adaptive_budget as B  # noqa: E402

OUT = REPO / "CAIN42_RSI_BUDGET1_ADAPTIVE_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (20011, 20012, 20013)
N_TEST = 8
PER = 12
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
SPACES = ("S1", "S2", "S3")
MAXB = 8


def run_seed(seed):
    rows = []
    for name in SPACES:
        sp = B.SPACES[name]
        for T, k, r in GRID:
            for i in range(PER):
                task = B.build_q(T, k, r, seed * 100 + i, True)
                a = B.active(sp, task, budget=MAXB, seed=seed)
                planned = math.ceil(math.log2(a["c0"])) if a["c0"] > 1 else 0
                rows.append({"space": name, "c0": a["c0"], "needed": a["queries"],
                             "planned": planned, "identified": a["identified"],
                             "correct": a["correct"], "ops": a["ops"]})
    return rows


def summarise(rows):
    out = {"n": len(rows)}
    for name in SPACES:
        R = [r for r in rows if r["space"] == name]
        need = [r["needed"] for r in R if r["identified"]]
        out[name] = {
            "programs": len(B.SPACES[name]),
            "c0_median": st.median([r["c0"] for r in R]),
            "c0_max": max(r["c0"] for r in R),
            "adaptive_ident": round(st.fmean(
                1 if (r["identified"] and r["needed"] <= r["planned"]) else 0 for r in R), 6),
            "fixed1_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= 1) else 0 for r in R), 6),
            "fixed2_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= 2) else 0 for r in R), 6),
            "fixed3_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= 3) else 0 for r in R), 6),
            "mean_needed": round(st.fmean(need), 3) if need else None,
            "max_needed": max(need) if need else None,
            "mean_planned": round(st.fmean(math.ceil(math.log2(r["c0"])) if r["c0"] > 1 else 0 for r in R), 3),
            "planned_covers": round(st.fmean(1 if r["planned"] >= r["needed"] else 0 for r in R), 6),
            "post_ident_error": round(sum(1 for r in R if r["identified"] and not r["correct"])
                                      / max(1, sum(1 for r in R if r["identified"])), 6),
            "mean_ops": round(st.fmean(r["ops"] for r in R), 1),
        }
    return out


def main():
    OUT.mkdir(exist_ok=True)
    dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
    dev = summarise(dev_rows)
    print("DEV", json.dumps(dev, indent=1), flush=True)

    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_TEST:
        s = int.from_bytes(hashlib.sha256(bb + b"|budget1|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in seeds:
            seeds.append(s)
        i += 1

    pre = {
        "schema": "cain42.rsi_budget1.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-BUDGET-1-ADAPTIVE",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("Can the query budget be set from observable version-space complexity so "
                     "that large spaces are not under-budgeted and small spaces are not "
                     "over-provisioned?"),
        "rule": "B = ceil(log2 C0), C0 = number of behaviour classes on the unlabelled check set before any query",
        "spaces": {n: {"programs": len(B.SPACES[n]),
                       "T": list(B.SPACE_DEFS[n][0]), "k": list(B.SPACE_DEFS[n][1])} for n in SPACES},
        "hypotheses": {
            "A1": "adaptive identification >= 0.95 in every space",
            "A2": "fixed budget 2 identification < 0.95 in S2 and S3 (under-budget)",
            "A3": "planned budget covers the needed queries in >= 0.99 of tasks (no truncation)",
            "A4": "post-identification error <= 0.02 in every space",
            "A5": "adaptive identification >= fixed budget 3 identification in every space"},
        "decision": "ADAPTIVE_BUDGET_SUPPORTED iff A1-A5; PARTIAL iff A1,A3,A4; else NOT_SUPPORTED.",
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_space_per_seed": len(GRID) * PER, "test_seeds_derived_from": beacon},
        "dev_base_rates": dev, "compute_policy": "all fits, probes and labels charged",
        "external_replications": 0,
    }
    (OUT / "BUDGET1_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(OUT / "BUDGET1_PREREGISTRATION.json")
    psha = hashlib.sha256((OUT / "BUDGET1_PREREGISTRATION.json").read_bytes()).hexdigest()
    print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    rows, per_seed = [], {}
    for s in seeds:
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = summarise(rr)
        print("seed", s, "done", flush=True)

    agg = summarise(rows)
    H = {
        "A1": all(agg[n]["adaptive_ident"] >= 0.95 for n in SPACES),
        "A2": agg["S2"]["fixed2_ident"] < 0.95 and agg["S3"]["fixed2_ident"] < 0.95,
        "A3": all(agg[n]["planned_covers"] >= 0.99 for n in SPACES),
        "A4": all(agg[n]["post_ident_error"] <= 0.02 for n in SPACES),
        "A5": all(agg[n]["adaptive_ident"] >= agg[n]["fixed3_ident"] - 1e-9 for n in SPACES),
    }
    if all(H.values()):
        verdict = "ADAPTIVE_BUDGET_SUPPORTED"
    elif H["A1"] and H["A3"] and H["A4"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_budget1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-BUDGET-1-ADAPTIVE",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg,
        "per_seed": per_seed, "flags": H, "verdict": verdict,
        "charged_ops": sum(r["ops"] for r in rows),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "BUDGET1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(agg, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
