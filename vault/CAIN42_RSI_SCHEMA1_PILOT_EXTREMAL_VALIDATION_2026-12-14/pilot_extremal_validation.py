#!/usr/bin/env python3
"""UNSEALED PILOT — not a confirmatory result.

H4 of RSI-SCHEMA-1 failed because the fixed validation probes [-40],[-5] do not reach the
region where the wrong schema (guard:3) and the truth (count>c) disagree (max|x| > c). This
pilot tests the diagnosis on dev seeds: replace the fixed list with extremal probes [64,-64,...].

It does not modify the frozen module on disk; it overrides the module-global VALIDATION at
runtime. Dev seeds only (99741-99744). Reported as feasibility evidence for RSI-SCHEMA-2.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import schema_critic as S  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "rs", REPO / "CAIN42_RSI_SCHEMA1_PARAMETER_INVENTION_2026-12-14" / "run_schema1.py")
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)

DEV = (99741, 99742, 99743, 99744)
PARAMS = (17, 41, 60)
VARIANTS = (("FIXED", [-40, -5, 5, 40, 80]), ("EXTREMAL", [64, -64, 40, -40, 5]))


def main():
    orig = S.VALIDATION
    out = {"label": "UNSEALED PILOT - exploratory only", "n_per_cell": len(DEV) * 24,
           "variants": {}}
    try:
        for label, val in VARIANTS:
            S.VALIDATION = list(val)
            cells = {}
            for c in PARAMS:
                rows = []
                for s in DEV:
                    for i in range(24):
                        t = rs.build_count(s * 100 + i, c)
                        rows.append({"SCHEMA": S.evaluate(t, policy="SCHEMA", seed=s),
                                     "WRONG": S.evaluate(t, policy="SCHEMA_GUARD", seed=s)})
                cells[str(c)] = {
                    "SCHEMA": {"solve": round(st.fmean(r["SCHEMA"]["correct"] for r in rows), 4),
                               "false": round(st.fmean(r["SCHEMA"]["false_commit"] for r in rows), 4)},
                    "WRONG": {"solve": round(st.fmean(r["WRONG"]["correct"] for r in rows), 4),
                              "false": round(st.fmean(r["WRONG"]["false_commit"] for r in rows), 4),
                              "abstain": round(st.fmean(r["WRONG"]["abstained"] for r in rows), 4)}}
            out["variants"][label] = cells
    finally:
        S.VALIDATION = orig
    (OUT / "PILOT_RESULTS.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
