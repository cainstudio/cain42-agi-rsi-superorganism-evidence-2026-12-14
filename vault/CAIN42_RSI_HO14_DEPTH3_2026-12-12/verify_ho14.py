#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-14. Zero CAIN imports; python3 -I."""
from __future__ import annotations

import hashlib, json, math, pathlib, statistics as st, subprocess, sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO14_PREREGISTRATION.json"
RES = PKG / "RSI_HO14_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok:
        FAILS.append(n)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def close(a, b, t=1e-5):
    return abs(float(a) - float(b)) <= t


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    rows = res["raw_rows"]
    dev, held = pre["seeds"]["dev"], pre["seeds"]["held"]
    arms = pre["arms"]
    tsa = json.loads((PKG / "RSI_HO14_TSA.json").read_text())
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 verifies stamped prereg", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))
    chk("v2 aborted record preserved", (PKG / "RSI_HO14_ABORTED_RUN_V2.json").exists()
        and (PKG / "RSI_HO14_PREREGISTRATION_V2_ABORTED.tsr").exists())

    def mean(arm, fam, b):
        return st.fmean(r["solve"] for r in rows
                        if r["arm"] == arm and r["family"] == fam and r["budget"] == b)

    def contrast(a, b, fam, bud):
        by = {}
        for r in rows:
            if r["family"] == fam and r["budget"] == bud:
                by.setdefault(r["arm"], {})[r["seed"]] = r["solve"]
        d = [by[a][s] - by[b][s] for s in (dev if fam == "dev" else held)]
        m = st.fmean(d); se = st.stdev(d) / math.sqrt(len(d))
        return m, [m - 2.069 * se, m + 2.069 * se]

    for bud, key in ((600, "budget_600"), (300, "budget_300")):
        for fam in ("dev", "held"):
            for a in arms:
                chk(f"{key} {fam} {a}", close(mean(a, fam, bud), res[key][fam][a]))
    c = res["contrasts"]
    checks = [
        ("600_NEW_minus_V4", "D3_NEW_STRUCT", "V4_ALL", "dev", 600),
        ("600_NEW_minus_EXIST", "D3_NEW_STRUCT", "D3_EXIST_STRUCT", "dev", 600),
        ("600_NEW_minus_RANDOM", "D3_NEW_STRUCT", "D3_NEW_RANDOM", "dev", 600),
        ("600_held_NEW_minus_V4", "D3_NEW_STRUCT", "V4_ALL", "held", 600),
        ("300_NEW_minus_V4", "D3_NEW_STRUCT", "V4_ALL", "dev", 300),
        ("300_NEW_minus_RANDOM", "D3_NEW_STRUCT", "D3_NEW_RANDOM", "dev", 300),
        ("300_held_NEW_minus_V4", "D3_NEW_STRUCT", "V4_ALL", "held", 300),
    ]
    for key, a, b, fam, bud in checks:
        m, ci = contrast(a, b, fam, bud)
        chk(f"contrast {key}", close(m, c[key]["mean"]) and close(ci[0], c[key]["ci95"][0], 2e-5),
            f"{m:+.6f}")

    h1 = mean("V4_ALL", "dev", 600) <= 0.15
    h2 = mean("D3_NEW_STRUCT", "dev", 600) >= 0.85 and c["600_NEW_minus_V4"]["mean"] >= 0.50
    h3 = mean("D3_EXIST_STRUCT", "dev", 600) <= 0.15
    h4 = c["600_NEW_minus_RANDOM"]["mean"] >= 0.05
    h5 = mean("D3_NEW_STRUCT", "held", 600) >= 0.60 and c["600_held_NEW_minus_V4"]["mean"] >= 0.40
    h6 = mean("D3_NEW_STRUCT", "dev", 300) >= 0.20 and c["300_NEW_minus_V4"]["mean"] >= 0.15
    for key, val in (("H1_floor", h1), ("H2_representation", h2), ("H3_necessity", h3),
                     ("H4_policy", h4), ("H5_transfer", h5), ("H6_low_budget", h6)):
        chk(f"gate {key} recomputes", val == res["hypotheses"][key])
    fp = sum(r["false_positives"] for r in rows)
    chk("false-positive total", fp == res["compute"]["false_positives"], str(fp))

    payload = {"schema": "cain42.rsi_ho14.verification.v1",
               "prereg_sha256": sha(PRE),
               "recomputed": {"dev600": {a: round(mean(a, "dev", 600), 6) for a in arms},
                              "held600": {a: round(mean(a, "held", 600), 6) for a in arms},
                              "dev300": {a: round(mean(a, "dev", 300), 6) for a in arms},
                              "contrasts": {k: round(c[k]["mean"], 6) for k in c},
                              "false_positives_total": fp},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO14_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
