#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-24 (witness construction)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO24_WITNESS_CONSTRUCTION_2026-12-12"
PRE = P / "RSI_HO24_PREREGISTRATION.json"
RES = P / "RSI_HO24_RESULTS.json"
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
        chk(f"residual {kind}", sum(1 for r in rows if r["kind"] == kind and r["k"] == kmax and r["wrong"] > 0)
            == res["summary"][kind]["residual_wrong_tasks"])
    w8 = res["summary"]["SHORT_WITNESS"]["curve"][str(kmax)]
    f8 = res["summary"]["FIXED"]["curve"][str(kmax)]
    W1 = bool(w8 <= 0.01)
    W2 = bool(w8 <= f8 - 0.02)
    W3 = bool(res["summary"]["SHORT_WITNESS"]["precompute_evals"]
              <= 4 * res["summary"]["FIXED"]["precompute_evals"])
    chk("W1 replay", W1 == res["flags"]["W1"])
    chk("W2 replay", W2 == res["flags"]["W2"])
    chk("W3 replay", W3 == res["flags"]["W3"])
    exp = ("CONSTRUCTION_SUPPORTED" if (W1 and W2) else "CONSTRUCTION_NOT_SUPPORTED") + " · " + \
          ("COST_OK" if W3 else "COST_HIGH")
    chk("verdict replay", exp == res["verdict"])

    addp = P / "RSI_HO24_ADDENDUM_UNION.json"
    chk("addendum present", addp.exists())
    if addp.exists():
        add = json.loads(addp.read_text())
        chk("addendum counts", add["tasks"] == pre["tasks"]
            and 0 <= add["all_separable_by_union"] <= add["tasks_with_wrong_candidates"] <= add["tasks"])
        chk("addendum rate arithmetic",
            abs(add["separable_rate"] - add["all_separable_by_union"] / max(1, add["tasks_with_wrong_candidates"])) < 5e-5)
        chk("addendum labelled post-hoc", add.get("class") == "POST-HOC exploratory")

    t = json.loads(json.dumps(rows))
    for r in t:
        if r["kind"] == "FIXED" and r["k"] == kmax and r["seed"] == pre["seeds"][0] and r["k_i"] == 0:
            r["over"] = 1.0
    c2 = st.fmean([r["over"] for r in t if r["kind"] == "FIXED" and r["k"] == kmax])
    chk("tamper detected", abs(c2 - f8) > 1e-9)

    print()
    for kind in pre["arms"]:
        print(kind, {k: round(res["summary"][kind]["curve"][str(k)], 4) for k in range(kmax + 1)},
              "crossing", res["summary"][kind]["crossing"])
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
