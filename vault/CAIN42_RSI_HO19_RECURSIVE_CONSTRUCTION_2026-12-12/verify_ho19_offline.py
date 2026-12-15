#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-19 (recursive construction)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO19_RECURSIVE_CONSTRUCTION_2026-12-12"
PRE = P / "RSI_HO19_PREREGISTRATION.json"
RES = P / "RSI_HO19_RESULTS.json"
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
    seeds = res["seeds"]
    rows = res["raw_rows"]
    chk("row count", len(rows) == len(seeds) * len(pre["arms"]) * len(pre["budgets"]))
    chk("catalog sizes match prereg",
        res["catalog_meta"]["sizes"] == pre["catalog"]["sizes"])

    sm = {}
    for arm in pre["arms"]:
        for b in pre["budgets"]:
            sv = [r["held_solve"] for r in rows if r["arm"] == arm and r["budget"] == b]
            sm[f"{arm}@{b}"] = st.fmean(sv)
            chk(f"mean replay {arm}@{b}", abs(st.fmean(sv) - res["summary"][f"{arm}@{b}"]["held_solve"]) < 1e-6)

    g = lambda a, b: sm[f"{a}@{b}"]
    P1 = bool(g("L3_DEEP", 12800) >= 0.50)
    P2 = bool(abs(g("L3_DEEP", 12800) - g("S4_SCRATCH", 12800)) <= 0.10)
    P3 = bool(g("L3_SELF", 12800) <= g("S4_SCRATCH", 12800) - 0.10)
    P4 = bool(g("L3_SELF", 51200) >= g("L3_SELF", 12800) + 0.20)
    chk("P1 replay", P1 == res["P1"])
    chk("P2 replay", P2 == res["P2"])
    chk("P3 replay", P3 == res["P3_order_penalty"])
    chk("P4 replay", P4 == res["P4_budget_compensates"])
    exp = "RECURSIVE_CONSTRUCTION_SUPPORTED" if (P1 and P2) else "RECURSIVE_CONSTRUCTION_NOT_SUPPORTED"
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["arm"] == "L3_DEEP" and r["budget"] == 12800 and r["seed"] == seeds[0]:
            r["held_solve"] = 1.0 - r["held_solve"]
    sv2 = st.fmean([r["held_solve"] for r in t if r["arm"] == "L3_DEEP" and r["budget"] == 12800])
    chk("tamper detected", abs(sv2 - g("L3_DEEP", 12800)) > 1e-9)

    print()
    print("P1", P1, "P2", P2, "P3", P3, "P4", P4)
    print("VERDICT", res["verdict"], "| structural equality (recorded):", res["l3_behavior_set_equals_s4"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
