#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-25 (union witness)."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO25_UNION_WITNESS_2026-12-12"
PRE = P / "RSI_HO25_PREREGISTRATION.json"
RES = P / "RSI_HO25_RESULTS.json"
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
    w8 = res["summary"]["UNION_WITNESS"]["curve"][str(kmax)]
    f8 = res["summary"]["FIXED"]["curve"][str(kmax)]
    U1 = bool(w8 <= 0.01)
    U2 = bool(w8 <= f8 - 0.02)
    U3 = bool(res["summary"]["UNION_WITNESS"]["precompute_evals"]
              <= 4 * res["summary"]["FIXED"]["precompute_evals"])
    chk("U1 replay", U1 == res["flags"]["U1"])
    chk("U2 replay", U2 == res["flags"]["U2"])
    chk("U3 replay", U3 == res["flags"]["U3"])
    exp = ("UNION_WITNESS_SUPPORTED" if (U1 and U2) else "UNION_WITNESS_NOT_SUPPORTED") + " · " + \
          ("COST_OK" if U3 else "COST_HIGH")
    chk("verdict replay", exp == res["verdict"])

    pilot = P / "PILOT_BALANCED_ACQUISITION.json"
    chk("exploratory pilot present and labelled", pilot.exists()
        and json.loads(pilot.read_text()).get("class") == "EXPLORATORY PILOT")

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
