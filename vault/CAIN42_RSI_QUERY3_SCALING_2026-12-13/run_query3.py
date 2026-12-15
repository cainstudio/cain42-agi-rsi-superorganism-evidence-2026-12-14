#!/usr/bin/env python3
"""RSI-QUERY-3 driver — the scaling limit of elimination-designed experiments."""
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
from cain.meta_evo_v10 import query_scale as S  # noqa: E402

OUT = REPO / "CAIN42_RSI_QUERY3_SCALING_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99601, 99602, 99603)
N_TEST = 8
PER_KIND = 12
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
SPACES = ("SMALL", "LARGE")
STRATS = ("elim", "pairwise")
BUDGETS = (1, 2, 3)


def run_seed(seed):
    rows = []
    for T, k, r in GRID:
        for i in range(PER_KIND):
            task = S.build_q(T, k, r, seed * 100 + i, True)
            rec = {"arms": {}}
            for name in SPACES:
                sp = S.SMALL if name == "SMALL" else S.LARGE
                for stg in STRATS:
                    rec["arms"][f"{name}:{stg}"] = S.active(sp, task, stg, budget=max(BUDGETS), seed=seed)
            rows.append(rec)
    return rows


def summarise(rows, budget):
    out = {"n": len(rows)}
    for name in SPACES:
        for stg in STRATS:
            a = f"{name}:{stg}"
            ident = [r["arms"][a]["identified"] and r["arms"][a]["queries"] <= budget for r in rows]
            ok = [r["arms"][a]["correct"] if r["arms"][a]["queries"] <= budget else False for r in rows]
            q = [min(r["arms"][a]["queries"], budget) for r in rows]
            ni = sum(1 for x in ident if x)
            out[a] = {"ident_rate": round(ni / len(rows), 6),
                      "post_ident_error": round(sum(1 for x, y in zip(ident, ok) if x and not y) / max(1, ni), 6),
                      "solved_rate": round(sum(1 for x, y in zip(ident, ok) if x and y) / len(rows), 6),
                      "mean_queries": round(st.fmean(q), 3),
                      "mean_ops": round(st.fmean(r["arms"][a]["ops"] for r in rows), 1)}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
    dev = {f"b{b}": summarise(dev_rows, b) for b in BUDGETS}
    print("DEV b1", json.dumps(dev["b1"], indent=1), flush=True)

    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_TEST:
        s = int.from_bytes(hashlib.sha256(bb + b"|query3|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in seeds:
            seeds.append(s)
        i += 1

    pre = {
        "schema": "cain42.rsi_query3.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-QUERY-3-SCALING",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("Is QUERY-2's one-query identification advantage a property of the "
                     "elimination criterion or of the small (104-program) hypothesis space?"),
        "mechanism": ("The same tasks are solved against two nested spaces; LARGE adds 296 "
                      "candidates (extra T and k values). Strategies: elim and pairwise."),
        "spaces": {"SMALL": "IDENTITY(red) + LEN_SCALE(T,k,red), T in {8,10,12}, k in {2,-2} = 16+... = 104",
                   "LARGE": "adds T in {6,7,9,11,13,14,15,16}, k in {-5,-4,-3,-1,3,4,5} = 400"},
        "budgets": list(BUDGETS),
        "identification_criterion": "one behaviour class on a held-out 4-per-length check set",
        "hypotheses": {
            "S1": "SMALL elim ident_rate at budget 1 >= 0.50 (replicates QUERY-2 in this harness)",
            "S2": "LARGE elim ident_rate at budget 1 <= 0.10 (the one-query advantage does not scale)",
            "S3": "LARGE elim ident_rate at budget 3 >= 0.90",
            "S4": "LARGE elim ident_rate at budget 3 >= LARGE pairwise ident_rate at budget 3 + 0.50",
            "S5": "post_ident_error <= 0.02 for elim in both spaces at budget 3"},
        "decision": "ELIMINATION_SCALING_CHARACTERISED iff S1-S5; PARTIAL iff S3,S4; else NOT_SUPPORTED.",
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_seed": len(GRID) * PER_KIND, "test_seeds_derived_from": beacon},
        "dev_base_rates": dev, "compute_policy": "all fits, evaluations and labels charged",
        "external_replications": 0,
    }
    (OUT / "QUERY3_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(OUT / "QUERY3_PREREGISTRATION.json")
    psha = hashlib.sha256((OUT / "QUERY3_PREREGISTRATION.json").read_bytes()).hexdigest()
    print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    rows = []
    per_seed = {}
    for s in seeds:
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = {f"b{b}": summarise(rr, b) for b in BUDGETS}
        print("seed", s, "done", flush=True)

    agg = {f"b{b}": summarise(rows, b) for b in BUDGETS}
    b1, b3 = agg["b1"], agg["b3"]
    H = {
        "S1": b1["SMALL:elim"]["ident_rate"] >= 0.50,
        "S2": b1["LARGE:elim"]["ident_rate"] <= 0.10,
        "S3": b3["LARGE:elim"]["ident_rate"] >= 0.90,
        "S4": b3["LARGE:elim"]["ident_rate"] >= b3["LARGE:pairwise"]["ident_rate"] + 0.50,
        "S5": b3["SMALL:elim"]["post_ident_error"] <= 0.02 and b3["LARGE:elim"]["post_ident_error"] <= 0.02,
    }
    if all(H.values()):
        verdict = "ELIMINATION_SCALING_CHARACTERISED"
    elif H["S3"] and H["S4"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_query3.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-QUERY-3-SCALING",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg,
        "per_seed": per_seed, "flags": H, "verdict": verdict,
        "charged_ops": sum(sum(r["arms"][f"{n}:{s}"]["ops"] for n in SPACES for s in STRATS) for r in rows),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "QUERY3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(agg, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
