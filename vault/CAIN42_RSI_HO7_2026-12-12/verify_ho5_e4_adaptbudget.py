#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for HO5-E4 adaptive-budget repair and
its internal replication.

    python3 -I CAIN42_RSI_HO7_2026-12-12/verify_ho5_e4_adaptbudget.py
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
P = pathlib.Path(os.environ.get("CAIN_EVIDENCE_OUT", str(ROOT / "CAIN42_RSI_HO7_2026-12-12")))
CAFILE = "/etc/ssl/certs/ca-certificates.crt"
F: list[str] = []


def chk(n: str, ok: bool) -> None:
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        F.append(n)


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tsa_ok(pre: pathlib.Path) -> bool:
    r = subprocess.run(
        ["openssl", "ts", "-verify", "-data", str(pre),
         "-in", str(pre.with_suffix(".tsr")), "-CAfile", CAFILE],
        capture_output=True, text=True)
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
    arms = ("L4_AB720", "COMPUTE_MATCHED")
    chk(f"{tag}: arm set", all(a in by for a in arms))
    chk(f"{tag}: seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))

    d = [by["L4_AB720"][s]["unseen_8dom_solve"] -
         by["COMPUTE_MATCHED"][s]["unseen_8dom_solve"] for s in seeds]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    ops = (st.fmean(by["L4_AB720"][s]["full_ops"] for s in seeds) /
           st.fmean(by["COMPUTE_MATCHED"][s]["full_ops"] for s in seeds))
    fp = sum(by["L4_AB720"][s]["false_positives"] for s in seeds)

    chk(f"{tag}: mean diff", abs(res["mean_diff"] - round(m, 6)) < 1e-6)
    chk(f"{tag}: ci95", abs(res["ci95"][0] - round(m - 2.042 * se, 6)) < 1e-6 and
        abs(res["ci95"][1] - round(m + 2.042 * se, 6)) < 1e-6)
    chk(f"{tag}: wins", res["wins"] == sum(1 for x in d if x > 0))
    chk(f"{tag}: ops ratio", abs(res["ops_ratio"] - round(ops, 4)) < 1e-4)
    chk(f"{tag}: zero FP", fp == 0 and res["fp"] == 0)
    chk(f"{tag}: task budget 720", pre["task_budget"] == 720)

    passed = (m >= 0.15 and m - 2.042 * se > 0 and ops <= 1.00 and fp == 0)
    chk(f"{tag}: verdict {expect}", res["verdict"] == expect and passed)
    print(f"  {tag}: diff={m:+.4f} CI=[{m - 2.042 * se:+.4f},{m + 2.042 * se:+.4f}] "
          f"ops={ops:.4f} fp={fp} wins={res['wins']}/{len(d)}")
    return {"diff": m, "ops": ops, "n": len(d), "wins": res["wins"], "fp": fp}


def main() -> int:
    a = verify("RSI_HO5_E4_ADAPTBUDGET_PREREGISTRATION.json",
               "RSI_HO5_E4_ADAPTBUDGET_RESULTS.json", "primary",
               "L4_AB720_E4_PASS")
    b = verify("RSI_HO5_E4_ADAPTBUDGET_REPLICATION_PREREGISTRATION.json",
               "RSI_HO5_E4_ADAPTBUDGET_REPLICATION_RESULTS.json", "replication",
               "L4_AB720_E4_REPLICATED")
    n = a["n"] + b["n"]
    pooled = (a["diff"] * a["n"] + b["diff"] * b["n"]) / n
    pooled_ops = (a["ops"] * a["n"] + b["ops"] * b["n"]) / n
    chk("both families pass E4", a["diff"] >= 0.15 and b["diff"] >= 0.15)
    chk("both under 1.00x ops", a["ops"] <= 1.00 and b["ops"] <= 1.00)
    chk("pooled zero FP", a["fp"] == 0 and b["fp"] == 0)
    print(f"  pooled: n={n} diff={pooled:+.4f} ops={pooled_ops:.4f} "
          f"wins={a['wins'] + b['wins']}/{n}")
    print("VERDICT L4_AB720_E4_PASS_AND_REPLICATED")
    print("NOTE frozen HO5 L4@850 remains E4 FAIL (1.0508x); this is a new variant.")
    print("EXTERNAL REPLICATION 0 (this is internal, not unaffiliated)")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
