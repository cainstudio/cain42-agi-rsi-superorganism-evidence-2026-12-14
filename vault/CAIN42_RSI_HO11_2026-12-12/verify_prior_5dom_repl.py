#!/usr/bin/env python3
"""Standalone verifier for the 5-domain prior replication."""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = REPO / "CAIN42_RSI_HO11_2026-12-12"
PRE = OUT / "PRIOR_5DOM_REPL_PREREGISTRATION.json"
RES = OUT / "PRIOR_5DOM_REPL_RESULTS.json"
FAILS = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(t, c):
    d = [a - b for a, b in zip(t, c)]
    n = len(d)
    m = st.fmean(d)
    sd = st.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    q = 2.069 if n == 24 else 1.96
    p = 0.5 * math.erfc(m / se / math.sqrt(2)) if se else (0.0 if m > 0 else 0.5)
    return {"n": n, "mean": round(m, 6), "ci95": [round(m - q * se, 6), round(m + q * se, 6)], "p": p}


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
    chk("24 seeds", len(rows) == 24)
    full = [r["prior_full"]["solve"] for r in rows]
    nos = [r["prior_no_schema"]["solve"] for r in rows]
    cmv = [r["cm"]["solve"] for r in rows]
    h1 = paired(full, cmv)
    h2 = paired(full, nos)
    full_ops = st.fmean(r["prior_full"]["ops"] for r in rows)
    cm_ops = st.fmean(r["cm"]["ops"] for r in rows)
    ratio = full_ops / cm_ops
    fp = sum(r["prior_full"]["fp"] for r in rows)
    domains = {d: st.fmean(r["prior_full"]["per_domain"].get(d, 0.0) for r in rows)
               for d in ("sequential", "graph", "dynamic", "automata", "constraint")}
    passed = (h1["mean"] >= 0.03 and h1["ci95"][0] > 0 and ratio <= 1.10
              and fp == 0 and all(v > 0 for v in domains.values()))
    verdict = "PRIOR_5DOM_REPL_SUPPORTED" if passed else "PRIOR_5DOM_REPL_NOT_SUPPORTED"
    chk("H1 capability", h1["mean"] >= 0.03 and h1["ci95"][0] > 0)
    chk("compute gate", ratio <= 1.10)
    chk("zero FP", fp == 0)
    chk("all five domains non-zero", all(v > 0 for v in domains.values()))
    chk("verdict recomputes", verdict == res["verdict"])
    payload = {"schema": "cain42.rsi_ho11.prior_5dom_repl.verification.v1",
               "prereg_sha256": sha(PRE), "h1_full_vs_cm": h1, "h2_full_vs_no_schema": h2,
               "ops_ratio": round(ratio, 4), "false_positives": fp,
               "domains": {d: round(x, 4) for d, x in domains.items()},
               "verdict": verdict, "fails": FAILS}
    (OUT / "PRIOR_5DOM_REPL_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("VERDICT", verdict)
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
