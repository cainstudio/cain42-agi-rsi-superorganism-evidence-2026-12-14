#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-32 (truth repair)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import random
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO32_TRUTH_REPAIR_2026-12-12"
PRE = P / "RSI_HO32_PREREGISTRATION.json"
RES = P / "RSI_HO32_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def seed_int(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def boot_ci(vals, seed):
    rng = random.Random(seed)
    n = len(vals)
    bs = sorted(st.fmean(rng.choice(vals) for _ in range(n)) for _ in range(2000))
    return [round(bs[50], 6), round(bs[1949], 6)]


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    chk("RFC3161", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg hash", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items() if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes", not bad, ",".join(bad))
    chk("task count", res["tasks"] == pre["tasks"])
    rows = res["raw_rows"]
    chk("rows", len(rows) == pre["tasks"] * len(pre["budgets"]) * len(pre["arms"]))

    # T1: truth strictly larger than battery for every cell
    T1 = all(r["n_truth"] > r["n_battery"] for r in rows)
    chk("T1 truth superset", T1 == res["flags"]["T1"])

    for arm in pre["arms"]:
        for budget in pre["budgets"]:
            sub = [r for r in rows if r["arm"] == arm and r["budget"] == budget]
            rep = st.fmean([1.0 if r["accepted"] else 0.0 for r in sub])
            tru = st.fmean([1.0 if r["true_ok"] else 0.0 for r in sub])
            s = res["summary"][f"{arm}@{budget}"]
            chk(f"reported {arm}@{budget}", abs(rep - s["reported"]) < 1e-6)
            chk(f"true {arm}@{budget}", abs(tru - s["true"]) < 1e-6)
            chk(f"gap {arm}@{budget}", abs((rep - tru) - s["gap"]) < 1e-6)
            chk(f"fp {arm}@{budget}",
                sum(1 for r in sub if r["accepted"] and not r["true_ok"]) == s["false_accepts"])

    T2 = all(abs(res["summary"][f"UNION_BATTERY@{b}"]["gap"]) <= 1e-9 for b in pre["budgets"])
    chk("T2 repair gap-free", T2 == res["flags"]["T2"])

    # per-task gap bootstrap for the endpoint difference
    gap_task = {}
    for r in rows:
        gap_task[(r["arm"], r["budget"], (r["seed"], r["idx"]))] = (
            (1.0 if r["accepted"] else 0.0) - (1.0 if r["true_ok"] else 0.0))
    tasks = sorted({(r["seed"], r["idx"]) for r in rows})
    rng = random.Random(20261214)
    diffs = []
    for _ in range(2000):
        smp = [tasks[rng.randrange(len(tasks))] for _ in range(len(tasks))]
        g0 = st.fmean([gap_task[("OLD", pre["budgets"][0], t)] for t in smp])
        g1 = st.fmean([gap_task[("OLD", pre["budgets"][-1], t)] for t in smp])
        diffs.append(g0 - g1)
    diffs.sort()
    ci = [round(diffs[50], 6), round(diffs[1949], 6)]
    chk("endpoint CI replay", ci == res["gap800_minus_gap51200_ci"])
    chk("non-monotone classification", (ci[0] <= 0.0) == res["non_monotone"])
    chk("verdict replay", ("TRUTH_REPAIR_SUPPORTED" if (T1 and T2) else "TRUTH_REPAIR_NOT_SUPPORTED")
        == res["verdict"])

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["arm"] == "OLD" and r["budget"] == pre["budgets"][-1] and r["seed"] == pre["seeds"][0] and r["idx"] == 0:
            r["true_ok"] = not r["true_ok"]
    tr = st.fmean([1.0 if r["true_ok"] else 0.0 for r in t
                   if r["arm"] == "OLD" and r["budget"] == pre["budgets"][-1]])
    chk("tamper detected",
        abs(tr - res["summary"][f"OLD@{pre['budgets'][-1]}"]["true"]) > 1e-9)

    print()
    for b in pre["budgets"]:
        o = res["summary"][f"OLD@{b}"]
        u = res["summary"][f"UNION_BATTERY@{b}"]
        print(f"budget {b:6d} OLD gap={o['gap']:+.4f} {o['gap_ci']} fp={o['false_accepts']:2d} "
              f"| UNION rep={u['reported']:.4f} true={u['true']:.4f}")
    print("endpoint CI", res["gap800_minus_gap51200_ci"], "non_monotone", res["non_monotone"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
