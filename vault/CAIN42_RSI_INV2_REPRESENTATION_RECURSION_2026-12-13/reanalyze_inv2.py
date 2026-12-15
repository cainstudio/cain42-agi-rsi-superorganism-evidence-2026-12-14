#!/usr/bin/env python3
"""Reanalysis of RSI-INV-2 with paired statistics.

The preregistered Fisher exact test treats the two arms as independent samples. They were run
on the same seeds, so the correct test is a paired exact (McNemar) test on discordant pairs.
This script reports BOTH; the paired test is primary for interpretation. It also recomputes the
cost ratios on the six seeds where the expensive arms were run.

Inputs:  INV2_RESULTS.json (raw_rows)
Output:  INV2_STATS_PAIRED.json
"""
import json
import math
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / "INV2_RESULTS.json").read_text())
ROWS = D["raw_rows"]


def cp_lower(k, n, alpha=0.05):
    if n == 0:
        return 0.0
    if k == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = 0.0
        for i in range(k, n + 1):
            cdf += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                            + i * math.log(mid) + (n - i) * math.log(1 - mid))
        if cdf < alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def mcnemar(a, b, fam, batches):
    def idx(arm):
        return {(r["batch"], r["seed"], r["shift"]): r for r in ROWS
                if r["arm"] == arm and r["family"] == fam and r["batch"] in batches}
    A, B = idx(a), idx(b)
    keys = sorted(set(A) & set(B))
    win = sum(1 for k in keys if A[k]["solved"] and not B[k]["solved"])
    loss = sum(1 for k in keys if B[k]["solved"] and not A[k]["solved"])
    n = win + loss
    p = sum(math.comb(n, i) for i in range(win, n + 1)) / 2 ** n if n else 1.0
    return {"arm": a, "baseline": b, "family": fam, "pairs": len(keys),
            "arm_solves": sum(1 for k in keys if A[k]["solved"]),
            "base_solves": sum(1 for k in keys if B[k]["solved"]),
            "discordant_win": win, "discordant_loss": loss, "mcnemar_p": p,
            "cp_lower_arm": cp_lower(sum(1 for k in keys if A[k]["solved"]), len(keys))}


CONTRASTS = [
    ("P1", "ITER1", "BASE57", "H8", ("confirm",)),
    ("P2", "ITER2", "BASE57", "H12", ("confirm",)),
    ("P5a", "LIN_ITER1", "LIN_BASE", "L1", ("confirm",)),
    ("P5b", "LIN_ITER1", "LIN_BASE", "L2", ("confirm",)),
    ("P7a", "ITER1", "BASE57", "H8s", ("confirm",)),
    ("P7b", "ITER2", "BASE57", "H12s", ("confirm",)),
    ("P10a", "ITER1", "BASE57", "H8", ("repl",)),
    ("P10b", "ITER2", "BASE57", "H12", ("repl",)),
    ("P10c", "LIN_ITER1", "LIN_BASE", "L1", ("repl",)),
    ("P10d", "ITER1", "BASE57", "H8s", ("repl",)),
    ("P10e", "ITER2", "BASE57", "H12s", ("repl",)),
]

tests = []
for name, a, b, fam, batches in CONTRASTS:
    t = mcnemar(a, b, fam, batches)
    t["id"] = name
    t["batches"] = list(batches)
    tests.append(t)

primary = [t for t in tests if t["id"] in ("P1", "P2", "P5a", "P5b", "P7a", "P7b")]
order = sorted(range(len(primary)), key=lambda i: primary[i]["mcnemar_p"])
m = len(primary)
running = 0.0
for rank, i in enumerate(order):
    adj = min(1.0, (m - rank) * primary[i]["mcnemar_p"])
    running = max(running, adj)
    primary[i]["holm_adjusted_p"] = running


def matched_ops(a, b, fam):
    A = {(r["seed"], r["shift"]): r for r in ROWS
         if r["arm"] == a and r["family"] == fam and r["batch"] == "confirm"}
    B = {(r["seed"], r["shift"]): r for r in ROWS
         if r["arm"] == b and r["family"] == fam and r["batch"] == "expensive"}
    keys = sorted(set(A) & set(B))
    ra = [A[k]["ops"] for k in keys]
    rb = [B[k]["ops"] for k in keys]
    return {"arm": a, "baseline": b, "family": fam, "n": len(keys),
            "arm_mean_ops": st.fmean(ra) if ra else None,
            "baseline_mean_ops": st.fmean(rb) if rb else None,
            "ratio": (st.fmean(ra) / st.fmean(rb)) if ra and rb else None,
            "arm_solves": sum(1 for k in keys if A[k]["solved"]),
            "baseline_solves": sum(1 for k in keys if B[k]["solved"])}


ratios = [matched_ops(a, b, f) for a, b, f in (
    ("ITER1", "FLAT2", "H8"),
    ("ITER1", "QUAD57", "H8"),
    ("ITER2", "TRIPLE1", "H12"),
    ("ITER2", "FLAT2", "H12"),
    ("ITER2", "QUAD57", "H12"),
    ("ITER2", "TRIPLE1", "H12s"),
    ("ITER2", "FLAT2", "H12s"),
)]

out = {
    "schema": "cain42.rsi_inv2.paired_stats.v1",
    "status_line": D["status_line"],
    "study_id": D["study_id"],
    "prereg_sha256": D["prereg_sha256"],
    "note": "Preregistered Fisher tests are retained in INV2_RESULTS.json. This file adds the "
            "appropriate paired exact (McNemar) tests and matched-subset cost ratios. The "
            "paired test is weaker than the independent-sample Fisher test and is the honest "
            "primary inference.",
    "tests": tests,
    "matched_cost_ratios": ratios,
    "verdict_unchanged": D["verdict"],
}
(HERE / "INV2_STATS_PAIRED.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
