#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for RSI-HO-7 selector confirm."""
from __future__ import annotations
import hashlib, json, math, os, pathlib, statistics as st, subprocess, sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
PKG = ROOT / "CAIN42_RSI_HO7_2026-12-12"
PRE = PKG / "RSI_HO7_SELECTOR_PREREGISTRATION.json"
RES = PKG / "RSI_HO7_SELECTOR_RESULTS.json"
FAILS = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        FAILS.append(n)


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    q = 2.010
    t = m / se if se else float("inf")
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else (0.0 if m > 0 else 1.0)
    return {"n": len(d), "mean": m, "sd": sd, "ci95": [m - q * se, m + q * se], "p": p}


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC 3161 timestamp", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha256 bound", res["prereg_sha256"] == sha(PRE))
    rows = res["raw_rows"]
    by = {}
    for r in rows:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    seeds = pre["seeds"]
    chk("all arms x 48 seeds once", set(by) == set(pre["arms"]) and
        all(sorted(by[a]) == sorted(seeds) for a in by))
    chk("zero execution errors", all("error" not in r for r in rows))
    vv = lambda a: [by[a][s]["unseen_5dom_solve"] for s in seeds]
    p1 = paired(vv("COMPLEXITY_SELECTED"), vv("HO6_SELECTED"))
    ops = (st.fmean(by["COMPLEXITY_SELECTED"][s]["full_ops"] for s in seeds) /
           st.fmean(by["HO6_SELECTED"][s]["full_ops"] for s in seeds))
    fp = sum(by["COMPLEXITY_SELECTED"][s]["false_positives"] for s in seeds)
    chk("P1 mean recomputed", abs(res["hypotheses"]["P1_COMPLEXITY_vs_HO6"]["mean"] - round(p1["mean"], 6)) < 1e-6)
    chk("ops ratio recomputed", abs(res["ops_ratio"] - round(ops, 4)) < 1e-4)
    chk("zero treatment FP", fp == 0)
    # The preregistered gate deliberately fails on compute: verify the honest verdict.
    expected = ("HO7_COMPLEXITY_SELECTOR_SUPPORTED"
                if p1["mean"] >= 0.03 and p1["ci95"][0] > 0 and ops <= 1.10 and fp == 0
                else "HO7_COMPLEXITY_SELECTOR_NOT_SUPPORTED")
    chk("verdict matches exact rule", res["verdict"] == expected)
    print(f"  P1 mean={p1['mean']:+.4f} CI={[round(x,4) for x in p1['ci95']]} ops={ops:.3f}x fp={fp}")
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
