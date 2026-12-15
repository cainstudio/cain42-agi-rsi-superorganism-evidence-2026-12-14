#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-31 (calibration curve)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO31_CALIBRATION_CURVE_2026-12-12"
PRE = P / "RSI_HO31_PREREGISTRATION.json"
RES = P / "RSI_HO31_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def spearman(xs, ys):
    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2.0 + 1.0
            i = j + 1
        return r
    a, b = ranks(xs), ranks(ys)
    ma, mb = st.fmean(a), st.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a) ** 0.5
    db = sum((y - mb) ** 2 for y in b) ** 0.5
    return num / (da * db) if da and db else 0.0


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

    gaps_old = [res["summary"][f"OLD@{b}"]["gap"] for b in pre["budgets"]]
    gaps_union = [res["summary"][f"UNION_BATTERY@{b}"]["gap"] for b in pre["budgets"]]
    rho = spearman(pre["budgets"], gaps_old)
    chk("rho replay", abs(rho - res["spearman_budget_gap_old"]) < 1e-4)
    V1 = bool(rho <= -0.8)
    V2 = bool(all(abs(g) <= 0.01 for g in gaps_union))
    V3 = bool(gaps_old[0] - gaps_old[-1] >= 0.10)
    chk("V1 replay", V1 == res["flags"]["V1"])
    chk("V2 replay", V2 == res["flags"]["V2"])
    chk("V3 replay", V3 == res["flags"]["V3"])
    exp = "CALIBRATION_CURVE_SUPPORTED" if (V1 and V2 and V3) else "CALIBRATION_CURVE_NOT_SUPPORTED"
    chk("verdict replay", exp == res["verdict"])
    chk("repair is gap-free everywhere",
        all(not (r["accepted"] and not r["true_ok"])
            for r in rows if r["arm"] == "UNION_BATTERY"))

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
        print(f"budget {b:6d} OLD gap={o['gap']:+.4f} fp={o['false_accepts']} | UNION gap={u['gap']:+.4f}")
    print("rho", res["spearman_budget_gap_old"], "flags", V1, V2, V3)
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
