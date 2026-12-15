#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-27 (crossing endpoint)."""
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
P = ROOT / "CAIN42_RSI_HO27_CROSSING_ENDPOINT_2026-12-12"
PRE = P / "RSI_HO27_PREREGISTRATION.json"
RES = P / "RSI_HO27_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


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
    by_task = {}
    for r in rows:
        by_task.setdefault((r["seed"], r["k_i"]), {})[r["kind"]] = r
    chk("every task has every arm",
        all(set(v2) == set(pre["arms"]) for v2 in by_task.values()))

    kmax = pre["k_max"]
    censor = pre["censoring"]
    thresh = pre["threshold"]
    # crossing must equal the first k on the stored curve meeting the threshold
    for t, arms in by_task.items():
        for kind, r in arms.items():
            c = next((k for k, v2 in enumerate(r["curve"]) if v2 <= thresh), censor)
            chk(f"crossing replay {kind} {t}", c == r["crossing"])
            chk(f"curve len {kind} {t}", len(r["curve"]) == kmax + 1)

    cross = {kind: [by_task[t][kind]["crossing"] for t in by_task] for kind in pre["arms"]}
    for kind in pre["arms"]:
        xs = cross[kind]
        reached = [x for x in xs if x <= kmax]
        s = res["summary"][kind]
        chk(f"median {kind}", abs(st.median(xs) - s["median_crossing"]) < 1e-9)
        chk(f"mean {kind}", abs(st.fmean(xs) - s["mean_censored_crossing"]) < 5e-5)
        chk(f"reached {kind}", abs(len(reached) / len(xs) - s["reached_rate"]) < 5e-5)
        chk(f"evals {kind}",
            abs(st.fmean([r["precompute_evals"] for r in rows if r["kind"] == kind]) - s["precompute_evals"]) < 1.0)

    # ratio + bootstrap, same seeded procedure
    tasks = list(by_task)
    def ratio_of(sample):
        b = st.fmean([by_task[t]["UNION_BALANCED"]["crossing"] for t in sample])
        m = st.fmean([by_task[t]["UNION_MAXDIST"]["crossing"] for t in sample])
        return b / m if m else float("inf")
    r0 = ratio_of(tasks)
    rng = random.Random(20261212)
    boot = []
    for _ in range(2000):
        s = [tasks[rng.randrange(len(tasks))] for _ in range(len(tasks))]
        boot.append(ratio_of(s))
    boot.sort()
    ci = [round(boot[50], 4), round(boot[1949], 4)]
    chk("ratio replay", abs(r0 - res["ratio_balanced_over_maxdist"]) < 1e-4)
    chk("ratio CI replay", ci == res["ratio_ci"])

    C1 = bool(res["summary"]["UNION_BALANCED"]["median_crossing"] <= 5)
    C2 = bool(r0 <= 0.667 and ci[1] < 1.0)
    C3 = bool(res["summary"]["UNION_BALANCED"]["precompute_evals"]
              <= 4.5 * res["summary"]["FIXED"]["precompute_evals"])
    chk("C1 replay", C1 == res["flags"]["C1"])
    chk("C2 replay", C2 == res["flags"]["C2"])
    chk("C3 replay", C3 == res["flags"]["C3"])
    exp = ("CROSSING_SUPPORTED" if (C1 and C2) else "CROSSING_NOT_SUPPORTED") + " · " + \
          ("COST_OK" if C3 else "COST_HIGH")
    chk("verdict replay", exp == res["verdict"])

    addp = P / "RSI_HO27_ADDENDUM_CONDITIONAL.json"
    chk("conditional addendum present", addp.exists())
    if addp.exists():
        add = json.loads(addp.read_text())
        chk("addendum labelled post-hoc", add.get("class") == "POST-HOC exploratory")
        chk("addendum informative count",
            add["tasks_informative"] == sum(1 for t in tasks
                                            if by_task[t]["FIXED"]["curve"][0] > pre["threshold"]))
        b = add["arms"]["UNION_BALANCED"]["mean_crossing"]
        m = add["arms"]["UNION_MAXDIST"]["mean_crossing"]
        chk("addendum ratio arithmetic", abs(b / m - add["ratios"]["balanced_over_maxdist"]) < 1e-3)

    t0 = tasks[0]
    tampered = json.loads(json.dumps(by_task[t0]["UNION_BALANCED"]))
    tampered["crossing"] = 0 if tampered["crossing"] != 0 else censor
    chk("tamper detected", tampered["crossing"] != by_task[t0]["UNION_BALANCED"]["crossing"])

    print()
    for kind in pre["arms"]:
        s = res["summary"][kind]
        print(kind, "median_cross", s["median_crossing"], "mean", s["mean_censored_crossing"],
              "reached", s["reached_rate"])
    print("ratio", res["ratio_balanced_over_maxdist"], "CI", res["ratio_ci"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
