#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-30 (depth-4 re-audit)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO30_DEPTH4_REAUDIT_2026-12-12"
PRE = P / "RSI_HO30_PREREGISTRATION.json"
RES = P / "RSI_HO30_RESULTS.json"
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
    chk("rows", len(rows) == pre["tasks"] * len(pre["arms"]))

    for arm in pre["arms"]:
        sub = [r for r in rows if r["arm"] == arm]
        rep = st.fmean([1.0 if r["accepted"] else 0.0 for r in sub])
        tru = st.fmean([1.0 if r["true_ok"] else 0.0 for r in sub])
        s = res["summary"][arm]
        chk(f"reported {arm}", abs(rep - s["reported"]) < 1e-6)
        chk(f"true {arm}", abs(tru - s["true"]) < 1e-6)
        chk(f"gap {arm}", abs((rep - tru) - s["gap"]) < 1e-6)
        chk(f"fp {arm}", sum(1 for r in sub if r["accepted"] and not r["true_ok"]) == s["false_accepts"])
        chk(f"ops {arm}", abs(st.fmean([r["ops"] for r in sub]) - s["mean_ops"]) < 1.0)

    pub = pre["published_figure"]
    R0 = bool(abs(res["summary"]["OLD"]["reported"] - pub) <= 0.10)
    chk("R0 replay", R0 == res["R0"])
    cal = res["summary"]["UNION_BATTERY"]["true"]
    exp = ("NOT_COMPARABLE" if not R0
           else ("PUBLISHED_CLAIM_INFLATED" if cal <= pub - 0.05 else "PUBLISHED_CLAIM_ROBUST"))
    chk("verdict replay", exp == res["verdict"])
    chk("calibrated value matches summary", abs(cal - res["calibrated_true"]) < 1e-9)
    chk("no false accepts in calibrated arm",
        all(not (r["accepted"] and not r["true_ok"])
            for r in rows if r["arm"] == "UNION_BATTERY"))
    chk("old arm gap positive at this budget", res["summary"]["OLD"]["gap"] > 0.0)

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["arm"] == "OLD" and r["seed"] == pre["seeds"][0] and r["idx"] == 0:
            r["true_ok"] = not r["true_ok"]
    tru2 = st.fmean([1.0 if r["true_ok"] else 0.0 for r in t if r["arm"] == "OLD"])
    chk("tamper detected", abs(tru2 - res["summary"]["OLD"]["true"]) > 1e-9)

    print()
    for arm in pre["arms"]:
        s = res["summary"][arm]
        print(f"{arm:14s} reported={s['reported']:.4f} true={s['true']:.4f} gap={s['gap']:+.4f} fp={s['false_accepts']}")
    print(f"published={pub} R0={R0} calibrated={cal:.4f} -> {res['verdict']}")
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
