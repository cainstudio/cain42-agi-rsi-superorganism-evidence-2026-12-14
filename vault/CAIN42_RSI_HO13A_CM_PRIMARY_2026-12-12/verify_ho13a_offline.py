#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-13A (CM primary replication)."""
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
P = ROOT / "CAIN42_RSI_HO13A_CM_PRIMARY_2026-12-12"
PRE = P / "RSI_HO13A_PREREGISTRATION.json"
RES = P / "RSI_HO13A_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = st.fmean(d)
    sd = st.stdev(d)
    se = sd / math.sqrt(n)
    tc = {15: 2.131, 19: 2.093, 23: 2.069, 29: 2.045, 59: 2.001}.get(n - 1, 1.96)
    return {"mean": round(m, 6), "ci": [round(m - tc * se, 6), round(m + tc * se, 6)],
            "wins": sum(1 for x in d if x > 1e-12), "losses": sum(1 for x in d if x < -1e-12)}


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
    chk("no errors", res["errors"]["board"] == 0 and res["errors"]["deploy"] == 0)
    chk("seeds match", res["deployment_seeds"] == pre["deployment_seeds"])
    chk("selection draws match", res["selection"]["draws"] == pre["selection_draws"])

    sel = res["selection"]
    board = sel["board"]
    archs = list(board)
    means = {a: st.fmean(board[a]["solve"]) for a in archs}
    for a in archs:
        chk(f"sel mean {a}", abs(means[a] - sel["means"][a]) < 1e-6)
    top = max(means, key=lambda a: (means[a], a))
    chk("selected replay", top == sel["selected"])
    bops = sum(sum(board[a]["board_ops"]) for a in archs)
    chk("board ops replay", abs(bops - sel["board_ops"]) < 1.0)

    rows = res["raw_rows"]
    by = {}
    for r in rows:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    seeds = res["deployment_seeds"]
    chk("arms present", set(by) == {"ARGMAX_ARCH", "LEVEL3_STATIC_Q1",
                                    "COMPUTE_MATCHED_UNIVERSAL_NONREC"})
    for a in by:
        sv = [by[a][s]["unseen_5dom_solve"] for s in seeds]
        chk(f"arm mean {a}", abs(st.fmean(sv) - res["arms"][a]["mean"]) < 1e-6)
        chk(f"arm ops {a}", abs(st.fmean([by[a][s]["full_ops"] for s in seeds]) - res["arms"][a]["ops_mean"]) < 0.051)
        chk(f"arm fp {a}", sum(by[a][s]["false_positives"] for s in seeds) == res["arms"][a]["fp"])

    h = paired([by["ARGMAX_ARCH"][s]["unseen_5dom_solve"] for s in seeds],
               [by["COMPUTE_MATCHED_UNIVERSAL_NONREC"][s]["unseen_5dom_solve"] for s in seeds])
    chk("H1 mean", abs(h["mean"] - res["h1_argmax_minus_cm"]["mean"]) < 1e-6)
    chk("H1 CI", h["ci"] == res["h1_argmax_minus_cm"]["ci95_t"])
    chk("H1 wins", h["wins"] == res["h1_argmax_minus_cm"]["wins"])
    ag = st.fmean([by["ARGMAX_ARCH"][s]["full_ops"] for s in seeds])
    cm = st.fmean([by["COMPUTE_MATCHED_UNIVERSAL_NONREC"][s]["full_ops"] for s in seeds])
    chk("per-task ratio", abs(ag / cm - res["ops_ratio_per_task"]) < 1e-4)
    life = (bops + pre["stream_n_for_compute_gate"] * ag) / (pre["stream_n_for_compute_gate"] * cm)
    chk("lifecycle ratio", abs(life - res["full_lifecycle_ratio_at_N"]) < 1e-4)
    c1 = bool(h["mean"] >= 0.03 and h["ci"][0] > 0 and res["arms"]["ARGMAX_ARCH"]["fp"] == 0)
    c2 = bool(life <= 1.10)
    chk("C1 replay", c1 == res["flags"]["C1"])
    chk("C2 replay", c2 == res["flags"]["C2"])
    exp = "CM_SELECTOR_REPLICATED" if (c1 and c2) else "CM_SELECTOR_NOT_REPLICATED"
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(rows))
    for r in t:
        if r.get("arm") == "ARGMAX_ARCH" and r.get("seed") == seeds[0]:
            r["unseen_5dom_solve"] = 1.0 - r["unseen_5dom_solve"]
    by2 = {}
    for r in t:
        if "error" not in r:
            by2.setdefault(r["arm"], {})[r["seed"]] = r
    h2 = paired([by2["ARGMAX_ARCH"][s]["unseen_5dom_solve"] for s in seeds],
                [by2["COMPUTE_MATCHED_UNIVERSAL_NONREC"][s]["unseen_5dom_solve"] for s in seeds])
    chk("tamper detected", abs(h2["mean"] - h["mean"]) > 1e-9)

    print()
    print("C1(capability)", c1, "C2(compute@N=5000)", c2)
    print("VERDICT", res["verdict"], "| breakeven N(1.10)", res["breakeven_n_1_10"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
