#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-29 (calibrated loop)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO29_CALIBRATED_LOOP_2026-12-12"
PRE = P / "RSI_HO29_PREREGISTRATION.json"
RES = P / "RSI_HO29_RESULTS.json"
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
        chk(f"false accepts {arm}", sum(1 for r in sub if r["accepted"] and not r["true_ok"]) == s["false_accepts"])
        chk(f"true solves {arm}", sum(1 for r in sub if r["true_ok"]) == s["true_solves"])
        chk(f"ops {arm}", abs(st.fmean([r["ops"] for r in sub]) - s["mean_ops"]) < 1.0)
        chk(f"ops decomposition {arm}",
            all(abs(r["ops"] - (r["candidate_ops"] + r["probe_checks"])) < 1e-9 for r in sub))

    u = res["summary"]["UNION_BATTERY"]
    o = res["summary"]["OLD"]
    E1 = bool(abs(u["gap"]) <= 0.01)
    E2 = bool(u["true"] >= o["true"] - 0.01)
    E3 = bool(u["mean_ops"] <= 5 * o["mean_ops"])
    chk("E1 replay", E1 == res["flags"]["E1"])
    chk("E2 replay", E2 == res["flags"]["E2"])
    chk("E3 replay", E3 == res["flags"]["E3"])
    exp = ("CALIBRATED_EVAL_SUPPORTED" if (E1 and E2) else "CALIBRATED_EVAL_NOT_SUPPORTED") + " · " + \
          ("COST_OK" if E3 else "COST_HIGH")
    chk("verdict replay", exp == res["verdict"])

    # the repaired arm must not accept anything that fails ground truth
    chk("no false accepts in repaired arm",
        sum(1 for r in rows if r["arm"] == "UNION_BATTERY" and r["accepted"] and not r["true_ok"]) == 0)
    # the old arm must show a positive calibration gap (the finding being repaired)
    chk("old arm shows a gap", res["summary"]["OLD"]["gap"] > 0.01)

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["arm"] == "UNION_BATTERY" and r["seed"] == pre["seeds"][0] and r["k_i"] == 0:
            r["true_ok"] = not r["true_ok"]
    tru2 = st.fmean([1.0 if r["true_ok"] else 0.0 for r in t if r["arm"] == "UNION_BATTERY"])
    chk("tamper detected", abs(tru2 - u["true"]) > 1e-9)

    print()
    for arm in pre["arms"]:
        s = res["summary"][arm]
        print(f"{arm:14s} reported={s['reported']:.4f} true={s['true']:.4f} gap={s['gap']:+.4f} "
              f"fp={s['false_accepts']} ops={s['mean_ops']}")
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
