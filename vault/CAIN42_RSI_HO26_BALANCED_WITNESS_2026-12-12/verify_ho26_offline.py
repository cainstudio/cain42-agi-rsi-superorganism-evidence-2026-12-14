#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-26 (balanced witness)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO26_BALANCED_WITNESS_2026-12-12"
PRE = P / "RSI_HO26_PREREGISTRATION.json"
RES = P / "RSI_HO26_RESULTS.json"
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
    kmax = pre["k_max"]
    for kind in pre["arms"]:
        for k in range(kmax + 1):
            sub = [r["over"] for r in rows if r["kind"] == kind and r["k"] == k]
            chk(f"rows {kind}@{k}", len(sub) == pre["tasks"])
            chk(f"curve {kind}@{k}", abs(st.fmean(sub) - res["summary"][kind]["curve"][str(k)]) < 1e-6)
        curve = {k: st.fmean([r["over"] for r in rows if r["kind"] == kind and r["k"] == k])
                 for k in range(kmax + 1)}
        cross = next((k for k in range(kmax + 1) if curve[k] <= 0.01), None)
        chk(f"crossing {kind}", cross == res["summary"][kind]["crossing"])
        chk(f"residual {kind}",
            sum(1 for r in rows if r["kind"] == kind and r["k"] == kmax and r["wrong"] > 0)
            == res["summary"][kind]["residual_wrong_tasks"])
    b5 = res["summary"]["UNION_BALANCED"]["curve"]["5"]
    m5 = res["summary"]["UNION_MAXDIST"]["curve"]["5"]
    B1 = bool(b5 <= 0.01)
    B2 = bool(b5 <= m5 - 0.01)
    B3 = bool(res["summary"]["UNION_BALANCED"]["precompute_evals"]
              <= 4 * res["summary"]["FIXED"]["precompute_evals"])
    B4 = bool(res["summary"]["UNION_BALANCED"]["residual_wrong_tasks"] <= 2)
    chk("B1 replay", B1 == res["flags"]["B1"])
    chk("B2 replay", B2 == res["flags"]["B2"])
    chk("B3 replay", B3 == res["flags"]["B3"])
    chk("B4 replay", B4 == res["flags"]["B4"])
    exp = ("BALANCED_WITNESS_SUPPORTED" if (B1 and B2) else "BALANCED_WITNESS_NOT_SUPPORTED") + " · " + \
          ("COST_OK" if B3 else "COST_HIGH") + " · " + ("RESIDUAL_OK" if B4 else "RESIDUAL_HIGH")
    chk("verdict replay", exp == res["verdict"])

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["kind"] == "UNION_BALANCED" and r["k"] == 5 and r["seed"] == pre["seeds"][0] and r["k_i"] == 0:
            r["over"] = 1.0
    c2 = st.fmean([r["over"] for r in t if r["kind"] == "UNION_BALANCED" and r["k"] == 5])
    chk("tamper detected", abs(c2 - b5) > 1e-9)

    print()
    for kind in pre["arms"]:
        print(kind, {k: round(res["summary"][kind]["curve"][str(k)], 4) for k in range(kmax + 1)},
              "crossing", res["summary"][kind]["crossing"],
              "residual", res["summary"][kind]["residual_wrong_tasks"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
