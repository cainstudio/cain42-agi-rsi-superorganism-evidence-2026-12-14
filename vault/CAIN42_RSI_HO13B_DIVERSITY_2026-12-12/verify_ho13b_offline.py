#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-13B (diversity gate)."""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import random
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO13B_DIVERSITY_2026-12-12"
PRE = P / "RSI_HO13B_PREREGISTRATION.json"
RES = P / "RSI_HO13B_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _si(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def tier(means, delta):
    best = max(means.values())
    return sorted(k for k, v in means.items() if v >= best - delta - 1e-12)


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    draws = res["draws"]
    board = res["board"]
    archs = list(board)
    S = {a: board[a]["solve"] for a in archs}
    ha, hb = res["folds_idx"]["A"], res["folds_idx"]["B"]
    delta = pre["delta"]

    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    chk("RFC3161", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg hash", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items() if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes", not bad, ",".join(bad))
    chk("no errors", res["errors"] == 0)
    chk("matrix aligned", all(len(S[a]) == len(draws) for a in archs))

    for fname, eidx, ridx in (("A_eval_B_ref", ha, hb), ("B_eval_A_ref", hb, ha)):
        rm = {a: st.fmean([S[a][i] for i in ridx]) for a in archs}
        f = res["folds"][fname]
        for a in archs:
            chk(f"{fname} mean {a}", abs(rm[a] - f["ref_means"][a]) < 1e-6)
        chk(f"{fname} tier", tier(rm, delta) == f["tier"])
        chk(f"{fname} spread", abs((max(rm.values()) - min(rm.values())) - f["spread"]) < 1e-6)
        chk(f"{fname} gate", bool(len(tier(rm, delta)) <= 4 and (max(rm.values()) - min(rm.values())) >= 0.10) == f["gate_pass"])

    for M in pre["m_grid"]:
        ex, th, runs = [], [], []
        for rep in range(pre["replicates"]):
            rng = random.Random(_si("ho13b|pow", M, rep))
            for eidx, ridx in ((ha, hb), (hb, ha)):
                rm = {a: st.fmean([S[a][i] for i in ridx]) for a in archs}
                t = set(tier(rm, delta))
                target = max(rm, key=lambda a: (rm[a], a))
                means = {a: st.fmean([S[a][i] for i in rng.sample(eidx, M)]) for a in archs}
                pick = max(means, key=lambda a: (means[a], a))
                ex.append(1.0 if pick == target else 0.0)
                th.append(1.0 if pick in t else 0.0)
                runs.append(M * len(archs))
        p = res["power"][str(M)]
        chk(f"power replay M={M}", abs(st.fmean(ex) - p["p_exact"]) < 1e-4)
        chk(f"tier replay M={M}", abs(st.fmean(th) - p["p_tier_hit"]) < 1e-4)
        chk(f"runs replay M={M}", abs(st.fmean(runs) - p["runs"]) < 1e-6)

    gate = all(res["folds"][f]["gate_pass"] for f in res["folds"])
    primary = bool(res["power"]["32"]["p_exact"] >= 0.60)
    chk("gate replay", gate == res["gate_pass"])
    chk("primary replay", primary == res["primary_pass"])
    exp = ("DIVERSITY_GATE_RESTORES_IDENTIFIABILITY" if gate and primary
           else ("SUBSTRATE_CANNOT_SUPPORT_SELECTION" if not gate
                 else "DIVERGENCE_INSUFFICIENT_FOR_IDENTIFIABILITY"))
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(S))
    t[archs[0]][hb[0]] = 1.0 - t[archs[0]][hb[0]]
    rm2 = {a: st.fmean([t[a][i] for i in hb]) for a in archs}
    rm1 = {a: st.fmean([S[a][i] for i in hb]) for a in archs}
    chk("tamper detected", any(abs(rm2[a] - rm1[a]) > 1e-9 for a in archs))

    print()
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
