#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-16. Zero CAIN imports; python3 -I."""
from __future__ import annotations

import hashlib, json, math, pathlib, statistics as st, subprocess, sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO16_PREREGISTRATION.json"
RES = PKG / "RSI_HO16_RESULTS.json"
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
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 verifies stamped prereg", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))

    def mean(a, fam, b):
        return st.fmean(r["solve"] for r in rows
                        if r["arm"] == a and r["family"] == fam and r["budget"] == b)

    def contrast(a, b, fam, bud):
        by = {}
        for r in rows:
            if r["family"] == fam and r["budget"] == bud:
                by.setdefault(r["arm"], {})[r["seed"]] = r["solve"]
        d = [by[a][s] - by[b][s] for s in (dev if fam == "dev" else held)]
        m = st.fmean(d); se = st.stdev(d) / math.sqrt(len(d))
        return m, [m - 2.131 * se, m + 2.131 * se]

    for a in arms:
        chk(f"800 dev {a}", close(mean(a, "dev", 800), res["budget_800"]["dev"][a]))
        chk(f"800 held {a}", close(mean(a, "held", 800), res["budget_800"]["held"][a]))
        chk(f"400 dev {a}", close(mean(a, "dev", 400), res["budget_400"]["dev"][a]))
    checks = [
        ("800_GEN2_minus_GEN1", "GEN2", "GEN1", "dev", 800),
        ("800_GEN2_minus_RANDOM", "GEN2", "GEN2_RANDOM", "dev", 800),
        ("800_held_GEN2_minus_GEN1", "GEN2", "GEN1", "held", 800),
        ("400_GEN2_minus_GEN1", "GEN2", "GEN1", "dev", 400),
    ]
    c = res["contrasts"]
    for key, a, b, fam, bud in checks:
        m, ci = contrast(a, b, fam, bud)
        chk(f"contrast {key}", close(m, c[key]["mean"]) and close(ci[0], c[key]["ci95"][0], 2e-5),
            f"{m:+.6f}")

    h1 = mean("GEN1", "dev", 800) <= 0.05
    h2 = mean("GEN2", "dev", 800) >= 0.60 and c["800_GEN2_minus_GEN1"]["mean"] >= 0.40
    h3 = mean("GEN2", "held", 800) >= 0.50 and c["800_held_GEN2_minus_GEN1"]["mean"] >= 0.30
    h4 = mean("GEN2", "dev", 400) >= 0.20 and c["400_GEN2_minus_GEN1"]["mean"] >= 0.10
    h5 = c["800_GEN2_minus_RANDOM"]["mean"] >= 0.05
    for key, val in (("H1_floor", h1), ("H2_compounding", h2), ("H3_transfer", h3),
                     ("H4_low_budget", h4), ("H5_policy", h5)):
        chk(f"gate {key} recomputes", val == res["hypotheses"][key])
    fp = sum(r["false_positives"] for r in rows)
    chk("false-positive total", fp == res["compute"]["false_positives"], str(fp))
    chk("gen2 smaller than gen1", res["catalog"]["gen2"] < res["catalog"]["gen1"],
        f"{res['catalog']['gen2']} < {res['catalog']['gen1']}")

    payload = {"schema": "cain42.rsi_ho16.verification.v1",
               "prereg_sha256": sha(PRE),
               "recomputed": {"dev800": {a: round(mean(a, "dev", 800), 6) for a in arms},
                              "held800": {a: round(mean(a, "held", 800), 6) for a in arms},
                              "dev400": {a: round(mean(a, "dev", 400), 6) for a in arms},
                              "contrasts": {k: round(c[k]["mean"], 6) for k in c},
                              "false_positives_total": fp},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO16_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
