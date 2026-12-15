#!/usr/bin/env python3
"""Standalone verifier for HO-19 (static all-lever transfer, t4 and e8)."""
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
    chk(f"{tag}: arm set", all(a in by for a in ("ALL", "CM")))
    chk(f"{tag}: seed coverage", all(sorted(by[a]) == sorted(seeds) for a in ("ALL", "CM")))
    d = [by["ALL"][s]["solve"] - by["CM"][s]["solve"] for s in seeds]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    ops = st.fmean(by["ALL"][s]["ops"] for s in seeds) / st.fmean(by["CM"][s]["ops"] for s in seeds)
    fp = sum(by["ALL"][s]["fp"] for s in seeds)
    chk(f"{tag}: mean diff", abs(res["mean_diff"] - round(m, 6)) < 1e-6)
    chk(f"{tag}: ci95", abs(res["ci95"][0] - round(m - 2.069 * se, 6)) < 1e-6 and abs(res["ci95"][1] - round(m + 2.069 * se, 6)) < 1e-6)
    chk(f"{tag}: wins", res["wins"] == sum(1 for x in d if x > 0))
    chk(f"{tag}: ops ratio", abs(res["ops_ratio"] - round(ops, 4)) < 1e-4)
    chk(f"{tag}: zero FP", fp == 0 and res["fp"] == 0)
    passed = (m >= 0.15 and m - 2.069 * se > 0 and ops <= 1.10 and fp == 0)
    chk(f"{tag}: verdict {res['verdict']}", passed and res["verdict"].endswith("_PASS"))
    print(f"  {tag}: diff={m:+.4f} CI=[{m - 2.069 * se:+.4f},{m + 2.069 * se:+.4f}] "
          f"ops={ops:.4f} wins={res['wins']}/{len(seeds)} fp={fp}")
    return m, ops


def main():
    a = verify("RSI_HO19_ALL_T4_PREREGISTRATION.json", "RSI_HO19_ALL_T4_RESULTS.json", "transfer4")
    b = verify("RSI_HO19_ALL_E8_PREREGISTRATION.json", "RSI_HO19_ALL_E8_RESULTS.json", "eight")
    chk("both transfer tests pass", a[0] >= 0.15 and b[0] >= 0.15)
    chk("both under 1.10x", a[1] <= 1.10 and b[1] <= 1.10)
    print("VERDICT STATIC_ALL_LEVERS_TRANSFERS")
    print("NOTE hand-specified configuration; first-order capability, not RSI.")
    print("EXTERNAL REPLICATION 0")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
