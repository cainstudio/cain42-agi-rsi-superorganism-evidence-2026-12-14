#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-25. Zero CAIN imports; python3 -I."""
from __future__ import annotations
import hashlib, json, math, pathlib, statistics as st, subprocess, sys
PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO25_PREREGISTRATION.json"; RES = PKG / "RSI_HO25_RESULTS.json"; FAILS = []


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
    for p in ("PASSIVE", "JOINT", "PLUGIN", "TRUEK"):
        rs = [r for r in rows if r["policy"] == p]
        chk(f"{p} success", close(st.fmean(1 if r["ok"] else 0 for r in rs), res["success"][p]))
        chk(f"{p} cost", close(st.fmean(r["cost"] for r in rs), res["mean_cost"][p], 5e-3))
    seeds = sorted({r["seed"] for r in rows}); dg = []; dc = []
    for s in seeds:
        a = [r for r in rows if r["seed"] == s and r["policy"] == "JOINT"]
        p = [r for r in rows if r["seed"] == s and r["policy"] == "PASSIVE"]
        dg.append(st.fmean(1 if r["ok"] else 0 for r in a) - st.fmean(1 if r["ok"] else 0 for r in p))
        dc.append(st.fmean(r["cost"] for r in a) - st.fmean(r["cost"] for r in p))
    chk("paired gain", close(st.fmean(dg), res["paired"]["gain"], 1e-5), f"{st.fmean(dg):.4f}")
    chk("paired cost diff", close(st.fmean(dc), res["paired"]["cost_diff"], 1e-5), f"{st.fmean(dc):.4f}")
    h1 = res["success"]["JOINT"] >= 0.70
    h2 = res["mean_cost"]["JOINT"] <= 0.85 * res["mean_cost"]["PASSIVE"]
    h3 = res["success"]["JOINT"] >= res["success"]["TRUEK"] - 0.05
    h4 = res["success"]["JOINT"] >= res["success"]["PLUGIN"] - 0.02
    for k, val in (("H1_accuracy", h1), ("H2_cost", h2), ("H3_averaging", h3), ("H4_plugin", h4)):
        chk(f"gate {k} recomputes", val == res["hypotheses"][k])
    chk("query total", sum(r["steps"] for r in rows) == res["compute"]["queries"])
    payload = {"schema": "cain42.rsi_ho25.verification.v1", "prereg_sha256": sha(PRE),
               "recomputed": {"success": res["success"], "mean_cost": res["mean_cost"],
                              "gain": round(st.fmean(dg), 6), "cost_diff": round(st.fmean(dc), 6)},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO25_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
