#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-17. Zero CAIN imports; python3 -I."""
from __future__ import annotations

import hashlib, json, math, pathlib, statistics as st, subprocess, sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO17_PREREGISTRATION.json"
RES = PKG / "RSI_HO17_RESULTS.json"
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
    rows = res["raw"]
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 verifies stamped prereg", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))
    chk("seed count", len(rows) == len(pre["seeds"]), str(len(rows)))

    def mean(op):
        return st.fmean(r[op]["held"] for r in rows)

    for op in ("GEN1", "GUIDED", "RANDOM", "FULL"):
        chk(f"mean {op}", close(mean(op), res["means"][op]), f"{mean(op):.6f}")

    def paired(a, b):
        d = [r[a]["held"] - r[b]["held"] for r in rows]
        m = st.fmean(d); se = st.stdev(d) / math.sqrt(len(d))
        return m, [m - 2.131 * se, m + 2.131 * se]

    m, ci = paired("GUIDED", "RANDOM")
    chk("GUIDED-RANDOM recomputes",
        close(m, res["contrasts"]["GUIDED_minus_RANDOM"]["mean"]) and
        close(ci[0], res["contrasts"]["GUIDED_minus_RANDOM"]["ci95"][0], 2e-5), f"{m:+.6f}")
    m, ci = paired("GUIDED", "GEN1")
    chk("GUIDED-GEN1 recomputes", close(m, res["contrasts"]["GUIDED_minus_GEN1"]["mean"]), f"{m:+.6f}")

    rec = st.fmean(r["guided_recovery"] for r in rows)
    chk("guided recovery recomputes", close(rec, res["guided_recovery_mean"]), f"{rec:.3f}")
    h1 = mean("GEN1") <= 0.05
    h2 = res["contrasts"]["GUIDED_minus_RANDOM"]["mean"] >= 0.30
    h3 = mean("GUIDED") >= 0.75
    K = pre["catalog"]["K"]
    h4 = mean("GUIDED") >= 0.80 * mean("FULL") and K <= 0.5 * pre["catalog"]["gen2"]
    h5 = rec >= 6.0
    for key, val in (("H1_predecessor", h1), ("H2_selection", h2), ("H3_capability", h3),
                     ("H4_efficiency", h4), ("H5_recovery", h5)):
        chk(f"gate {key} recomputes", val == res["hypotheses"][key])
    fp = sum(r["dev_fp"] + sum(r[o]["fp"] for o in ("GEN1", "GUIDED", "RANDOM", "FULL"))
             for r in rows)
    chk("false-positive total", fp == res["compute"]["false_positives"], str(fp))

    payload = {"schema": "cain42.rsi_ho17.verification.v1",
               "prereg_sha256": sha(PRE),
               "recomputed": {op: round(mean(op), 6) for op in ("GEN1", "GUIDED", "RANDOM", "FULL")},
               "contrasts": {k: round(v["mean"], 6) for k, v in res["contrasts"].items()},
               "guided_recovery": round(rec, 4),
               "false_positives_total": fp,
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO17_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
