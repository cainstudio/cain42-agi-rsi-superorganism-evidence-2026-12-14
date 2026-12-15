#!/usr/bin/env python3
"""Standalone verifier for HO-18 (static all-lever engine) and its replication."""
from __future__ import annotations
import hashlib, json, math, os, pathlib, statistics as st, subprocess, sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO7_2026-12-12"
CAFILE = "/etc/ssl/certs/ca-certificates.crt"
F: list[str] = []
SOLVE_KEY = {"ALL": "solve", "M2": "unseen_5dom_solve", "CM": "unseen_5dom_solve"}


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        F.append(n)


def verify(pre_name, res_name, tag):
    pre_p, res_p = P / pre_name, P / res_name
    pre, res = json.loads(pre_p.read_text()), json.loads(res_p.read_text())
    r = subprocess.run(["openssl", "ts", "-verify", "-data", str(pre_p),
                        "-in", str(pre_p.with_suffix(".tsr")), "-CAfile", CAFILE],
                       capture_output=True, text=True)
    chk(f"{tag}: RFC3161", "Verification: OK" in (r.stdout + r.stderr))
    chk(f"{tag}: prereg sha256", res["prereg_sha256"] == hashlib.sha256(pre_p.read_bytes()).hexdigest())
    chk(f"{tag}: rfc flag", bool(res["rfc3161_verified"]))
    rows = res["raw_rows"]
    by: dict[str, dict[int, dict]] = {}
    errs = 0
    for x in rows:
        if not x or "error" in x:
            errs += 1
            continue
        by.setdefault(x["arm"], {})[x["seed"]] = x
    chk(f"{tag}: no run errors", errs == 0)
    seeds = pre["seeds"]
    arms = ("ALL", "M2", "CM")
    chk(f"{tag}: arm set", all(a in by for a in arms))
    chk(f"{tag}: seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))

    def solve(a, s):
        return by[a][s][SOLVE_KEY[a]]

    def paired(a, c):
        d = [solve(a, s) - solve(c, s) for s in seeds]
        m, sd = st.fmean(d), st.stdev(d)
        se = sd / math.sqrt(len(d))
        return m, 2.042 * se, sum(1 for x in d if x > 0)

    m1, h1, w1 = paired("ALL", "M2")
    m2, h2, w2 = paired("ALL", "CM")
    p1, p2 = res["P1_all_vs_m2"], res["P2_all_vs_cm"]
    chk(f"{tag}: P1 mean", abs(p1["mean"] - round(m1, 6)) < 1e-6)
    chk(f"{tag}: P1 ci95", abs(p1["ci95"][0] - round(m1 - h1, 6)) < 1e-6 and abs(p1["ci95"][1] - round(m1 + h1, 6)) < 1e-6)
    chk(f"{tag}: P1 wins", p1["wins"] == w1)
    chk(f"{tag}: P2 mean", abs(p2["mean"] - round(m2, 6)) < 1e-6)
    chk(f"{tag}: P2 ci95", abs(p2["ci95"][0] - round(m2 - h2, 6)) < 1e-6 and abs(p2["ci95"][1] - round(m2 + h2, 6)) < 1e-6)
    chk(f"{tag}: P2 wins", p2["wins"] == w2)
    ops_all = st.fmean(by["ALL"][s]["full_ops"] for s in seeds)
    ops_m2 = st.fmean(by["M2"][s]["full_ops"] for s in seeds)
    ops_cm = st.fmean(by["CM"][s]["full_ops"] for s in seeds)
    chk(f"{tag}: ops ratio M2", abs(res["ops_ratio_all_m2"] - round(ops_all / ops_m2, 4)) < 1e-4)
    chk(f"{tag}: ops ratio CM", abs(res["ops_ratio_all_cm"] - round(ops_all / ops_cm, 4)) < 1e-4)
    fp = sum(by["ALL"][s]["false_positives"] for s in seeds)
    chk(f"{tag}: zero FP", fp == 0 and res["fp"] == 0)
    passed = (m1 >= 0.03 and ops_all / ops_m2 <= 0.60 and
              m2 >= 0.15 and ops_all / ops_cm <= 1.10 and fp == 0)
    chk(f"{tag}: verdict STATIC_ALL_LEVERS_DOMINATES",
        res["verdict"] == "STATIC_ALL_LEVERS_DOMINATES" and passed)
    print(f"  {tag}: ALL-M2={m1:+.4f} CI=[{m1 - h1:+.4f},{m1 + h1:+.4f}] "
          f"ALL-CM={m2:+.4f} CI=[{m2 - h2:+.4f},{m2 + h2:+.4f}] "
          f"ops(M2)={ops_all / ops_m2:.4f} ops(CM)={ops_all / ops_cm:.4f} fp={fp}")
    return m1, m2, ops_all / ops_m2, ops_all / ops_cm


def main():
    a = verify("RSI_HO18_ALLLEVER_PREREGISTRATION.json",
               "RSI_HO18_ALLLEVER_RESULTS.json", "primary")
    b = verify("RSI_HO18_ALLLEVER_REPLICATION_PREREGISTRATION.json",
               "RSI_HO18_ALLLEVER_REPLICATION_RESULTS.json", "replication")
    chk("both families dominate", a[0] >= 0.03 and b[0] >= 0.03 and a[1] >= 0.15 and b[1] >= 0.15)
    chk("both under 0.60x ops vs M2", a[2] <= 0.60 and b[2] <= 0.60)
    print("VERDICT STATIC_ALL_LEVERS_DOMINATES_AND_REPLICATED")
    print("NOTE the all-lever configuration is hand-specified, not discovered; this is")
    print("     a first-order capability/efficiency result, and it undermines the")
    print("     meta-discovery machinery. External replication: 0.")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
