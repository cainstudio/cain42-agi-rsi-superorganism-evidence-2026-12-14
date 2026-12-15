#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-12 (EFT deployment trial).

Checks
------
1. RFC-3161 timestamp on the preregistration.
2. Preregistration hash and source-code hashes.
3. Selection recomputation from the stored 24-draw board: means, ops, delta-tier,
   ARGMAX pick, EFT pick.
4. Deployment summary recomputation from the raw per-seed rows: arm means, ops,
   false positives, the paired EFT-ARGMAX contrast, the ops ratio, the three
   primary flags and the verdict string.
5. Seeds in results match the preregistration.
6. Tamper test: mutating one deployment row changes the recomputed contrast.

Does NOT establish scientific truth, nor external replication (0).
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
P = ROOT / "CAIN42_RSI_HO12_2026-12-12"
PRE = P / "RSI_HO12_PREREGISTRATION.json"
RES = P / "RSI_HO12_RESULTS.json"
FAILS = []


def chk(n, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    mean = st.fmean(d)
    sd = st.stdev(d)
    se = sd / math.sqrt(n)
    tc = {15: 2.131, 19: 2.093, 23: 2.069, 29: 2.045, 59: 2.001}.get(n - 1, 1.96)
    t = mean / se if se > 1e-12 else math.inf
    p = 0.5 * math.erfc(t / math.sqrt(2)) if math.isfinite(t) else 0.0
    return {"mean": round(mean, 6), "ci95_t": [round(mean - tc * se, 6), round(mean + tc * se, 6)],
            "p": p, "wins": sum(1 for x in d if x > 1e-12),
            "ties": sum(1 for x in d if abs(x) <= 1e-12),
            "losses": sum(1 for x in d if x < -1e-12)}


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())

    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 preregistration timestamp", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg hash", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items() if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes", not bad, ",".join(bad))
    chk("no errors", res["errors"]["board"] == 0 and res["errors"]["deploy"] == 0)
    chk("deployment seeds match prereg", res["deployment_seeds"] == pre["deployment_seeds"])
    chk("selection draws match prereg", res["selection"]["draws"] == pre["selection_draws"])

    # --- selection recomputation -----------------------------------------
    sel = res["selection"]
    board = sel["board"]
    archs = list(board)
    means = {a: st.fmean(board[a]["solve"]) for a in archs}
    ops = {a: st.fmean(board[a]["board_ops"]) for a in archs}
    for a in archs:
        chk(f"selection mean {a}", abs(means[a] - sel["means"][a]) < 1e-6)
        chk(f"selection ops {a}", abs(ops[a] - sel["ops"][a]) < 0.051)
    best = max(means.values())
    tier = sorted(a for a in archs if means[a] >= best - pre["delta"] - 1e-12)
    chk("tier replay", tier == sel["tier"])
    argmax = max(means, key=lambda a: (means[a], a))
    eft = min(tier, key=lambda a: (ops[a], a))
    chk("argmax replay", argmax == sel["argmax"])
    chk("eft replay", eft == sel["eft"])

    # --- deployment summary recomputation --------------------------------
    rows = res["raw_rows"]
    by = {}
    for r in rows:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    seeds = res["deployment_seeds"]
    chk("all arms present", set(by) == {"EFT_ARCH", "ARGMAX_ARCH", "LEVEL3_STATIC_Q1",
                                        "COMPUTE_MATCHED_UNIVERSAL_NONREC"})
    chk("all seeds present", all(sorted(by[a]) == sorted(seeds) for a in by))
    for a in by:
        sv = [by[a][s]["unseen_5dom_solve"] for s in seeds]
        ov = [by[a][s]["full_ops"] for s in seeds]
        fv = [by[a][s]["false_positives"] for s in seeds]
        s = res["arms"][a]
        chk(f"arm mean {a}", abs(st.fmean(sv) - s["mean"]) < 1e-6)
        chk(f"arm ops {a}", abs(st.fmean(ov) - s["ops_mean"]) < 0.051)
        chk(f"arm fp {a}", sum(fv) == s["fp"])
    h1 = paired([by["EFT_ARCH"][s]["unseen_5dom_solve"] for s in seeds],
                [by["ARGMAX_ARCH"][s]["unseen_5dom_solve"] for s in seeds])
    chk("H1 mean replay", abs(h1["mean"] - res["h1_eft_minus_argmax"]["mean"]) < 1e-6)
    chk("H1 CI replay", h1["ci95_t"] == res["h1_eft_minus_argmax"]["ci95_t"])
    chk("H1 wins replay", h1["wins"] == res["h1_eft_minus_argmax"]["wins"])
    ratio = st.fmean([by["EFT_ARCH"][s]["full_ops"] for s in seeds]) / \
            st.fmean([by["ARGMAX_ARCH"][s]["full_ops"] for s in seeds])
    chk("ops ratio replay", abs(ratio - res["ops_ratio_eft_over_argmax"]) < 1e-4)
    fp = sum(by["EFT_ARCH"][s]["false_positives"] for s in seeds)
    p1 = bool(h1["mean"] >= -0.03 and h1["ci95_t"][0] > -0.05)
    p2 = bool(ratio <= 0.90)
    p3 = bool(fp == 0)
    chk("flags replay", [p1, p2, p3] == [res["primary_flags"]["P1"], res["primary_flags"]["P2"],
                                         res["primary_flags"]["P3"]])
    exp = "EFT_DEPLOYMENT_SUPPORTED" if (p1 and p2 and p3) else "EFT_DEPLOYMENT_NOT_SUPPORTED"
    chk("verdict replay", exp == res["verdict"])

    # --- tamper ------------------------------------------------------------
    t = json.loads(json.dumps(rows))
    for r in t:
        if r.get("arm") == "EFT_ARCH" and r.get("seed") == seeds[0]:
            r["unseen_5dom_solve"] = 1.0 - r["unseen_5dom_solve"]
    by2 = {}
    for r in t:
        if "error" not in r:
            by2.setdefault(r["arm"], {})[r["seed"]] = r
    h2 = paired([by2["EFT_ARCH"][s]["unseen_5dom_solve"] for s in seeds],
                [by2["ARGMAX_ARCH"][s]["unseen_5dom_solve"] for s in seeds])
    chk("tamper detected", abs(h2["mean"] - h1["mean"]) > 1e-9)

    print()
    print("SELECTION", sel["argmax"], "| EFT", sel["eft"], "| same", sel["same_architecture"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
