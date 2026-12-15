#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-18. Zero CAIN imports; python3 -I."""
from __future__ import annotations

import hashlib, json, math, pathlib, statistics as st, subprocess, sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO18_PREREGISTRATION.json"
RES = PKG / "RSI_HO18_RESULTS.json"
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

    for op in ("GEN1", "G2", "PROPOSED", "RANDOM"):
        chk(f"mean {op}", close(mean(op), res["means"][op]), f"{mean(op):.6f}")
    d = [r["PROPOSED"]["held"] - r["RANDOM"]["held"] for r in rows]
    m = st.fmean(d); se = st.stdev(d) / math.sqrt(len(d))
    chk("PROPOSED-RANDOM recomputes",
        close(m, res["contrasts"]["PROPOSED_minus_RANDOM"]["mean"]) and
        close(m - 2.131 * se, res["contrasts"]["PROPOSED_minus_RANDOM"]["ci95"][0], 2e-5),
        f"{m:+.6f}")
    h1 = mean("GEN1") <= 0.10 and mean("G2") <= 0.10
    h2 = res["contrasts"]["PROPOSED_minus_RANDOM"]["mean"] >= 0.25
    h3 = mean("PROPOSED") >= 0.40
    K = pre["K"]
    h4 = all(r["pool_sizes"]["PROPOSED"] == K and r["pool_sizes"]["RANDOM"] == K for r in rows)
    for key, val in (("H1_predecessors", h1), ("H2_generation", h2),
                     ("H3_capability", h3), ("H4_control", h4)):
        chk(f"gate {key} recomputes", val == res["hypotheses"][key])
    fp = sum(sum(r[o]["fp"] for o in ("GEN1", "G2", "PROPOSED", "RANDOM")) for r in rows)
    chk("false-positive total", fp == res["compute"]["false_positives"], str(fp))

    payload = {"schema": "cain42.rsi_ho18.verification.v1",
               "prereg_sha256": sha(PRE),
               "recomputed": {op: round(mean(op), 6) for op in ("GEN1", "G2", "PROPOSED", "RANDOM")},
               "contrast_PROPOSED_RANDOM": round(m, 6),
               "false_positives_total": fp,
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO18_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
