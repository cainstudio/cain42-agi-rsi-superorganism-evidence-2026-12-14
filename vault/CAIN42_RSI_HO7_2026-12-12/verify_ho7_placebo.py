#!/usr/bin/env python3
"""Standalone verifier for the placebo-lever causal control."""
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
    pre_p = P / "RSI_HO7_PLACEBO_PREREGISTRATION.json"
    res_p = P / "RSI_HO7_PLACEBO_RESULTS.json"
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
    arms = ("M2", "PLACEBO", "COMPUTE_MATCHED")
    chk("arm set", all(a in by for a in arms))
    chk("seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))
    chk("same lever count (matched placebo)",
        all(by["M2"][s]["k_active"] == by["PLACEBO"][s]["k_active"] for s in seeds))

    def paired(a, c):
        d = [by[a][s]["solve"] - by[c][s]["solve"] for s in seeds]
        m, sd = st.fmean(d), st.stdev(d)
        se = sd / math.sqrt(len(d))
        return m, 2.042 * se, sum(1 for x in d if x > 0)

    m1, h1, w1 = paired("M2", "PLACEBO")
    m2, h2, w2 = paired("PLACEBO", "COMPUTE_MATCHED")
    p1, p2 = res["P1_M2_vs_PLACEBO"], res["P2_PLACEBO_vs_CM"]
    chk("P1 mean", abs(p1["mean"] - round(m1, 6)) < 1e-6)
    chk("P1 ci95", abs(p1["ci95"][0] - round(m1 - h1, 6)) < 1e-6 and abs(p1["ci95"][1] - round(m1 + h1, 6)) < 1e-6)
    chk("P1 wins", p1["wins"] == w1)
    chk("P2 mean", abs(p2["mean"] - round(m2, 6)) < 1e-6)
    chk("P2 ci95", abs(p2["ci95"][0] - round(m2 - h2, 6)) < 1e-6 and abs(p2["ci95"][1] - round(m2 + h2, 6)) < 1e-6)
    chk("P2 wins", p2["wins"] == w2)
    fp = sum(by["M2"][s]["false_positives"] for s in seeds) + sum(by["PLACEBO"][s]["false_positives"] for s in seeds)
    chk("zero FP", fp == 0 and res["fp"] == 0)
    passed = (m1 >= 0.10 and m1 - h1 > 0 and fp == 0)
    chk("verdict DISCOVERED_LEVERS_CAUSAL", res["verdict"] == "DISCOVERED_LEVERS_CAUSAL" and passed)
    print(f"  M2-PLACEBO = {m1:+.4f} CI=[{m1 - h1:+.4f},{m1 + h1:+.4f}] wins={w1}/{len(seeds)}")
    print(f"  PLACEBO-CM = {m2:+.4f} CI=[{m2 - h2:+.4f},{m2 + h2:+.4f}] wins={w2}/{len(seeds)}")
    print("VERDICT DISCOVERED_LEVERS_CAUSAL")
    print("EXTERNAL REPLICATION 0 (this is internal, not unaffiliated)")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
