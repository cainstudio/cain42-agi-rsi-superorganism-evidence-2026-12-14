#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for the L5_AB720 vs L4_AB720 test."""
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


def main() -> int:
    pre_p = P / "RSI_HO5_L5_ADAPTBUDGET_PREREGISTRATION.json"
    res_p = P / "RSI_HO5_L5_ADAPTBUDGET_RESULTS.json"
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
    arms = ("L5_AB720", "L4_AB720")
    chk("arm set", all(a in by for a in arms))
    chk("seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))

    d = [by["L5_AB720"][s]["unseen_8dom_solve"] - by["L4_AB720"][s]["unseen_8dom_solve"] for s in seeds]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    ops = (st.fmean(by["L5_AB720"][s]["full_ops"] for s in seeds) /
           st.fmean(by["L4_AB720"][s]["full_ops"] for s in seeds))
    fp = sum(by["L5_AB720"][s]["false_positives"] for s in seeds)
    chk("mean diff", abs(res["mean_diff"] - round(m, 6)) < 1e-6)
    chk("ci95", abs(res["ci95"][0] - round(m - 2.042 * se, 6)) < 1e-6 and
        abs(res["ci95"][1] - round(m + 2.042 * se, 6)) < 1e-6)
    chk("wins", res["wins"] == sum(1 for x in d if x > 0))
    chk("ops ratio", abs(res["ops_ratio"] - round(ops, 4)) < 1e-4)
    chk("zero FP", fp == 0 and res["fp"] == 0)
    passed = (m >= 0.02 and m - 2.042 * se > 0 and ops <= 1.05 and fp == 0)
    exp = "L5_AB720_BEATS_L4" if passed else "L5_AB720_PLATEAUS_OR_BELOW"
    chk("verdict " + exp, res["verdict"] == exp)
    print(f"  L5-L4 diff={m:+.6f} CI=[{m - 2.042 * se:+.6f},{m + 2.042 * se:+.6f}] "
          f"ops={ops:.4f} fp={fp} wins={res['wins']}/{len(d)}")
    print("VERDICT", res["verdict"])
    print("NOTE frozen HO5 L5-L4=0.0000 at task_budget 850 is preserved.")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
