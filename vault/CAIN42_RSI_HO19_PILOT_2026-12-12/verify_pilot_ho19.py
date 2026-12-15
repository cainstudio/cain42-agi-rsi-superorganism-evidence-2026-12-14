#!/usr/bin/env python3
"""Standalone consistency verifier for the RSI-HO-19 pilot record.
Zero CAIN imports; python3 -I. No timestamp: this is an exploratory pilot."""
from __future__ import annotations

import hashlib, json, pathlib, statistics as st, sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
RES = PKG / "RSI_HO19_PILOT_RESULTS.json"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok:
        FAILS.append(n)


def main():
    d = json.loads(RES.read_text())
    rows = d["rows"]
    chk("expected row count", len(rows) == 16, str(len(rows)))
    for r in rows:
        chk(f"recovery matches sets {r['vocab']} {r['seed']}",
            r["recovery"] == len(set(r["discovered"]) & set(r["latent"])))
        top = [a for a, _ in sorted(r["winner_counts"].items(),
                                   key=lambda kv: (-kv[1], kv[0]))[:6]]
        chk(f"discovery rule {r['vocab']} {r['seed']}", top == r["discovered"])
    for name in ("A_hash", "B_diverse"):
        vals = [r["recovery"] for r in rows if r["vocab"] == name]
        s = d["summary"][name]
        chk(f"summary mean {name}", abs(st.fmean(vals) - s["mean_recovery"]) <= 1e-9)
        chk(f"summary min/max {name}", min(vals) == s["min"] and max(vals) == s["max"])
    payload = {"schema": "cain42.rsi_ho19.pilot.verification.v1",
               "record_sha256": hashlib.sha256(RES.read_bytes()).hexdigest(),
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO19_PILOT_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
