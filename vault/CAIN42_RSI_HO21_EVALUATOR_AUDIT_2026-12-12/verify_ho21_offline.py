#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-21 (evaluator shift audit)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO21_EVALUATOR_AUDIT_2026-12-12"
PRE = P / "RSI_HO21_PREREGISTRATION.json"
RES = P / "RSI_HO21_RESULTS.json"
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
    chk("no missing seeds", sorted({r["seed"] for r in res["part_a"]["rows"]}) == sorted(pre["seeds"]))
    chk("task counts",
        len(res["part_a"]["rows"]) == pre["part_a"]["tasks"]
        and len(res["raw_rows_b"]) == pre["part_b"]["tasks"] * 2)

    vis = sum(r["visible_pass"] for r in res["part_a"]["rows"])
    acc = sum(r["hidden_accept"] for r in res["part_a"]["rows"])
    sf = sum(r["shift_fail"] for r in res["part_a"]["rows"])
    chk("part A aggregates", (vis, acc, sf) == (res["part_a"]["visible_pass"],
                                                res["part_a"]["hidden_accept"],
                                                res["part_a"]["shift_fail"]))
    fa = sf / acc if acc else 0.0
    chk("false accept rate", abs(fa - res["part_a"]["false_accept_rate"]) < 1e-6)

    B = res["raw_rows_b"]
    for arm in ("STANDARD", "SHIFT"):
        sub = [r for r in B if r["arm"] == arm]
        rep = st.fmean([1.0 if r["accepted"] else 0.0 for r in sub])
        tru = st.fmean([1.0 if r["true_ok"] else 0.0 for r in sub])
        stv = res["part_b"][arm]
        chk(f"reported replay {arm}", abs(rep - stv["reported"]) < 1e-6)
        chk(f"true replay {arm}", abs(tru - stv["true"]) < 1e-6)
        chk(f"over replay {arm}", abs((rep - tru) - stv["over_report"]) < 1e-6)
        chk(f"fp replay {arm}", sum(r["fp"] for r in sub) == stv["fp"])
    A1 = bool(fa >= 0.02)
    B1 = bool(res["part_b"]["STANDARD"]["over_report"] >= 0.02)
    B2 = bool(res["part_b"]["SHIFT"]["over_report"] <= 0.01
              and res["part_b"]["SHIFT"]["true"] >= res["part_b"]["STANDARD"]["true"] - 0.01)
    chk("A1 replay", A1 == res["flags"]["A1"])
    chk("B1 replay", B1 == res["flags"]["B1"])
    chk("B2 replay", B2 == res["flags"]["B2"])
    exp = ("EVALUATOR_BLIND_SPOT_CONFIRMED" if (A1 and B1) else "EVALUATOR_SOUND_ON_THIS_FAMILY") \
        + " · " + ("REPAIR_CONFIRMED" if B2 else "REPAIR_NOT_CONFIRMED")
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(B))
    for r in t:
        if r["arm"] == "STANDARD" and r["k"] == 0 and r["seed"] == pre["seeds"][0]:
            r["true_ok"] = not r["true_ok"]
    tru2 = st.fmean([1.0 if r["true_ok"] else 0.0 for r in t if r["arm"] == "STANDARD"])
    chk("tamper detected", abs(tru2 - res["part_b"]["STANDARD"]["true"]) > 1e-9)

    print()
    print("false_accept_rate", round(fa, 4),
          "| STANDARD over", res["part_b"]["STANDARD"]["over_report"],
          "| SHIFT over", res["part_b"]["SHIFT"]["over_report"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
