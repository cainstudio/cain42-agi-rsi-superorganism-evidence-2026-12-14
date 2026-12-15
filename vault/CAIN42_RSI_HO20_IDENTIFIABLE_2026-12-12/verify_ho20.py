#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-20. Zero CAIN imports; python3 -I."""
from __future__ import annotations
import hashlib, json, math, pathlib, statistics as st, subprocess, sys
PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO20_PREREGISTRATION.json"; RES = PKG / "RSI_HO20_RESULTS.json"; FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def close(a, b, t=1e-5): return abs(float(a) - float(b)) <= t


def main():
    pre = json.loads(PRE.read_text()); res = json.loads(RES.read_text()); rows = res["raw"]
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    chk("RFC3161 verifies stamped prereg", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))
    chk("seed count", len(rows) == len(pre["seeds"]), str(len(rows)))
    def mean(op): return st.fmean(r[op]["held"] for r in rows)
    for op in ("SINGLE", "UNIQUE", "FREQ", "RANDOM", "FULL"):
        chk(f"mean {op}", close(mean(op), res["means"][op]), f"{mean(op):.6f}")
    d = [r["UNIQUE"]["held"] - r["RANDOM"]["held"] for r in rows]
    m = st.fmean(d); se = st.stdev(d) / math.sqrt(len(d))
    chk("UNIQUE-RANDOM recomputes", close(m, res["contrasts"]["UNIQUE_minus_RANDOM"]["mean"]) and
        close(m - 2.131 * se, res["contrasts"]["UNIQUE_minus_RANDOM"]["ci95"][0], 2e-5), f"{m:+.6f}")
    rec = st.fmean(r["unique_recovery"] for r in rows); frec = st.fmean(r["freq_recovery"] for r in rows)
    chk("unique recovery recomputes", close(rec, res["unique_recovery"]), f"{rec:.3f}")
    chk("freq recovery recomputes", close(frec, res["freq_recovery"]), f"{frec:.3f}")
    h1 = all(r["unique_recovery"] == pre["K"] for r in rows)
    h2 = rec >= 6.0
    h3 = res["contrasts"]["UNIQUE_minus_RANDOM"]["mean"] >= 0.30
    h4 = mean("UNIQUE") >= 0.50
    h5 = frec >= 5.0
    for k, val in (("H1_separability", h1), ("H2_recovery", h2), ("H3_transfer", h3),
                   ("H4_capability", h4), ("H5_frequency", h5)):
        chk(f"gate {k} recomputes", val == res["hypotheses"][k])
    fp = sum(sum(r[o]["fp"] for o in ("SINGLE", "UNIQUE", "FREQ", "RANDOM", "FULL")) for r in rows)
    chk("false-positive total", fp == res["compute"]["false_positives"], str(fp))
    payload = {"schema": "cain42.rsi_ho20.verification.v1", "prereg_sha256": sha(PRE),
               "recomputed": {op: round(mean(op), 6) for op in ("SINGLE", "UNIQUE", "FREQ", "RANDOM", "FULL")},
               "unique_recovery": round(rec, 4), "freq_recovery": round(frec, 4),
               "false_positives_total": fp, "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO20_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
