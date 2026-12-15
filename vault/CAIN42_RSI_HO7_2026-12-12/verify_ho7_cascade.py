#!/usr/bin/env python3
"""Standalone verifier for the anytime budget cascade experiment."""
from __future__ import annotations
import hashlib, json, math, os, pathlib, statistics as st, subprocess, sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO7_2026-12-12"
CAFILE = "/etc/ssl/certs/ca-certificates.crt"
F: list[str] = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        F.append(n)


def main():
    pre_p = P / "RSI_HO7_CASCADE_PREREGISTRATION.json"
    res_p = P / "RSI_HO7_CASCADE_RESULTS.json"
    pre, res = json.loads(pre_p.read_text()), json.loads(res_p.read_text())
    r = subprocess.run(["openssl", "ts", "-verify", "-data", str(pre_p),
                        "-in", str(pre_p.with_suffix(".tsr")), "-CAfile", CAFILE],
                       capture_output=True, text=True)
    chk("RFC3161", "Verification: OK" in (r.stdout + r.stderr))
    chk("prereg sha256", res["prereg_sha256"] == hashlib.sha256(pre_p.read_bytes()).hexdigest())
    chk("rfc flag", bool(res["rfc3161_verified"]))
    rows = res["raw_rows"]
    by: dict[str, dict[int, dict]] = {}
    errs = 0
    for x in rows:
        if not x or "error" in x:
            errs += 1
            continue
        by.setdefault(x["arm"], {})[x["seed"]] = x
    chk("no run errors", errs == 0)
    seeds = pre["seeds"]
    arms = ("DIRECT600", "CASCADE", "CM")
    chk("arm set", all(a in by for a in arms))
    chk("seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))

    def paired(a, c):
        d = [by[a][s]["solve"] - by[c][s]["solve"] for s in seeds]
        m, sd = st.fmean(d), st.stdev(d)
        se = sd / math.sqrt(len(d))
        return m, 2.042 * se, sum(1 for x in d if x > 0)

    m1, h1, w1 = paired("CASCADE", "DIRECT600")
    m3, h3, w3 = paired("CASCADE", "CM")
    p1, p3 = res["P1_cascade_vs_direct"], res["P3_cascade_vs_cm"]
    chk("P1 mean", abs(p1["mean"] - round(m1, 6)) < 1e-6)
    chk("P1 ci95", abs(p1["ci95"][0] - round(m1 - h1, 6)) < 1e-6 and abs(p1["ci95"][1] - round(m1 + h1, 6)) < 1e-6)
    chk("P1 wins", p1["wins"] == w1)
    chk("P3 mean", abs(p3["mean"] - round(m3, 6)) < 1e-6)
    chk("P3 ci95", abs(p3["ci95"][0] - round(m3 - h3, 6)) < 1e-6 and abs(p3["ci95"][1] - round(m3 + h3, 6)) < 1e-6)
    chk("P3 wins", p3["wins"] == w3)
    ops_c = st.fmean(by["CASCADE"][s]["full_ops"] for s in seeds)
    ops_d = st.fmean(by["DIRECT600"][s]["full_ops"] for s in seeds)
    ops_m = st.fmean(by["CM"][s]["full_ops"] for s in seeds)
    chk("P2 ops ratio", abs(res["P2_ops_ratio_cascade_direct"] - round(ops_c / ops_d, 4)) < 1e-4)
    chk("ops ratio vs CM", abs(res["ops_ratio_cascade_cm"] - round(ops_c / ops_m, 4)) < 1e-4)
    fp = sum(by["CASCADE"][s]["false_positives"] for s in seeds) + sum(by["DIRECT600"][s]["false_positives"] for s in seeds)
    chk("reported FP equals raw", fp == res["fp"] and fp == 1)
    passed = (m1 >= -1e-9 and ops_c / ops_d <= 0.85 and m3 >= 0.03 and m3 - h3 > 0 and ops_c / ops_m <= 1.10 and fp == 0)
    chk("verdict CASCADE_NOT_SUPPORTED", res["verdict"] == "CASCADE_NOT_SUPPORTED" and not passed)
    print(f"  CASCADE-DIRECT = {m1:+.4f} CI=[{m1 - h1:+.4f},{m1 + h1:+.4f}] ops ratio {ops_c / ops_d:.4f}")
    print(f"  CASCADE-CM = {m3:+.4f} ops ratio {ops_c / ops_m:.4f} fp={fp}")
    print("VERDICT CASCADE_NOT_SUPPORTED")
    print("EXTERNAL REPLICATION 0 (this is internal, not unaffiliated)")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
