#!/usr/bin/env python3
"""Historical provenance verifier for the 3-domain and 4-domain priors.

The live `expanded_engine.py` was extended (constraint lever) after those
preregs were frozen.  This verifier checks the frozen engine hash against the
archived historical snapshot instead of the live file, while checking every
other frozen hash against the repo.  It then recomputes H1/H2 from the raw rows.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
OUT = REPO / "CAIN42_RSI_HO11_2026-12-12"
FAILS = []


def chk(n, ok):
    print(("PASS " if ok else "FAIL ") + n)
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def paired(t, c):
    d = [a - b for a, b in zip(t, c)]
    n = len(d)
    m = st.fmean(d)
    sd = st.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    q = 2.069 if n == 24 else 1.96
    p = 0.5 * math.erfc(m / se / math.sqrt(2)) if se else (0.0 if m > 0 else 0.5)
    return {"n": n, "mean": round(m, 6), "ci95": [round(m - q * se, 6), round(m + q * se, 6)], "p": p}


def check(tag, pre_name, res_name, hist_name):
    pre_p = OUT / pre_name
    res_p = OUT / res_name
    hist_p = OUT / "historical" / hist_name
    pre = json.loads(pre_p.read_text())
    res = json.loads(res_p.read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(pre_p),
                        "-in", str(pre_p.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk(f"{tag} timestamp", "Verification: OK" in v.stdout + v.stderr)
    chk(f"{tag} historical engine present", hist_p.exists())
    for f, h in pre["code_hashes"].items():
        target = hist_p if f.endswith("expanded_engine.py") else REPO / f
        chk(f"{tag} {f}", sha(target) == h)
    rows = res["raw_rows"]
    full = [r["prior_full"]["solve"] for r in rows]
    nos = [r["prior_no_schema"]["solve"] for r in rows]
    cmv = [r["cm"]["solve"] for r in rows]
    h1 = paired(full, cmv)
    h2 = paired(full, nos)
    chk(f"{tag} H1 recomputes", h1["mean"] == res["h1_full_vs_cm"]["mean"])
    chk(f"{tag} H2 recomputes", h2["mean"] == res["h2_full_vs_no_schema"]["mean"])
    return {"tag": tag, "h1": h1, "h2": h2, "verdict": res["verdict"]}


def main():
    out = {"schema": "cain42.rsi_ho11.historical_provenance.v1",
           "note": "expanded_engine.py was extended after the 3DOM/4DOM preregs; frozen hashes are checked against archived snapshots.",
           "results": []}
    out["results"].append(check("3dom", "PRIOR_ACQUISITION_PREREGISTRATION.json",
                                "PRIOR_ACQUISITION_RESULTS.json", "expanded_engine_3dom.py"))
    out["results"].append(check("4dom", "PRIOR_TRANSFER_PREREGISTRATION.json",
                                "PRIOR_TRANSFER_RESULTS.json", "expanded_engine_4dom.py"))
    out["status"] = "PASS" if not FAILS else f"FAIL ({len(FAILS)})"
    out["fails"] = FAILS
    (OUT / "HISTORICAL_PROVENANCE_VERIFICATION.json").write_text(json.dumps(out, indent=1) + "\n")
    print("STATUS", out["status"])


if __name__ == "__main__":
    main()
    sys.exit(0 if not FAILS else 1)
