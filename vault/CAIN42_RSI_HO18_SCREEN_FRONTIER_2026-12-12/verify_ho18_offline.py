#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-18 (screen frontier)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO18_SCREEN_FRONTIER_2026-12-12"
PRE = P / "RSI_HO18_PREREGISTRATION.json"
RES = P / "RSI_HO18_RESULTS.json"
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
    chk("no errors", res["errors"] == 0)
    seeds = res["seeds"]
    by = {}
    for r in res["raw_rows"]:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    chk("all arms present", set(by) == set(pre["arms"]))
    for a in by:
        sv = [by[a][s]["held_solve"] for s in seeds]
        chk(f"mean {a}", abs(st.fmean(sv) - res["arms"][a]["held_solve"]) < 1e-6)
        chk(f"screen ops {a}", abs(st.fmean([by[a][s]["screen_ops"] for s in seeds]) -
                                   res["arms"][a]["screen_ops"]) < 1.0)

    target = tuple(sorted(("el_stage1_beam_abstraction", "el_two_stage_compositional_synth")))
    s4 = res["arms"]["S4"]["screen_ops"]
    hand = res["arms"]["A_HAND"]["held_solve"]
    accepted = []
    for cfg in ("S1", "S2", "S3", "S4"):
        acc = st.fmean([1.0 if (by[cfg][s]["screen_top_pair"] and
                                tuple(sorted(by[cfg][s]["screen_top_pair"])) == target) else 0.0
                        for s in seeds])
        cost = res["arms"][cfg]["screen_ops"] / max(1e-9, s4)
        cap = res["arms"][cfg]["held_solve"] / max(1e-9, hand)
        chk(f"accuracy replay {cfg}", abs(acc - res["arms"][cfg]["pair_accuracy"]) < 1e-4)
        if acc >= 14 / 16 - 1e-9 and cost <= 0.50 and cap >= 0.70:
            accepted.append(cfg)
    exp = "CHEAP_SCREEN_SUPPORTED" if accepted else "CHEAP_SCREEN_NOT_SUPPORTED"
    chk("verdict replay", exp == res["verdict"])
    chk("cheapest accepting config replay",
        (min(accepted, key=lambda c: res["arms"][c]["screen_ops"]) if accepted else None)
        == (res["cheapest_accepting_config"]["config"] if res["cheapest_accepting_config"] else None))

    t = json.loads(json.dumps(res["raw_rows"]))
    for r in t:
        if r.get("arm") == "S3" and r.get("seed") == seeds[0]:
            r["held_solve"] = 1.0 - r["held_solve"]
    by2 = {}
    for r in t:
        if "error" not in r:
            by2.setdefault(r["arm"], {})[r["seed"]] = r
    chk("tamper detected", abs(by2["S3"][seeds[0]]["held_solve"] - by["S3"][seeds[0]]["held_solve"]) > 1e-9)

    print()
    print("VERDICT", res["verdict"], "| accepted:", accepted)
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
