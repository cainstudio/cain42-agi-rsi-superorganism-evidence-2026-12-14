#!/usr/bin/env python3
"""Recompute the battery/truth overlap table for the HO-58/59 leakage audit.

This script imports CAIN (it is an audit tool, not a zero-import verifier) and writes
`overlap_measurements.json` next to itself.  It documents, for each study:

  * the battery inputs recorded in the sealed/pre-commit artefacts;
  * the family short space that `_ctx` puts into every task truth set;
  * how many battery inputs are therefore guaranteed to be in the truth set.

Run: python3 recompute_overlap.py
"""
import json
import pathlib
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))

from cain.ho10_power import phase_ho55_fresh_transfer as h55  # noqa: E402

A = {tuple(x) for x in h55.FAM["A"]["short"]()}
B = {tuple(x) for x in h55.FAM["B"]["short"]()}
out = {"schema": "cain42.rsi.leakage_audit.v1",
       "short_space": {"A": len(A), "B": len(B), "A_intersect_B": len(A & B)},
       "studies": {}}

# HO-58: B-derived batteries scored on A truth
r58 = json.loads((REPO / "CAIN42_RSI_HO58_LENGTH_FALSIFICATION_2026-12-13"
                  / "RSI_HO58_RESULTS.json").read_text())
for name, arr in r58.get("carried", {}).items():
    s = {tuple(x) for x in arr}
    out["studies"].setdefault("HO-58", {})[name] = {
        "size": len(s), "in_A_short_space": len(s & A),
        "fraction": round(len(s & A) / len(s), 4) if s else 0.0}
out["studies"]["HO-58"]["CARRY_ALLSHORT"] = {
    "size": len(B), "in_A_short_space": len(B & A),
    "fraction": round(len(B & A) / len(B), 4)}

# HO-59A: static short = all family short inputs
for fam in ("A", "B"):
    sp = A if fam == "A" else B
    out["studies"].setdefault("HO-59A", {})[fam] = {
        "battery": "STATIC_SHORT = all short", "size": len(sp),
        "in_truth": len(sp), "fraction": 1.0}

# HO-59B: 86 short sampled from A's 155; 86 long from fresh ground
pre59b = json.loads((REPO / "CAIN42_RSI_HO59_STATIC_SHORT_2026-12-13"
                     / "RSI_HO59_PREREGISTRATION.json").read_text())
sb = {tuple(x) for x in pre59b["static_batteries"]["short"]}
lb = {tuple(x) for x in pre59b["static_batteries"]["long"]}
out["studies"]["HO-59B"] = {
    "SHORT": {"size": len(sb), "in_A_short_space": len(sb & A),
              "fraction": round(len(sb & A) / len(sb), 4)},
    "LONG": {"size": len(lb), "in_A_short_space": len(lb & A),
             "fraction": round(len(lb & A) / len(lb), 4)},
    "note": "A short space is in every task truth set; long inputs are not."}

(HERE / "overlap_measurements.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
