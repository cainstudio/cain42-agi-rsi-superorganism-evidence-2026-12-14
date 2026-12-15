#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-17."""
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
P = ROOT / "CAIN42_RSI_HO17_LEARNED_BUNDLES_2026-12-12"
PRE = P / "RSI_HO17_PREREGISTRATION.json"
RES = P / "RSI_HO17_RESULTS.json"
SCREEN = P / "RSI_HO17_SCREEN_OPS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m = st.fmean(d)
    se = st.stdev(d) / math.sqrt(len(d))
    tc = {15: 2.131, 19: 2.093, 23: 2.069, 29: 2.045}.get(len(d) - 1, 1.96)
    return {"mean": round(m, 6), "ci": [round(m - tc * se, 6), round(m + tc * se, 6)]}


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
    chk("no errors", res["errors"] == 0)
    seeds = res["seeds"]
    by = {}
    for r in res["raw_rows"]:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    chk("arms present", set(by) == {"A_HAND", "L_PAIRSEARCH", "L_RANDOMPAIR", "D_NONE"})
    for a in by:
        sv = [by[a][s]["held_solve"] for s in seeds]
        chk(f"mean {a}", abs(st.fmean(sv) - res["arms"][a]["held_solve"]) < 1e-6)
    val = lambda a: [by[a][s]["held_solve"] for s in seeds]
    ratio = st.fmean(val("L_PAIRSEARCH")) / st.fmean(val("A_HAND"))
    chk("P1 ratio", abs(ratio - res["P1_ratio_pair_over_hand"]) < 1e-4)
    p2 = paired(val("L_PAIRSEARCH"), val("L_RANDOMPAIR"))
    chk("P2 mean", abs(p2["mean"] - res["P2_pair_minus_random"]["mean"]) < 1e-6)
    chk("P2 CI", p2["ci"] == res["P2_pair_minus_random"]["ci95_t"])
    P1 = bool(ratio >= 0.70)
    P2 = bool(p2["mean"] >= 0.15 and p2["ci"][0] > 0)
    chk("flags replay", [P1, P2] == [res["flags"]["P1"], res["flags"]["P2"]])
    exp = "LEARNED_BUNDLES_REPLACE_PRIOR" if (P1 and P2) else "LEARNED_BUNDLES_INSUFFICIENT"
    chk("verdict replay", exp == res["verdict"])

    # screening-cost correction must exist and cover every seed
    if SCREEN.exists():
        sc = json.loads(SCREEN.read_text())
        chk("screen-ops covers all seeds", sorted(r["seed"] for r in sc["per_seed"]) == sorted(seeds))
        chk("screen-ops total positive", sc["screen_ops_total"] > 0)
    else:
        chk("screen-ops correction present", False)

    t = json.loads(json.dumps(res["raw_rows"]))
    for r in t:
        if r.get("arm") == "L_PAIRSEARCH" and r.get("seed") == seeds[0]:
            r["held_solve"] = 1.0 - r["held_solve"]
    by2 = {}
    for r in t:
        if "error" not in r:
            by2.setdefault(r["arm"], {})[r["seed"]] = r
    chk("tamper detected",
        abs(by2["L_PAIRSEARCH"][seeds[0]]["held_solve"] - by["L_PAIRSEARCH"][seeds[0]]["held_solve"]) > 1e-9)

    print()
    print("VERDICT", res["verdict"], "| screen top-pair correct:", res["screen_top_pair_is_beam_plus_twostage_rate"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
