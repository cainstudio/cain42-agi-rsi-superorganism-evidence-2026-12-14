#!/usr/bin/env python3
"""RSI-BUDGET-2 driver — calibrated expected-depth query budget."""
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
from cain.meta_evo_v10 import budget_estimator as E  # noqa: E402

OUT = REPO / "CAIN42_RSI_BUDGET2_CALIBRATED_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (30011, 30012, 30013)
N_TEST = 6
PER = 8
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
SPACES = ("S1", "S2", "S3")
SMALL_C0 = 16


def log_margin(c0):
    return (math.ceil(math.log2(c0)) if c0 > 1 else 0) + 1


def hybrid(c0, e_myopic):
    if c0 <= 1:
        return 0
    if c0 <= SMALL_C0:
        return log_margin(c0)
    return math.ceil(max(0.0, e_myopic)) + 1


def run_seed(seed):
    rows = []
    for name in SPACES:
        sp = E.SPACES[name]
        for T, k, r in GRID:
            for i in range(PER):
                f = E.features(sp, E.build_q(T, k, r, seed * 100 + i, True), seed)
                rows.append({"space": name, **f})
    return rows


def summarise(rows):
    out = {"n": len(rows)}
    for name in SPACES:
        R = [r for r in rows if r["space"] == name]
        ok = [r for r in R if r["identified"]]
        need = [r["needed"] for r in ok]
        mae_my = st.fmean(abs(r["e_myopic"] - r["needed"]) for r in ok) if ok else None
        mae_log = st.fmean(abs(r["e_log"] - r["needed"]) for r in ok) if ok else None
        out[name] = {
            "programs": len(E.SPACES[name]),
            "c0_median": st.median([r["c0"] for r in R]),
            "needed_mean": round(st.fmean(need), 3) if need else None,
            "mae_myopic": round(mae_my, 4) if mae_my is not None else None,
            "mae_log": round(mae_log, 4) if mae_log is not None else None,
            "coverage_log_margin": round(st.fmean(1 if log_margin(r["c0"]) >= r["needed"] else 0 for r in R), 6),
            "coverage_hybrid": round(st.fmean(1 if hybrid(r["c0"], r["e_myopic"]) >= r["needed"] else 0 for r in R), 6),
            "ident_hybrid": round(st.fmean(1 if (r["identified"] and r["needed"] <= hybrid(r["c0"], r["e_myopic"])) else 0 for r in R), 6),
            "planned_log": round(st.fmean(log_margin(r["c0"]) for r in R), 3),
            "planned_hybrid": round(st.fmean(hybrid(r["c0"], r["e_myopic"]) for r in R), 3),
            "post_ident_error": round(sum(1 for r in ok if not r["correct"]) / max(1, len(ok)), 6),
        }
    return out


def main():
    OUT.mkdir(exist_ok=True)
    resume = "--resume" in sys.argv
    dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
    dev = summarise(dev_rows)
    print("DEV", json.dumps(dev, indent=1), flush=True)

    if resume:
        pub0 = json.loads((OUT / "BUDGET2_RESULTS.json").read_text())
        psha = hashlib.sha256((OUT / "BUDGET2_PREREGISTRATION.json").read_bytes()).hexdigest()
        seeds = list(pub0["test_seeds"])
        ok, tsa = bool(pub0.get("rfc3161_verified")), pub0.get("tsa", "existing")
        print("RESUME prereg", psha[:16], "seeds", seeds, flush=True)
    else:
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|budget2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_budget2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-BUDGET-2-CALIBRATED",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a one-query margin make the budget rule universally safe, and can an "
                         "expected-depth estimator replace the loose log ceiling at scale?"),
            "rules": {
                "log_margin": "B = ceil(log2 C0) + 1",
                "expected_depth": "e_myopic = 1 + sum_part (|part|/C0) * log2(C_part) under the greedy elimination query",
                "hybrid": "B = ceil(log2 C0) + 1 if C0 <= 16 else ceil(e_myopic) + 1"},
            "spaces": {n: {"programs": len(E.SPACES[n])} for n in SPACES},
            "hypotheses": {
                "H1": "log-margin coverage == 1.0 in every space",
                "H2": "mae_myopic <= 0.6 x mae_log in S2 and S3",
                "H3": "hybrid coverage >= 0.99 in every space",
                "H4": "planned_hybrid <= 0.75 x planned_log in S2 and S3, and <= 1.05 x in S1",
                "H5": "hybrid identification >= 0.99 in every space and post_ident_error <= 0.02"},
            "decision": "CALIBRATED_BUDGET_SUPPORTED iff H1-H5; PARTIAL iff H1,H3,H5; else NOT_SUPPORTED.",
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "tasks_per_space_per_seed": len(GRID) * PER,
                       "test_seeds": seeds, "test_seeds_derived_from": beacon},
            "dev_base_rates": dev, "compute_policy": "all fits, probes and labels charged",
            "external_replications": 0,
        }
        (OUT / "BUDGET2_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(OUT / "BUDGET2_PREREGISTRATION.json")
        psha = hashlib.sha256((OUT / "BUDGET2_PREREGISTRATION.json").read_bytes()).hexdigest()
        print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    rows, per_seed = [], {}
    for s in seeds:
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = summarise(rr)
        print("seed", s, "done", flush=True)

    agg = summarise(rows)
    H = {
        "H1": all(agg[n]["coverage_log_margin"] == 1.0 for n in SPACES),
        "H2": (agg["S2"]["mae_myopic"] <= 0.6 * agg["S2"]["mae_log"]
               and agg["S3"]["mae_myopic"] <= 0.6 * agg["S3"]["mae_log"]),
        "H3": all(agg[n]["coverage_hybrid"] >= 0.99 for n in SPACES),
        "H4": (agg["S2"]["planned_hybrid"] <= 0.75 * agg["S2"]["planned_log"]
               and agg["S3"]["planned_hybrid"] <= 0.75 * agg["S3"]["planned_log"]
               and agg["S1"]["planned_hybrid"] <= 1.05 * agg["S1"]["planned_log"]),
        "H5": (all(agg[n]["ident_hybrid"] >= 0.99 for n in SPACES)
               and all(agg[n]["post_ident_error"] <= 0.02 for n in SPACES)),
    }
    if all(H.values()):
        verdict = "CALIBRATED_BUDGET_SUPPORTED"
    elif H["H1"] and H["H3"] and H["H5"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_budget2.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-BUDGET-2-CALIBRATED",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg,
        "per_seed": per_seed, "flags": H, "verdict": verdict,
        "charged_ops": sum(int(r.get("ops", 0)) for r in rows),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "BUDGET2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(agg, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
