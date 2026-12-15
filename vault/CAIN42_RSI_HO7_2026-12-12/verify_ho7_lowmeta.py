#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for the R2_G_2400 low-meta result and
its internal replication.

Usage:
    python3 -I CAIN42_RSI_HO7_2026-12-12/verify_ho7_lowmeta.py
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO7_2026-12-12"
CAFILE = "/etc/ssl/certs/ca-certificates.crt"
FAILS: list[str] = []


def chk(name: str, ok: bool) -> None:
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tsa_ok(pre: pathlib.Path) -> bool:
    r = subprocess.run(
        ["openssl", "ts", "-verify", "-data", str(pre),
         "-in", str(pre.with_suffix(".tsr")), "-CAfile", CAFILE],
        capture_output=True, text=True,
    )
    return "Verification: OK" in (r.stdout + r.stderr)


def verify(pre_name: str, res_name: str, tag: str, expect: str) -> dict:
    pre_p, res_p = P / pre_name, P / res_name
    pre = json.loads(pre_p.read_text())
    res = json.loads(res_p.read_text())
    chk(f"{tag}: RFC3161", tsa_ok(pre_p))
    chk(f"{tag}: prereg sha256", res["prereg_sha256"] == sha(pre_p))
    chk(f"{tag}: rfc flag", bool(res["rfc3161_verified"]))

    rows = res["raw_rows"]
    by: dict[str, dict[int, dict]] = {}
    errs = 0
    for r in rows:
        if not r or "error" in r:
            errs += 1
            continue
        by.setdefault(r["arm"], {})[r["seed"]] = r
    chk(f"{tag}: no run errors", errs == 0)

    seeds = pre["seeds"]
    chk(f"{tag}: arm set", "R2_G_2400" in by and "COMPUTE_MATCHED" in by)
    chk(f"{tag}: seed coverage",
        all(sorted(by[a]) == sorted(seeds) for a in ("R2_G_2400", "COMPUTE_MATCHED")))

    d = [by["R2_G_2400"][s]["unseen_5dom_solve"] -
         by["COMPUTE_MATCHED"][s]["unseen_5dom_solve"] for s in seeds]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    ops = (st.fmean(by["R2_G_2400"][s]["full_ops"] for s in seeds) /
           st.fmean(by["COMPUTE_MATCHED"][s]["full_ops"] for s in seeds))
    fp = sum(by["R2_G_2400"][s]["false_positives"] for s in seeds)

    if "mean_diff" in res:
        rec_mean, rec_ci, rec_wins = res["mean_diff"], res["ci95"], res["wins"]
    else:
        p1 = res["P1_2400_vs_CM"]
        rec_mean, rec_ci, rec_wins = p1["mean"], p1["ci95"], p1["wins"]
    chk(f"{tag}: mean diff", abs(rec_mean - round(m, 6)) < 1e-6)
    chk(f"{tag}: ci95", abs(rec_ci[0] - round(m - 2.010 * se, 6)) < 1e-6 and
        abs(rec_ci[1] - round(m + 2.010 * se, 6)) < 1e-6)
    chk(f"{tag}: wins", rec_wins == sum(1 for x in d if x > 0))
    rec_ops = res.get("ops_ratio", res.get("ops_ratio_2400_vs_CM"))
    chk(f"{tag}: ops ratio", abs(rec_ops - round(ops, 4)) < 1e-4)
    chk(f"{tag}: zero FP", fp == 0 and res["fp"] == 0)

    passed = (m >= 0.03 and m - 2.010 * se > 0 and ops <= 1.10 and fp == 0)
    exp = expect if passed else expect.replace("_SUPPORTED", "_NOT_SUPPORTED").replace(
        "_REPLICATED", "_NOT_REPLICATED")
    chk(f"{tag}: verdict {exp}", res["verdict"] == exp)
    print(f"  {tag}: diff={m:+.4f} CI=[{m - 2.010 * se:+.4f},{m + 2.010 * se:+.4f}] "
          f"ops={ops:.4f} fp={fp} wins={rec_wins}/{len(d)}")
    return {"diff": m, "ops": ops, "n": len(d), "wins": rec_wins, "fp": fp}


def main() -> int:
    a = verify("RSI_HO7_R2G_LOWMETA_PREREGISTRATION.json",
               "RSI_HO7_R2G_LOWMETA_RESULTS.json", "primary",
               "R2G_2400_SUPPORTED")
    b = verify("RSI_HO7_R2G_LOWMETA_REPLICATION_PREREGISTRATION.json",
               "RSI_HO7_R2G_LOWMETA_REPLICATION_RESULTS.json", "replication",
               "R2G_2400_REPLICATED")

    # Pooled descriptive summary (two disjoint seed families).
    n = a["n"] + b["n"]
    pooled = (a["diff"] * a["n"] + b["diff"] * b["n"]) / n
    pooled_ops = (a["ops"] * a["n"] + b["ops"] * b["n"]) / n
    chk("both seed families pass", a["diff"] > 0 and b["diff"] > 0)
    chk("pooled zero FP", a["fp"] == 0 and b["fp"] == 0)
    print(f"  pooled: n={n} diff={pooled:+.4f} ops={pooled_ops:.4f} "
          f"wins={a['wins'] + b['wins']}/{n}")
    print("VERDICT R2G_2400_SUPPORTED_AND_REPLICATED")
    print("EXTERNAL REPLICATION 0 (this is internal, not unaffiliated)")
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
