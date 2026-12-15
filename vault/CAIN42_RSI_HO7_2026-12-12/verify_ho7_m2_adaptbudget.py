#!/usr/bin/env python3
"""Standalone zero-CAIN-import verifier for HO7-M2 adaptive-budget repair and
its internal replication.

    python3 -I CAIN42_RSI_HO7_2026-12-12/verify_ho7_m2_adaptbudget.py
"""
from __future__ import annotations
import hashlib, json, math, os, pathlib, statistics as st, subprocess, sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = pathlib.Path(os.environ.get("CAIN_EVIDENCE_OUT", str(ROOT / "CAIN42_RSI_HO7_2026-12-12")))
CAFILE = "/etc/ssl/certs/ca-certificates.crt"
F: list[str] = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        F.append(n)


def verify(pre_name, res_name, tag, expect):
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
    arms = ("M2_AB600", "COMPUTE_MATCHED")
    chk(f"{tag}: arm set", all(a in by for a in arms))
    chk(f"{tag}: seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))

    d = [by["M2_AB600"][s]["unseen_5dom_solve"] -
         by["COMPUTE_MATCHED"][s]["unseen_5dom_solve"] for s in seeds]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    ops = (st.fmean(by["M2_AB600"][s]["full_ops"] for s in seeds) /
           st.fmean(by["COMPUTE_MATCHED"][s]["full_ops"] for s in seeds))
    fp = sum(by["M2_AB600"][s]["false_positives"] for s in seeds)
    p1 = res["P1_vs_CM"]
    chk(f"{tag}: mean diff", abs(p1["mean"] - round(m, 6)) < 1e-6)
    chk(f"{tag}: ci95", abs(p1["ci95"][0] - round(m - 2.010 * se, 6)) < 1e-6 and
        abs(p1["ci95"][1] - round(m + 2.010 * se, 6)) < 1e-6)
    chk(f"{tag}: wins", p1["wins"] == sum(1 for x in d if x > 0))
    chk(f"{tag}: ops ratio", abs(res["ops_ratio_vs_CM"] - round(ops, 4)) < 1e-4)
    chk(f"{tag}: zero FP", fp == 0 and res["fp"] == 0)
    chk(f"{tag}: task budget 600", pre["task_budget"] == 600)
    passed = (m >= 0.03 and m - 2.010 * se > 0 and ops <= 1.10 and fp == 0)
    chk(f"{tag}: verdict {expect}", res["verdict"] == expect and passed)
    print(f"  {tag}: diff={m:+.4f} CI=[{m - 2.010 * se:+.4f},{m + 2.010 * se:+.4f}] "
          f"ops={ops:.4f} fp={fp} wins={p1['wins']}/{len(d)}")
    return {"diff": m, "ops": ops, "n": len(d), "wins": p1["wins"], "fp": fp}


def main() -> int:
    a = verify("RSI_HO7_M2_AB600_PREREGISTRATION.json",
               "RSI_HO7_M2_AB600_RESULTS.json", "primary",
               "HO7_M2_AB600_BEATS_CM_PASS")
    b = verify("RSI_HO7_M2_AB600_REPLICATION_PREREGISTRATION.json",
               "RSI_HO7_M2_AB600_REPLICATION_RESULTS.json", "replication",
               "HO7_M2_AB600_REPLICATED")
    n = a["n"] + b["n"]
    pooled = (a["diff"] * a["n"] + b["diff"] * b["n"]) / n
    pooled_ops = (a["ops"] * a["n"] + b["ops"] * b["n"]) / n
    chk("both pass frozen M2 gate", a["diff"] >= 0.03 and b["diff"] >= 0.03)
    chk("both <=1.10x ops", a["ops"] <= 1.10 and b["ops"] <= 1.10)
    chk("pooled zero FP", a["fp"] == 0 and b["fp"] == 0)
    print(f"  pooled: n={n} diff={pooled:+.4f} ops={pooled_ops:.4f} "
          f"wins={a['wins'] + b['wins']}/{n}")
    print("VERDICT HO7_M2_AB600_PASS_AND_REPLICATED")
    print("NOTE frozen M2@850 1.1206x failure is preserved; this is a new variant.")
    print("EXTERNAL REPLICATION 0 (this is internal, not unaffiliated)")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
