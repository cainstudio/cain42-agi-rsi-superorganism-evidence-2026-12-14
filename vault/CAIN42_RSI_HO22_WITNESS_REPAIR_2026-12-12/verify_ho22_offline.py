#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-22 (witness repair)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO22_WITNESS_REPAIR_2026-12-12"
PRE = P / "RSI_HO22_PREREGISTRATION.json"
RES = P / "RSI_HO22_RESULTS.json"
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
    chk("task count", len({(r["seed"], r["k_i"]) for r in res["raw_rows"]}) == pre["tasks"])

    for key, stv in res["summary"].items():
        strat, k = key.split("@")
        sub = [r for r in res["raw_rows"] if r["strategy"] == strat and r["k"] == int(k)]
        chk(f"rows {key}", len(sub) == stv["n"])
        chk(f"over replay {key}", abs(st.fmean([r["over"] for r in sub]) - stv["over"]) < 1e-6)
        chk(f"alive replay {key}", abs(st.fmean([r["alive"] for r in sub]) - stv["alive"]) < 0.051)
        chk(f"ops replay {key}", abs(st.fmean([r["ops"] for r in sub]) - stv["ops"]) < 1.0)
    w8 = res["summary"]["WITNESS@8"]["over"]
    r8 = res["summary"]["RANDOM@8"]["over"]
    D1 = bool(w8 <= 0.02)
    D2 = bool(w8 <= r8 - 0.05)
    D3 = bool(res["summary"]["WITNESS@8"]["ops"] <= 2 * max(1.0, res["summary"]["RANDOM@8"]["ops"]))
    chk("D1 replay", D1 == res["flags"]["D1"])
    chk("D2 replay", D2 == res["flags"]["D2"])
    chk("D3 replay", D3 == res["flags"]["D3"])
    exp = ("ADE_SUPPORTED" if (D1 and D2) else "ADE_NOT_SUPPORTED") + " · " + \
          ("COST_OK" if D3 else "COST_HIGH")
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(res["raw_rows"]))
    for r in t:
        if r["strategy"] == "WITNESS" and r["k"] == 8 and r["seed"] == pre["seeds"][0] and r["k_i"] == 0:
            r["over"] = min(1.0, r["over"] + 0.5)
    s = st.fmean([r["over"] for r in t if r["strategy"] == "WITNESS" and r["k"] == 8])
    chk("tamper detected", abs(s - w8) > 1e-9)

    print()
    print("INIT over", res["summary"]["INIT@0"]["over"], "| RANDOM@8", r8, "| WITNESS@8", w8)
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
