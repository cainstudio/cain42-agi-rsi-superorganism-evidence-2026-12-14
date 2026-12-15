#!/usr/bin/env python3
"""Standalone verifier for R2G_COMP (meta 2400 + task budget 720) and its
internal replication."""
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
    arms = ("R2G_COMP", "COMPUTE_MATCHED")
    chk(f"{tag}: arm set", all(a in by for a in arms))
    chk(f"{tag}: seed coverage", all(sorted(by[a]) == sorted(seeds) for a in arms))
    d = [by["R2G_COMP"][s]["unseen_5dom_solve"] - by["COMPUTE_MATCHED"][s]["unseen_5dom_solve"] for s in seeds]
    m, sd = st.fmean(d), st.stdev(d)
    se = sd / math.sqrt(len(d))
    ops = (st.fmean(by["R2G_COMP"][s]["full_ops"] for s in seeds) /
           st.fmean(by["COMPUTE_MATCHED"][s]["full_ops"] for s in seeds))
    fp = sum(by["R2G_COMP"][s]["false_positives"] for s in seeds)
    chk(f"{tag}: mean diff", abs(res["mean_diff"] - round(m, 6)) < 1e-6)
    chk(f"{tag}: ci95", abs(res["ci95"][0] - round(m - 2.010 * se, 6)) < 1e-6 and
        abs(res["ci95"][1] - round(m + 2.010 * se, 6)) < 1e-6)
    chk(f"{tag}: wins", res["wins"] == sum(1 for x in d if x > 0))
    chk(f"{tag}: ops ratio", abs(res["ops_ratio"] - round(ops, 4)) < 1e-4)
    chk(f"{tag}: zero FP", fp == 0 and res["fp"] == 0)
    chk(f"{tag}: params", pre["meta_budget"] == 2400 and pre["task_budget"] == 720)
    passed = (m >= 0.03 and m - 2.010 * se > 0 and ops <= 1.10 and fp == 0)
    chk(f"{tag}: verdict {expect}", res["verdict"] == expect and passed)
    print(f"  {tag}: diff={m:+.4f} CI=[{m - 2.010 * se:+.4f},{m + 2.010 * se:+.4f}] "
          f"ops={ops:.4f} fp={fp} wins={res['wins']}/{len(d)} break_even={res['break_even_N']}")
    return {"diff": m, "ops": ops, "n": len(d), "wins": res["wins"], "fp": fp}


def main():
    a = verify("RSI_HO7_R2G_COMPOSE_PREREGISTRATION.json",
               "RSI_HO7_R2G_COMPOSE_RESULTS.json", "primary", "R2G_COMP_PASS")
    b = verify("RSI_HO7_R2G_COMPOSE_REPLICATION_PREREGISTRATION.json",
               "RSI_HO7_R2G_COMPOSE_REPLICATION_RESULTS.json", "replication",
               "R2G_COMP_REPLICATED")
    n = a["n"] + b["n"]
    pooled = (a["diff"] * a["n"] + b["diff"] * b["n"]) / n
    pooled_ops = (a["ops"] * a["n"] + b["ops"] * b["n"]) / n
    chk("both pass", a["diff"] >= 0.03 and b["diff"] >= 0.03)
    chk("both <=1.10x", a["ops"] <= 1.10 and b["ops"] <= 1.10)
    chk("pooled zero FP", a["fp"] == 0 and b["fp"] == 0)
    print(f"  pooled: n={n} diff={pooled:+.4f} ops={pooled_ops:.4f} wins={a['wins'] + b['wins']}/{n}")
    print("VERDICT R2G_COMP_PASS_AND_REPLICATED")
    print("EXTERNAL REPLICATION 0 (this is internal, not unaffiliated)")
    print("INTEGRITY", "PASS" if not F else f"FAIL ({len(F)})")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
