#!/usr/bin/env python3
"""RSI-QUERY-2 — elimination-based design vs split-based design for one-step disambiguation.

QUERY-1's split heuristics identified 100% within 3 queries but 0% within 1 because a
maximally-splitting query leaves several classes. This study preregisters the endpoint-aligned
criterion (maximise the probability that the next query leaves a single behaviour class) and
compares it against the split heuristics on fresh seeds.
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
from cain.meta_evo_v10 import query2_elimination as Q  # noqa: E402

OUT = REPO / "CAIN42_RSI_QUERY2_ELIMINATION_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99201, 99202, 99203)
N_TEST = 8
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
STRATS = ("random", "max_distinct", "pairwise", "elim", "min_classes")
BUDGETS = (1, 2, 3, 5)


def run_seed(seed):
    rows = []
    for T, k, r in GRID:
        for amb in (True, False):
            task = Q.build_q(T, k, r, seed, amb)
            rec = {"ambiguous": amb, "arms": {}}
            for s in STRATS:
                rec["arms"][s] = Q.active(task, s, budget=max(BUDGETS), seed=seed)
            rows.append(rec)
    return rows


def summarise(rows, budget, amb=None):
    R = [r for r in rows if amb is None or r["ambiguous"] == amb]
    out = {"n": len(R)}
    for a in STRATS:
        ident = [r["arms"][a]["identified"] and r["arms"][a]["queries"] <= budget for r in R]
        q = [min(r["arms"][a]["queries"], budget) for r in R]
        ok = [r["arms"][a]["correct"] if r["arms"][a]["queries"] <= budget else False for r in R]
        ops = [r["arms"][a]["ops"] for r in R]
        ni = sum(1 for x in ident if x)
        out[a] = {"ident_rate": round(ni / len(R), 6),
                  "mean_queries": round(st.fmean(q), 3),
                  "post_ident_error": round(sum(1 for x, y in zip(ident, ok) if x and not y) / max(1, ni), 6),
                  "solved_rate": round(sum(1 for x, y in zip(ident, ok) if x and y) / len(R), 6),
                  "mean_ops": round(st.fmean(ops), 1)}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
    dev = {f"b{b}": {"all": summarise(dev_rows, b), "ambiguous": summarise(dev_rows, b, True)}
           for b in BUDGETS}
    print("DEV b1 amb", json.dumps(dev["b1"]["ambiguous"], indent=1), flush=True)

    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_TEST:
        s = int.from_bytes(hashlib.sha256(bb + b"|query2|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in seeds:
            seeds.append(s)
        i += 1

    pre = {
        "schema": "cain42.rsi_query2.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-QUERY-2-ELIMINATION-DESIGN",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("Does choosing the query that maximises the probability of leaving a "
                     "single behaviour class identify an underdetermined program in one step, "
                     "where split-maximising queries cannot?"),
        "mechanism": ("elim: for each admissible input, partition the consistent set by "
                      "predicted value; score = sum_part (|part|/|V|) * 1{one class remains}; "
                      "query the argmax. min_classes minimises expected remaining classes."),
        "arms": list(STRATS),
        "budgets": list(BUDGETS),
        "identification_criterion": "one behaviour class on a held-out 4-per-length check set",
        "hypotheses": {
            "E1": "elim ident_rate at budget 1 >= 0.40 AND >= pairwise + 0.20",
            "E2": "elim ident_rate at budget 2 >= pairwise ident_rate at budget 2",
            "E3": "post_ident_error <= 0.02 for every strategy at budget 5",
            "E4": "elim ident_rate at budget 1 >= random ident_rate at budget 3 (one design beats three random probes)",
            "E5": "elim ident_rate at budget 2 on the full task set >= 0.95"},
        "decision": "ELIMINATION_QUERY_SUPPORTED iff E1,E2,E3; PARTIAL iff E1; else NOT_SUPPORTED. E4,E5 corroborating.",
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_seed": len(GRID) * 2, "test_seeds_derived_from": beacon},
        "dev_base_rates": dev, "compute_policy": "all evaluations and labels charged",
        "external_replications": 0,
    }
    (OUT / "QUERY2_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(OUT / "QUERY2_PREREGISTRATION.json")
    psha = hashlib.sha256((OUT / "QUERY2_PREREGISTRATION.json").read_bytes()).hexdigest()
    print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    rows = []
    per_seed = {}
    for s in seeds:
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = {f"b{b}": summarise(rr, b) for b in BUDGETS}
        print("seed", s, "done", flush=True)

    agg = {f"b{b}": {"all": summarise(rows, b), "ambiguous": summarise(rows, b, True),
                     "identifiable": summarise(rows, b, False)} for b in BUDGETS}
    a1, a2, a3, a5 = (agg[f"b{b}"]["ambiguous"] for b in (1, 2, 3, 5))
    H = {
        "E1": a1["elim"]["ident_rate"] >= 0.40 and a1["elim"]["ident_rate"] >= a1["pairwise"]["ident_rate"] + 0.20,
        "E2": a2["elim"]["ident_rate"] >= a2["pairwise"]["ident_rate"] - 1e-9,
        "E3": all(a5[s]["post_ident_error"] <= 0.02 for s in STRATS),
        "E4": a1["elim"]["ident_rate"] >= a3["random"]["ident_rate"] - 1e-9,
        "E5": agg["b2"]["all"]["elim"]["ident_rate"] >= 0.95,
    }
    if H["E1"] and H["E2"] and H["E3"]:
        verdict = "ELIMINATION_QUERY_SUPPORTED"
    elif H["E1"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_query2.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-QUERY-2-ELIMINATION-DESIGN",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg,
        "per_seed": per_seed, "flags": H, "verdict": verdict,
        "charged_ops": sum(r["arms"]["elim"]["ops"] for r in rows),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "QUERY2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({f"b{b}_amb": agg[f"b{b}"]["ambiguous"] for b in (1, 2, 3, 5)}, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
