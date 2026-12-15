#!/usr/bin/env python3
"""RSI-DECIDE-1 driver — query or invent?  Preregistration and confirmatory run."""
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
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402

OUT = REPO / "CAIN42_RSI_DECIDE1_QUERY_OR_INVENT_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99301, 99302, 99303)
N_TEST = 8
PER_KIND = 12
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
POLICIES = ("QUERY_ONLY", "INVENT_ALWAYS", "DIAGNOSE")
BUDGET = 4


def run_seed(seed):
    rows = []
    for kind in KINDS:
        for i in range(PER_KIND):
            t = D.build_task(kind, seed * 100 + i)
            rec = {"kind": kind, "name": t["name"],
                   "arms": {p: D.evaluate(t, p, budget=BUDGET, seed=seed) for p in POLICIES}}
            rows.append(rec)
    return rows


def summarise(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for p in POLICIES:
        out[p] = {"solve": round(st.fmean(r["arms"][p]["correct"] for r in R), 6),
                  "ident": round(st.fmean(r["arms"][p]["identified"] for r in R), 6),
                  "labels": round(st.fmean(r["arms"][p]["labels"] for r in R), 3),
                  "ops": round(st.fmean(r["arms"][p]["ops"] for r in R), 1),
                  "expanded": round(st.fmean(r["arms"][p]["expanded"] for r in R), 4)}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
    dev = {"by_kind": {k: summarise(dev_rows, (k,)) for k in KINDS},
           "in_base": summarise(dev_rows, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE")),
           "all": summarise(dev_rows)}
    print("DEV all", json.dumps(dev["all"], indent=1), flush=True)

    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_TEST:
        s = int.from_bytes(hashlib.sha256(bb + b"|decide1|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in seeds:
            seeds.append(s)
        i += 1

    pre = {
        "schema": "cain42.rsi_decide1.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-DECIDE-1-QUERY-OR-INVENT",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("Given an unresolved task, should the system gather a designed observation, "
                     "extend its hypothesis space, or decline — and can it decide from the "
                     "structure of its version space?"),
        "mechanism": ("All policies share the elimination query rule (QUERY-2). They differ only "
                      "in when the hypothesis space is extended: never (QUERY_ONLY), always "
                      "(INVENT_ALWAYS), or when the consistent set is empty — re-checked after "
                      "every query (DIAGNOSE)."),
        "base_space": "16 programs: IDENTITY(red) + LEN_SCALE(T,k,red), T in {8,10,12}, k in {2,-2}",
        "invention_bank": "6 programs: parity mod 2/3, first element, count(v>c) for c in {-3,0,3}",
        "task_types": {
            "AMBIGUOUS_IN_BASE": "true in base, visible lists shorter than the gate",
            "IDENTIFIED_IN_BASE": "true in base, visible lists span the gate",
            "OUT_OF_BASE": "true in the invention bank, base space empty",
            "MASQUERADE": "true is count(v>3) but visible [a,-a] pairs make a base sum program fit; "
                          "only falsifying evidence reveals the base space is wrong"},
        "query_budget": BUDGET,
        "hypotheses": {
            "D1": "DIAGNOSE OUT_OF_BASE solve >= 0.90 and >= QUERY_ONLY + 0.80",
            "D2": "DIAGNOSE in-base solve >= QUERY_ONLY - 0.02",
            "D3": "DIAGNOSE in-base mean ops <= 1.02 x QUERY_ONLY",
            "D4": "DIAGNOSE expansion rate on in-base tasks == 0",
            "D5": "DIAGNOSE solve over all four task types >= 0.95"},
        "decision": "QUERY_OR_INVENT_SUPPORTED iff D1-D5; PARTIAL iff D1 and D2; else NOT_SUPPORTED.",
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_kind_per_seed": PER_KIND, "test_seeds_derived_from": beacon},
        "dev_base_rates": dev, "compute_policy": "all fits, queries and labels charged",
        "external_replications": 0,
    }
    (OUT / "DECIDE1_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(OUT / "DECIDE1_PREREGISTRATION.json")
    psha = hashlib.sha256((OUT / "DECIDE1_PREREGISTRATION.json").read_bytes()).hexdigest()
    print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    rows = []
    per_seed = {}
    for s in seeds:
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = {k: summarise(rr, (k,)) for k in KINDS}
        print("seed", s, "done", flush=True)

    agg = {"by_kind": {k: summarise(rows, (k,)) for k in KINDS},
           "in_base": summarise(rows, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE")),
           "all": summarise(rows)}
    ib = agg["in_base"]
    H = {
        "D1": (agg["by_kind"]["OUT_OF_BASE"]["DIAGNOSE"]["solve"] >= 0.90
               and agg["by_kind"]["OUT_OF_BASE"]["DIAGNOSE"]["solve"]
               >= agg["by_kind"]["OUT_OF_BASE"]["QUERY_ONLY"]["solve"] + 0.80),
        "D2": ib["DIAGNOSE"]["solve"] >= ib["QUERY_ONLY"]["solve"] - 0.02,
        "D3": ib["DIAGNOSE"]["ops"] <= 1.02 * ib["QUERY_ONLY"]["ops"],
        "D4": ib["DIAGNOSE"]["expanded"] == 0,
        "D5": agg["all"]["DIAGNOSE"]["solve"] >= 0.95,
    }
    if all(H.values()):
        verdict = "QUERY_OR_INVENT_SUPPORTED"
    elif H["D1"] and H["D2"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    # descriptive cost crossover under a novelty base rate
    mixes = {}
    for p_novel in (0.0, 0.1, 0.25, 0.5, 0.75, 1.0):
        for label, inv_cost, d_cost in (
                ("OUT_OF_BASE", agg["by_kind"]["OUT_OF_BASE"]["INVENT_ALWAYS"]["ops"],
                 agg["by_kind"]["OUT_OF_BASE"]["DIAGNOSE"]["ops"]),):
            in_cost_i = ib["INVENT_ALWAYS"]["ops"]
            in_cost_d = ib["DIAGNOSE"]["ops"]
            mixes[f"novelty={p_novel:.2f}"] = {
                "INVENT_ALWAYS": round((1 - p_novel) * in_cost_i + p_novel * inv_cost, 1),
                "DIAGNOSE": round((1 - p_novel) * in_cost_d + p_novel * d_cost, 1)}
    res = {
        "schema": "cain42.rsi_decide1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-DECIDE-1-QUERY-OR-INVENT",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg,
        "per_seed": per_seed, "flags": H, "verdict": verdict, "cost_mix": mixes,
        "charged_ops": sum(r["arms"]["DIAGNOSE"]["ops"] for r in rows),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "DECIDE1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(agg, indent=1))
    print("flags", H, "verdict", verdict)
    print("mix", json.dumps(mixes, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
