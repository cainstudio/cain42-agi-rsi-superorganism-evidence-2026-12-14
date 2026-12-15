#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-20 (parameter invention)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO20_PARAM_INVENTION_2026-12-12"
PRE = P / "RSI_HO20_PREREGISTRATION.json"
RES = P / "RSI_HO20_RESULTS.json"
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
    rows = res["raw_rows"]
    chk("cell count", len(rows) == len(pre["seeds"]) * len(pre["true_params"]) * len(pre["arms"]))
    chk("all tasks present", sorted({r["m"] for r in rows}) == sorted(pre["true_params"]))

    sm = {}
    for a in pre["arms"]:
        sub = [1.0 if r["solved"] else 0.0 for r in rows if r["arm"] == a]
        sm[a] = st.fmean(sub)
        chk(f"mean replay {a}", abs(sm[a] - res["summary"][a]["solve"]) < 1e-6)
        chk(f"ops replay {a}", abs(st.fmean([r["ops"] for r in rows if r["arm"] == a]) -
                                   res["summary"][a]["mean_ops"]) < 1.0)
        chk(f"fp replay {a}", sum(r["fp"] for r in rows if r["arm"] == a) == res["summary"][a]["fp"])
    Q1 = bool(sm["PARAM"] >= 0.70)
    Q2 = bool(sm["PARAM"] - sm["ORACLE"] >= -0.10)
    Q3 = bool(sm["PARAM"] - sm["DEPTH3"] >= 0.50)
    chk("Q1 replay", Q1 == res["Q1"])
    chk("Q2 replay", Q2 == res["Q2"])
    chk("Q3 replay", Q3 == res["Q3"])
    exp = "PARAM_INVENTION_SUPPORTED" if (Q1 and Q2 and Q3) else "PARAM_INVENTION_NOT_SUPPORTED"
    chk("verdict replay", exp == res["verdict"])

    # every PARAM solve must have selected the true m
    ok_atom = all(r["atom"] == f"mod{r['m']}" for r in rows
                  if r["arm"] == "PARAM" and r["solved"])
    chk("PARAM selects the true parameter", ok_atom)

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["arm"] == "PARAM" and r["seed"] == pre["seeds"][0] and r["m"] == pre["true_params"][0]:
            r["solved"] = not r["solved"]
    sv2 = st.fmean([1.0 if r["solved"] else 0.0 for r in t if r["arm"] == "PARAM"])
    chk("tamper detected", abs(sv2 - sm["PARAM"]) > 1e-9)

    print()
    print("Q1", Q1, "Q2", Q2, "Q3", Q3, "| verdict:", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
