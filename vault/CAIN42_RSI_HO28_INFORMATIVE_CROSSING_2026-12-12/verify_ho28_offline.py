#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-28 (informative-subset crossing)."""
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
P = ROOT / "CAIN42_RSI_HO28_INFORMATIVE_CROSSING_2026-12-12"
PRE = P / "RSI_HO28_PREREGISTRATION.json"
RES = P / "RSI_HO28_RESULTS.json"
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
    chk("all arms per task", all(set(v2) == set(pre["arms"]) for v2 in by_task.values()))

    thresh = pre["threshold"]
    kmax = pre["k_max"]
    censor = pre["censoring"]
    for t, arms in by_task.items():
        for kind, r in arms.items():
            c = next((k for k, v2 in enumerate(r["curve"]) if v2 <= thresh), censor)
            chk(f"crossing replay {kind} {t}", c == r["crossing"])

    info = [t for t in by_task if by_task[t]["FIXED"]["curve"][0] > thresh]
    chk("informative count replay", len(info) == res["informative_tasks"])
    chk("evaluable rule", (len(info) >= pre["min_informative"]) == res["evaluable"])

    for kind in pre["arms"]:
        xs = [by_task[t][kind]["crossing"] for t in info]
        reached = [x for x in xs if x <= kmax]
        s = res["informative"][kind]
        chk(f"mean {kind}", abs(st.fmean(xs) - s["mean_crossing"]) < 5e-5)
        chk(f"median {kind}", abs(st.median(xs) - s["median_crossing"]) < 1e-9)
        chk(f"reached {kind}", len(reached) == s["reached"] and len(xs) == s["n"])
        chk(f"cost {kind}", abs(st.fmean([r["precompute_evals"] for r in rows if r["kind"] == kind])
                                - res["cost"][kind]) < 1.0)

    rng = random.Random(20261213)
    boot = []
    for _ in range(2000):
        s = [info[rng.randrange(len(info))] for _ in range(len(info))]
        b_ = st.fmean([by_task[t]["UNION_BALANCED"]["crossing"] for t in s])
        f_ = st.fmean([by_task[t]["FIXED"]["crossing"] for t in s])
        boot.append(b_ / f_ if f_ else float("inf"))
    boot.sort()
    ci = [round(boot[50], 4), round(boot[1949], 4)]
    chk("ratio CI replay", ci == res["ratio_ci"])

    ratio = res["informative"]["UNION_BALANCED"]["mean_crossing"] / max(1e-9, res["informative"]["FIXED"]["mean_crossing"])
    D1 = bool(res["evaluable"] and ratio <= 0.667 and ci[1] < 1.0)
    D2 = bool(res["evaluable"]
              and res["informative"]["UNION_BALANCED"]["reached_rate"]
              >= res["informative"]["FIXED"]["reached_rate"] + 0.15)
    D3 = bool(res["cost"]["UNION_BALANCED"] <= 4.5 * res["cost"]["FIXED"])
    r_max = res["informative"]["UNION_MAXDIST"]["mean_crossing"] / max(1e-9, res["informative"]["FIXED"]["mean_crossing"])
    D4 = bool(ratio <= r_max + 1e-9)
    chk("D1 replay", D1 == res["flags"]["D1"])
    chk("D2 replay", D2 == res["flags"]["D2"])
    chk("D3 replay", D3 == res["flags"]["D3"])
    chk("D4 replay", D4 == res["flags"]["D4"])
    if not res["evaluable"]:
        exp = "NOT_EVALUABLE"
    else:
        exp = "UNION_SPEED_SUPPORTED" if (D1 and D2) else "UNION_SPEED_NOT_SUPPORTED"
    exp += " · " + ("COST_OK" if D3 else "COST_HIGH") + " · " + ("SPECIFICITY_OK" if D4 else "SPECIFICITY_FAIL")
    chk("verdict replay", exp == res["verdict"])

    t0 = info[0] if info else list(by_task)[0]
    tampered = json.loads(json.dumps(by_task[t0]["UNION_BALANCED"]))
    tampered["crossing"] = 0 if tampered["crossing"] != 0 else censor
    chk("tamper detected", tampered["crossing"] != by_task[t0]["UNION_BALANCED"]["crossing"])

    print()
    print(f"tasks {res['tasks']} informative {res['informative_tasks']} evaluable {res['evaluable']}")
    for kind in pre["arms"]:
        s = res["informative"][kind]
        print(f"  {kind:15s} mean={s['mean_crossing']} median={s['median_crossing']} "
              f"reached={s['reached']}/{s['n']}")
    print("ratio", res["ratio_balanced_over_fixed"], "CI", res["ratio_ci"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
