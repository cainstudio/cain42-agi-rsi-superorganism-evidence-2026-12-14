#!/usr/bin/env python3
"""Standalone verifier for the fine-oracle cycle. Zero CAIN imports."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = REPO / "CAIN42_RSI_HO9_2026-12-12"
PRE = OUT / "RSI_HO9_PREREGISTRATION.json"
RES = OUT / "RSI_HO9_RESULTS.json"
FAILS = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(t, c):
    ks = sorted(t)
    d = [t[k] - c[k] for k in ks]
    n = len(d)
    m = st.fmean(d)
    sd = st.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    q = 2.069 if n == 24 else 1.96
    p = 0.5 * math.erfc(m / se / math.sqrt(2)) if se else (0.0 if m > 0 else 0.5)
    return {"n": n, "mean": round(m, 6), "ci95": [round(m - q * se, 6), round(m + q * se, 6)], "p": p}


def vals(rows, arm):
    return {r["seed"]: r["unseen_5dom_solve"] for r in rows if r["arm"] == arm and "error" not in r}


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("timestamp verifies", "Verification: OK" in v.stdout + v.stderr)
    for f, h in pre["code_hashes"].items():
        chk(f"frozen hash {f}", sha(REPO / f) == h)
    chk("prereg sha matches", res["prereg_sha256"] == sha(PRE))
    rows = res["raw_rows"]
    chk("24 seeds per arm", len(vals(rows, "FINE_SELECTED_2GEN")) == 24
        and len(vals(rows, "COMPUTE_MATCHED_UNIVERSAL_NONREC")) == 24)
    h1 = paired(vals(rows, "FINE_SELECTED_2GEN"), vals(rows, "COMPUTE_MATCHED_UNIVERSAL_NONREC"))
    ops = {a: st.fmean(r["full_ops"] for r in rows if r["arm"] == a)
           for a in ("FINE_SELECTED_2GEN", "COMPUTE_MATCHED_UNIVERSAL_NONREC")}
    ratio = ops["FINE_SELECTED_2GEN"] / ops["COMPUTE_MATCHED_UNIVERSAL_NONREC"]
    fp = sum(r["false_positives"] for r in rows if r["arm"] == "FINE_SELECTED_2GEN")
    confirm = h1["mean"] >= 0.03 and h1["ci95"][0] > 0 and ratio <= 1.10 and fp == 0
    exact = res["proxy_top1"] == res["oracle_top1"]
    fine = res["tier_size"] <= 3
    identified = exact or res["spearman"] >= 0.7
    verdict = "FINE_ORACLE_SELECTOR_VALIDATED" if (fine and identified and confirm) else "FINE_ORACLE_SELECTOR_NOT_SUPPORTED"
    chk("tier size recomputes", res["tier_size"] == len(res["oracle_max_tier"]))
    chk("confirm gate", confirm == res["confirm_pass"])
    chk("verdict recomputes", verdict == res["verdict"])
    payload = {"schema": "cain42.rsi_ho9.fine.verification.v1",
               "prereg_sha256": sha(PRE), "h1": h1, "ops_ratio": round(ratio, 4),
               "false_positives": fp, "tier_size": res["tier_size"],
               "exact_top1": exact, "spearman": res["spearman"],
               "confirm_pass": confirm, "verdict": verdict, "fails": FAILS}
    (OUT / "RSI_HO9_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("VERDICT", verdict)
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
