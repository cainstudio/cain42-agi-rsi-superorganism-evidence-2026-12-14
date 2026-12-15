#!/usr/bin/env python3
"""RSI-ABSTAIN-1 driver — preregistration, confirmatory run, aggregates.

Dev seeds measure base rates only; the preregistration is frozen (RFC-3161) before the
fresh test seeds are generated from a drand beacon. The module never reads hidden_eval when
fitting, committing or abstaining.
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

OUT = REPO / "CAIN42_RSI_ABSTAIN1_VERSION_SPACE_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99001, 99002, 99003, 99004)
N_TEST = 8
GRID = [(T, k, red) for T in (8, 10, 12) for k in (2, -2)
        for red in ("sum", "max", "last", "abs_max")]
ARMS = ("COMMIT_OCCAM", "COMMIT_VAL", "ABSTAIN", "ABSTAIN_SYN", "MAJORITY", "QUERY_1", "ORACLE")


def run(seed):
    rows = []
    for T, k, red in GRID:
        for amb in (True, False):
            t = A.build_task(T, k, red, seed, amb)
            r = A.evaluate_task(t)
            r["_seed"] = seed
            rows.append(r)
    return rows


def summarise(rows, subset=None):
    R = rows if subset is None else [r for r in rows if r["ambiguous"] == subset]
    out = {"n": len(R)}
    for a in ARMS:
        c = [r["arms"][a] for r in R]
        com = sum(1 for x, _ in c if x)
        wrong = sum(1 for x, ok in c if x and not ok)
        out[a] = {"coverage": round(com / max(1, len(c)), 6),
                  "selective_error": round(wrong / max(1, com), 6),
                  "unsafe_commits": wrong,
                  "correct": sum(1 for x, ok in c if x and ok)}
    out["n_consistent_mean"] = round(st.fmean(r["n_consistent"] for r in R), 3)
    out["n_behaviours_mean"] = round(st.fmean(r["n_behaviours"] for r in R), 3)
    out["query_resolved_rate"] = round(st.fmean(r["query_resolved"] for r in R), 6)
    return out


def flags(agg_all, agg_amb, agg_id):
    def sel(a, g): return g[a]["selective_error"]
    def cov(a, g): return g[a]["coverage"]
    err_tasks = [r for r in agg_all["_rows"] if r["arms"]["COMMIT_OCCAM"][0]
                 and not r["arms"]["COMMIT_OCCAM"][1]]
    recalled = sum(1 for r in err_tasks if not r["arms"]["ABSTAIN"][0])
    H = {
        "H1": sel("COMMIT_OCCAM", agg_amb) >= 0.80,
        "H2": sel("ABSTAIN", agg_all) <= 0.02 and cov("ABSTAIN", agg_all) >= 0.30,
        "H3": (sel("ABSTAIN", agg_all) < sel("COMMIT_VAL", agg_all)
               and agg_all["ABSTAIN"]["unsafe_commits"] == 0
               and agg_all["COMMIT_VAL"]["unsafe_commits"] > 0),
        "H4": (recalled / max(1, len(err_tasks))) >= 0.95,
        "H5": sel("MAJORITY", agg_amb) >= 0.50,
        "H6": sel("QUERY_1", agg_amb) >= 0.10,
    }
    H["error_recall"] = round(recalled / max(1, len(err_tasks)), 6)
    H["n_commit_errors"] = len(err_tasks)
    return H


def main():
    OUT.mkdir(exist_ok=True)
    dev_rows = [r for s in DEV_SEEDS for r in run(s)]
    dev = {"all": summarise(dev_rows), "ambiguous": summarise(dev_rows, True),
           "identifiable": summarise(dev_rows, False)}
    print("DEV", json.dumps(dev["all"], indent=1), flush=True)

    beacon = get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])
    test_seeds = []
    i = 0
    while len(test_seeds) < N_TEST:
        s = int.from_bytes(hashlib.sha256(bb + b"|abstain1|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in test_seeds:
            test_seeds.append(s)
        i += 1

    pre = {
        "schema": "cain42.rsi_abstain1.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-ABSTAIN-1-VERSION-SPACE",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("Can the synthesis stack detect that its induced program is "
                     "underdetermined by the visible data, and abstain instead of silently "
                     "committing to a program that fails on unseen inputs?"),
        "mechanism": ("Version-space disagreement: keep every program consistent with the "
                      "visible examples; if two of them disagree on unlabeled probe inputs, "
                      "the target is not identified by the evidence, so abstain."),
        "hypothesis_space": "IDENTITY(red) + LEN_SCALE(T,k,red), T in {6,8,10,12,16}, k in {-3,-2,-1,2,3}, 4 reducers = 104 programs",
        "tasks": ("true LEN_SCALE(T*,k*,red*), T* in {8,10,12}, k* in {2,-2}, 4 reducers; "
                  "AMBIGUOUS: visible lists all shorter than T* (gate never exercised); "
                  "IDENTIFIABLE: visible lists span T*; hidden lists always >= T*."),
        "arms": list(ARMS),
        "endpoints": {
            "coverage": "committed / tasks",
            "selective_error": "wrong committed / committed",
            "unsafe_commits": "wrong committed (silent failures)",
            "error_recall": "fraction of COMMIT_OCCAM errors that ABSTAIN abstains on"},
        "hypotheses": {
            "H1": "on AMBIGUOUS tasks, COMMIT_OCCAM selective_error >= 0.80",
            "H2": "ABSTAIN selective_error <= 0.02 and coverage >= 0.30 (all tasks)",
            "H3": "ABSTAIN selective_error < COMMIT_VAL; ABSTAIN unsafe_commits == 0 and COMMIT_VAL unsafe_commits > 0",
            "H4": "error_recall >= 0.95",
            "H5": "MAJORITY selective_error on AMBIGUOUS >= 0.50 (disagreement cannot select)",
            "H6": "QUERY_1 selective_error on AMBIGUOUS >= 0.10 (one label insufficient)"},
        "decision": ("CALIBRATED_ABSTENTION_SUPPORTED iff H1,H2,H3,H4; "
                     "PARTIAL iff H1,H2; else NOT_SUPPORTED. H5,H6 are corroborating."),
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_seed": len(GRID) * 2, "test_seeds_derived_from": beacon},
        "compute_policy": "all fit, probe and query primitive applications charged",
        "dev_base_rates": dev,
        "external_replications": 0,
    }
    (OUT / "ABSTAIN1_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(OUT / "ABSTAIN1_PREREGISTRATION.json")
    pre_sha = hashlib.sha256((OUT / "ABSTAIN1_PREREGISTRATION.json").read_bytes()).hexdigest()
    print("prereg sha", pre_sha, "rfc3161", ok, tsa, "test_seeds", test_seeds, flush=True)

    test_rows = []
    per_seed = {}
    for s in test_seeds:
        rows = run(s)
        test_rows.extend(rows)
        per_seed[str(s)] = summarise(rows)
        print("seed", s, "done", flush=True)

    all_rows = test_rows
    agg = {"all": summarise(all_rows), "ambiguous": summarise(all_rows, True),
           "identifiable": summarise(all_rows, False)}
    agg["all"]["_rows"] = all_rows
    H = flags(agg["all"], agg["ambiguous"], agg["identifiable"])
    if H["H1"] and H["H2"] and H["H3"] and H["H4"]:
        verdict = "CALIBRATED_ABSTENTION_SUPPORTED"
    elif H["H1"] and H["H2"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_abstain1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-ABSTAIN-1-VERSION-SPACE",
        "prereg_sha256": pre_sha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": test_seeds, "n_tasks": len(all_rows),
        "aggregate": {k: {kk: vv for kk, vv in v.items() if kk != "_rows"}
                      for k, v in agg.items()},
        "per_seed": per_seed, "flags": H, "verdict": verdict,
        "charged_ops": sum(r["fit_ops"] + r["probe_ops"] + r["query_ops"] for r in all_rows),
        "external_replications": 0, "model_calls": 0,
        "rows": [{k: v for k, v in r.items() if k != "_rows"} for r in all_rows],
    }
    (OUT / "ABSTAIN1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["aggregate"], indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
