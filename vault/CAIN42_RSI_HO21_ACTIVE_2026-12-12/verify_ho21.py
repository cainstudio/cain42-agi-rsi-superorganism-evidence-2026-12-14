#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-21. Zero CAIN imports; python3 -I."""
from __future__ import annotations
import hashlib, json, math, pathlib, statistics as st, subprocess, sys
PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO21_PREREGISTRATION.json"; RES = PKG / "RSI_HO21_RESULTS.json"; FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def close(a, b, t=1e-6): return abs(float(a) - float(b)) <= t


def main():
    pre = json.loads(PRE.read_text()); res = json.loads(RES.read_text()); rows = res["raw"]
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    chk("RFC3161 verifies stamped prereg", "Verification: OK" in v.stdout + v.stderr)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))
    chk("run count", len(rows) == res["compute"]["runs"], str(len(rows)))
    for m in ("PASSIVE", "RANDOM", "ACTIVE"):
        rs = [r for r in rows if r["mode"] == m]
        chk(f"{m} ok5", close(st.fmean(1 if r["ok5"] else 0 for r in rs), res["success"][m]["ok5"]))
        chk(f"{m} ok10", close(st.fmean(1 if r["ok10"] else 0 for r in rs), res["success"][m]["ok10"]))
        chk(f"{m} queries", close(st.fmean(r["used"] for r in rs), res["mean_queries"][m], 5e-3))
    seeds = sorted({r["seed"] for r in rows}); d5 = []; dq = []
    for s in seeds:
        a = [r for r in rows if r["seed"] == s and r["mode"] == "ACTIVE"]
        p = [r for r in rows if r["seed"] == s and r["mode"] == "PASSIVE"]
        d5.append(st.fmean(1 if r["ok5"] else 0 for r in a) - st.fmean(1 if r["ok5"] else 0 for r in p))
        dq.append(st.fmean(r["used"] for r in a) - st.fmean(r["used"] for r in p))
    chk("paired gain5", close(st.fmean(d5), res["paired"]["gain5"], 1e-5), f"{st.fmean(d5):.4f}")
    chk("paired query diff", close(st.fmean(dq), res["paired"]["query_diff"], 1e-5), f"{st.fmean(dq):.4f}")
    h1 = res["success"]["ACTIVE"]["ok5"] >= 0.95
    h2 = res["mean_queries"]["ACTIVE"] <= 0.75 * res["mean_queries"]["PASSIVE"]
    h3 = res["success"]["ACTIVE"]["ok10"] >= res["success"]["PASSIVE"]["ok10"] - 0.05
    h4 = res["mean_queries"]["ACTIVE"] <= 0.85 * res["mean_queries"]["RANDOM"]
    for k, val in (("H1_accuracy5", h1), ("H2_efficiency", h2),
                   ("H3_non_inferior10", h3), ("H4_vs_random", h4)):
        chk(f"gate {k} recomputes", val == res["hypotheses"][k])
    chk("query total", sum(r["used"] for r in rows) == res["compute"]["queries"])
    payload = {"schema": "cain42.rsi_ho21.verification.v1", "prereg_sha256": sha(PRE),
               "recomputed": {"success": res["success"], "mean_queries": res["mean_queries"],
                              "gain5": round(st.fmean(d5), 6), "query_diff": round(st.fmean(dq), 6)},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO21_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
