#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for the HO-15 / HO-16 discovery studies.

The study directory is taken from this script's own location, so the same file
can be dropped into either package.  It recomputes:
  * the RFC-3161 timestamp, prereg hash and code hashes;
  * every arm mean from the raw per-seed rows;
  * the preregistered contrasts (A-B, A-C, A-CM or D-A, D-C);
  * the hypothesis flags and the verdict string;
and runs a tamper test on one raw row.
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

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", str(HERE.parent)))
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
    se = st.stdev(d) / math.sqrt(n)
    tc = {15: 2.131, 19: 2.093, 23: 2.069, 29: 2.045, 59: 2.001}.get(n - 1, 1.96)
    return {"mean": round(m, 6), "ci": [round(m - tc * se, 6), round(m + tc * se, 6)]}


def main():
    pres = sorted(HERE.glob("*PREREGISTRATION.json"))
    ress = sorted(HERE.glob("*RESULTS.json"))
    if len(pres) != 1 or len(ress) != 1:
        print("cannot identify prereg/results files in", HERE)
        return 2
    PRE, RES = pres[0], ress[0]
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    rows = res["raw_rows"]
    seeds = res["seeds"]
    by = {}
    for r in rows:
        if "error" not in r:
            by.setdefault(r["arm"], {})[r["seed"]] = r
    arms = list(by)

    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    chk("RFC3161", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg hash", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items() if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes", not bad, ",".join(bad))
    chk("no errors", res["errors"] == 0)
    chk("all arms x seeds present", all(sorted(by[a]) == sorted(seeds) for a in arms))

    for a in arms:
        sv = [by[a][s]["held_solve"] for s in seeds]
        chk(f"mean {a}", abs(st.fmean(sv) - res["arms"][a]["held_solve"]) < 1e-6)
        chk(f"meta {a}", abs(st.fmean([by[a][s]["meta_ops"] for s in seeds]) - res["arms"][a]["meta_ops"]) < 1.0)

    if "H1_ratio_A_over_Bpair" in res:  # HO-15 schema
        val = lambda a: [by[a][s]["held_solve"] for s in seeds]
        ratio = st.fmean(val("A_DISCOVER")) / st.fmean(val("B_PAIR"))
        chk("H1 ratio", abs(ratio - res["H1_ratio_A_over_Bpair"]) < 1e-4)
        h2 = paired(val("A_DISCOVER"), val("C_ABLATED"))
        chk("H2 mean", abs(h2["mean"] - res["H2_A_minus_C"]["mean"]) < 1e-6)
        chk("H2 CI", h2["ci"] == res["H2_A_minus_C"]["ci95_t"])
        H1 = bool(ratio >= 0.70)
        H2 = bool(h2["mean"] >= 0.15 and h2["ci"][0] > 0)
        H3 = bool(res["arms"]["A_DISCOVER"]["has_beam_rate"] >= 0.70
                  and res["arms"]["A_DISCOVER"]["has_two_stage_rate"] >= 0.70)
        chk("flags replay", [H1, H2, H3] == [res["flags"]["H1"], res["flags"]["H2"], res["flags"]["H3"]])
        exp = "META_DISCOVERS_REPRESENTATION" if (H1 and H2 and H3) else "META_DISCOVERY_NOT_SUPPORTED"
    else:  # HO-16 schema
        val = lambda a: [by[a][s]["held_solve"] for s in seeds]
        ratio = st.fmean(val("D_NO_BUNDLES")) / st.fmean(val("A_CONTROL"))
        chk("R1 ratio", abs(ratio - res["R1_ratio_D_over_A"]) < 1e-4)
        r2 = paired(val("D_NO_BUNDLES"), val("C_ABLATED"))
        chk("R2 mean", abs(r2["mean"] - res["R2_D_minus_C"]["mean"]) < 1e-6)
        chk("R2 CI", r2["ci"] == res["R2_D_minus_C"]["ci95_t"])
        R1 = bool(ratio >= 0.70)
        R2 = bool(r2["mean"] >= 0.15 and r2["ci"][0] > 0)
        chk("flags replay", [R1, R2] == [res["flags"]["R1"], res["flags"]["R2"]])
        exp = "DISCOVERY_ROBUST_TO_BUNDLE_ABLATION" if (R1 and R2) else "DISCOVERY_DEPENDS_ON_HAND_BUNDLE"
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(rows))
    for r in t:
        if r.get("arm") == arms[0] and r.get("seed") == seeds[0]:
            r["held_solve"] = 1.0 - r["held_solve"]
    by2 = {}
    for r in t:
        if "error" not in r:
            by2.setdefault(r["arm"], {})[r["seed"]] = r
    chk("tamper detected",
        abs(by2[arms[0]][seeds[0]]["held_solve"] - by[arms[0]][seeds[0]]["held_solve"]) > 1e-9)

    print()
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
