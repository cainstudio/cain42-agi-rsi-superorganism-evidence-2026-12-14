#!/usr/bin/env python3
"""Consistency verifier for the HO-24 pilot record. Zero CAIN imports."""
from __future__ import annotations
import hashlib, json, pathlib, statistics as st, sys
PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
RES = PKG / "RSI_HO24_PILOT_RESULTS.json"; FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def main():
    d = json.loads(RES.read_text()); rows = d["rows"]
    chk("row count", len(rows) == 144, str(len(rows)))
    for k in (1, 2, 3):
        for pol in ("PASSIVE", "UNKNOWN", "ORACLE"):
            rs = [r for r in rows if r["k_true"] == k and r["policy"] == pol]
            s = d["summary"][f"k{k}_{pol}"]
            chk(f"success k{k} {pol}", abs(st.fmean(1 if r["ok"] else 0 for r in rs) - s["success"]) <= 1e-3)
            chk(f"cost k{k} {pol}", abs(st.fmean(r["cost"] for r in rs) - s["cost"]) <= 1e-2)
    chk("verdict is inconclusive", d["verdict"] == "INCONCLUSIVE_PILOT")
    payload = {"schema": "cain42.rsi_ho24.pilot.verification.v1",
               "record_sha256": hashlib.sha256(RES.read_bytes()).hexdigest(),
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO24_PILOT_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
