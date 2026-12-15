#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-23 (query frontier)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import random
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO23_QUERY_FRONTIER_2026-12-12"
PRE = P / "RSI_HO23_PREREGISTRATION.json"
RES = P / "RSI_HO23_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    chk("RFC3161", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg hash", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items() if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes", not bad, ",".join(bad))
    chk("task count", res["tasks"] == pre["tasks"])

    rows = res["raw_rows"]
    curve = {}
    for strat in ("WITNESS", "RANDOM"):
        for k in pre["k_grid"]:
            sub = [r["over"] for r in rows if r["strategy"] == strat and r["k"] == k]
            chk(f"rows {strat}@{k}", len(sub) == pre["tasks"])
            curve[(strat, k)] = st.fmean(sub)
            chk(f"curve replay {strat}@{k}",
                abs(curve[(strat, k)] - res["summary"][strat]["curve"][str(k)]) < 1e-6)

    def crossing(strat):
        for k in pre["k_grid"]:
            if curve[(strat, k)] <= pre["threshold"]:
                return k
        return None

    for strat in ("WITNESS", "RANDOM"):
        chk(f"crossing replay {strat}", crossing(strat) == res["summary"][strat]["crossing"])
    w = crossing("WITNESS")
    r = crossing("RANDOM")
    E1 = bool(w is not None and w <= 8)
    E2 = bool(w is not None and (r is None or w * 2 <= r))
    chk("E1 replay", E1 == res["flags"]["E1"])
    chk("E2 replay", E2 == res["flags"]["E2"])
    exp = "WITNESS_EFFICIENT" if (E1 and E2) else "WITNESS_NOT_EFFICIENT"
    chk("verdict replay", exp == res["verdict"])

    # residual-error characterisation must match the raw rows
    at12 = [r for r in rows if r["strategy"] == "WITNESS" and r["k"] == 12]
    res_wrong = sum(1 for r in at12 if r["wrong"] > 0)
    res_multi = sum(1 for r in at12 if r["alive"] > 1)
    chk("residual tasks with wrong survivor", res_wrong == 8, str(res_wrong))
    chk("residual tasks with >1 survivor", res_multi == 36, str(res_multi))

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["strategy"] == "RANDOM" and r["k"] == 12 and r["seed"] == pre["seeds"][0] and r["k_i"] == 0:
            r["over"] = 1.0
    c2 = st.fmean([r["over"] for r in t if r["strategy"] == "RANDOM" and r["k"] == 12])
    chk("tamper detected", abs(c2 - curve[("RANDOM", 12)]) > 1e-9)

    print()
    print("WITNESS curve", {k: round(curve[("WITNESS", k)], 4) for k in pre["k_grid"]})
    print("RANDOM  curve", {k: round(curve[("RANDOM", k)], 4) for k in pre["k_grid"]})
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
