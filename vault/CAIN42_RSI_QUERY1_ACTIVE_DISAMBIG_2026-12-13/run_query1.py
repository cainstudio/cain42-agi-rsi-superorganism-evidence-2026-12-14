#!/usr/bin/env python3
"""RSI-QUERY-1 — active experiment design for disambiguating an underdetermined program.

ABSTAIN-1 showed the stack can detect that its induced program is underdetermined and
abstain (0 unsafe commits at 0.346 coverage). This study asks the next question: when the
system abstains, can it *choose the experiment* that resolves the ambiguity fastest?

Arms (query strategies over the same consistent-program set):
  NONE          do not query; identified iff already behaviourally unique (ABSTAIN-1)
  random        query a random admissible input
  max_distinct  query the input with the most distinct predicted behaviours
  split_entropy query the input that minimises the largest behaviour class
  pairwise      query the input that separates the most behaviour-class pairs
A query costs one label from the true function at a system-chosen input and is charged.

Identification is judged on a held-out check set (disjoint random inputs at the same lengths),
never on the query pool, and never on hidden_eval.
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
from cain.meta_evo_v10 import abstain_version_space as A  # noqa: E402

OUT = REPO / "CAIN42_RSI_QUERY1_ACTIVE_DISAMBIG_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99101, 99102, 99103)
N_TEST = 8
GRID = [(T, k, red) for T in (8, 10, 12) for k in (2, -2)
        for red in ("sum", "max", "last", "abs_max")]
STRATS = ("random", "max_distinct", "split_entropy", "pairwise")
BUDGETS = (1, 2, 3, 5)


def run_seed(seed):
    rows = []
    for T, k, red in GRID:
        for amb in (True, False):
            task = A.build_task_q(T, k, red, seed, amb)
            rec = {"ambiguous": amb, "T": T, "k": k, "red": red, "arms": {}}
            # NONE: fit only
            cons, fit_ops = A.fit_version_space(task)
            check = task["check"]
            uniq = len({tuple(str(A.safe(p[1], x)) for x in check) for p in cons}) == 1
            ok = bool(cons and uniq and all(A.safe(cons[0][1], x) == y for x, y in task["hidden"]))
            rec["arms"]["NONE"] = {"identified": bool(cons and uniq), "queries": 0,
                                   "correct": ok, "ops": fit_ops}
            for s in STRATS:
                rec["arms"][s] = A.active_identify(task, s, budget=max(BUDGETS), seed=seed)
            rows.append(rec)
    return rows


def summarise(rows, budget, amb=None):
    R = [r for r in rows if amb is None or r["ambiguous"] == amb]
    out = {"n": len(R)}
    for a in ("NONE",) + STRATS:
        if a == "NONE":
            ident = [r["arms"][a]["identified"] for r in R]
            q = [0 for _ in R]
            ok = [r["arms"][a]["correct"] for r in R]
            ops = [r["arms"][a]["ops"] for r in R]
        else:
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
    print("DEV", json.dumps(dev["b3"]["ambiguous"], indent=1), flush=True)

    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_TEST:
        s = int.from_bytes(hashlib.sha256(bb + b"|query1|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in seeds:
            seeds.append(s)
        i += 1

    pre = {
        "schema": "cain42.rsi_query1.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-QUERY-1-ACTIVE-DISAMBIGUATION",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("When the version space is underdetermined, can the system choose the "
                     "input whose label most reduces ambiguity, and resolve it in few queries?"),
        "mechanism": ("Greedy information strategies over the consistent-program set: pick the "
                      "admissible input that maximises behaviour separation; query its label; "
                      "restrict the version space; repeat."),
        "arms": ["NONE"] + list(STRATS),
        "budgets": list(BUDGETS),
        "identification_criterion": ("one behaviour class on a held-out check set of disjoint "
                                     "random inputs (4 per length); query pool never used for "
                                     "the criterion; hidden_eval never read"),
        "hypotheses": {
            "Q1": "pairwise ident_rate at budget 3 >= 0.90 on ambiguous tasks",
            "Q2": "pairwise mean_queries at budget 5 <= 0.5 x random mean_queries",
            "Q3": "post_ident_error <= 0.02 for every active strategy at budget 5",
            "Q4": "at budget 1, pairwise ident_rate >= 1.5 x random ident_rate",
            "Q5": "pairwise mean_ops at budget 5 <= 3.0 x the fit-only cost (NONE)"},
        "decision": "ACTIVE_DISAMBIGUATION_SUPPORTED iff Q1,Q2,Q3; PARTIAL iff Q1; else NOT_SUPPORTED. Q4,Q5 corroborating.",
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_seed": len(GRID) * 2, "test_seeds_derived_from": beacon},
        "dev_base_rates": dev,
        "compute_policy": "every program evaluation and every oracle label charged",
        "external_replications": 0,
    }
    (OUT / "QUERY1_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(OUT / "QUERY1_PREREGISTRATION.json")
    psha = hashlib.sha256((OUT / "QUERY1_PREREGISTRATION.json").read_bytes()).hexdigest()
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
    a3 = agg["b3"]["ambiguous"]
    a5 = agg["b5"]["ambiguous"]
    a5all = agg["b5"]["all"]
    a1 = agg["b1"]["ambiguous"]
    fit_ops = a5["NONE"]["mean_ops"] if a5["NONE"]["mean_ops"] else 1.0
    H = {
        "Q1": a3["pairwise"]["ident_rate"] >= 0.90,
        "Q2": a5["pairwise"]["mean_queries"] <= 0.5 * max(1e-9, a5["random"]["mean_queries"]),
        "Q3": all(a5[s]["post_ident_error"] <= 0.02 for s in STRATS),
        "Q4": a1["pairwise"]["ident_rate"] >= 1.5 * max(1e-9, a1["random"]["ident_rate"]),
        "Q5": a5["pairwise"]["mean_ops"] <= 3.0 * fit_ops,
    }
    if H["Q1"] and H["Q2"] and H["Q3"]:
        verdict = "ACTIVE_DISAMBIGUATION_SUPPORTED"
    elif H["Q1"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_query1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-QUERY-1-ACTIVE-DISAMBIGUATION",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg,
        "per_seed": per_seed, "flags": H, "verdict": verdict,
        "charged_ops": sum(r["arms"]["pairwise"]["ops"] for r in rows),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "QUERY1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"b1_amb": agg["b1"]["ambiguous"], "b3_amb": agg["b3"]["ambiguous"],
                      "b5_amb": agg["b5"]["ambiguous"], "b5_all": agg["b5"]["all"]}, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
