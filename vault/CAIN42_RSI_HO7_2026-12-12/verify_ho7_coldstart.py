#!/usr/bin/env python3
"""Standalone verifier for the HO-7 cold-start selector. Zero CAIN imports."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = REPO / "CAIN42_RSI_HO7_2026-12-12"
PRE = OUT / "RSI_HO7_COLDSTART_PREREGISTRATION.json"
RES = OUT / "RSI_HO7_COLDSTART_RESULTS.json"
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


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    out, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, (len(items) - i) * p)
        out[k] = min(1.0, run)
    return out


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
    chk("24 seeds", len(pre["seeds"]) == 24)
    rows = res["raw_rows"]
    for a in pre["arms"]:
        chk(f"{a} 24 rows", len(vals(rows, a)) == 24)
        chk(f"{a} zero FP", all(r["false_positives"] == 0 for r in rows if r["arm"] == a))
    h1 = paired(vals(rows, "COLDSTART_SELECTED"), vals(rows, "LEVEL3_STATIC_Q1"))
    h2 = paired(vals(rows, "COLDSTART_SELECTED"), vals(rows, "HO6_SELECTED"))
    h3 = paired(vals(rows, "COLDSTART_SELECTED"), vals(rows, "LEVEL2_STATIC_Q0"))
    adj = holm({"H1": h1["p"], "H2": h2["p"], "H3": h3["p"]})
    ops = {a: st.fmean(r["full_ops"] for r in rows if r["arm"] == a)
           for a in ("COLDSTART_SELECTED", "LEVEL3_STATIC_Q1")}
    ratio = ops["COLDSTART_SELECTED"] / ops["LEVEL3_STATIC_Q1"]
    fp = sum(r["false_positives"] for r in rows if r["arm"] == "COLDSTART_SELECTED")
    e1 = h1["mean"] >= 0.03 and adj["H1"] < 0.05 and ratio <= 1.10 and fp == 0
    verdict = "COLDSTART_SELECTOR_SUPPORTED" if e1 else "COLDSTART_SELECTOR_NOT_SUPPORTED"
    chk("verdict recomputes", verdict == res["verdict"])
    payload = {"schema": "cain42.rsi_ho7.coldstart.verification.v1",
               "prereg_sha256": sha(PRE), "hypotheses": {"H1": h1, "H2": h2, "H3": h3},
               "holm": adj, "ops_ratio": round(ratio, 4), "false_positives": fp,
               "primary_passed": e1, "verdict": verdict, "fails": FAILS}
    (OUT / "RSI_HO7_COLDSTART_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("VERDICT", verdict)
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
