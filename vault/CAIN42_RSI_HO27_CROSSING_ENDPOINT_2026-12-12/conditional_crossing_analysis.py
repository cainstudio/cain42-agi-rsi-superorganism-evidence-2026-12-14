#!/usr/bin/env python3
"""POST-HOC addendum for RSI-HO-27: conditional crossing on the informative subset.

Most tasks (28/48) are already below the 1% threshold at k=0, so the median
crossing is 0 for every arm and the unconditioned ratio is dominated by tasks
that need no repair. This recomputes the comparison on the 20 tasks whose
initial over-report exceeds 1%.

Exploratory, deterministic, reads only the published results file.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import statistics as st
import sys

P = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO27_CROSSING_ENDPOINT_2026-12-12")


def main():
    d = json.loads((P / "RSI_HO27_RESULTS.json").read_text())
    rows = d["raw_rows"]
    by = {}
    for r in rows:
        by.setdefault((r["seed"], r["k_i"]), {})[r["kind"]] = r
    info = [t for t, v in by.items() if v["FIXED"]["curve"][0] > d.get("threshold", 0.01)]
    out = {"schema": "cain42.rsi_ho27.addendum.conditional_crossing.v1",
           "class": "POST-HOC exploratory",
           "note": "unconditioned median is 0 for all arms because 28/48 tasks start below threshold",
           "tasks_total": len(by), "tasks_informative": len(info), "arms": {}}
    for kind in d["summary"]:
        xs = [by[t][kind]["crossing"] for t in info]
        reached = [x for x in xs if x <= 12]
        curve = [round(st.fmean(by[t][kind]["curve"][k] for t in info), 4) for k in range(13)]
        out["arms"][kind] = {"mean_crossing": round(st.fmean(xs), 4),
                             "median_crossing": st.median(xs),
                             "reached": len(reached), "n": len(xs),
                             "curve": curve}
    b = out["arms"]["UNION_BALANCED"]["mean_crossing"]
    m = out["arms"]["UNION_MAXDIST"]["mean_crossing"]
    f = out["arms"]["FIXED"]["mean_crossing"]
    out["ratios"] = {"balanced_over_maxdist": round(b / m, 4),
                     "balanced_over_fixed": round(b / f, 4),
                     "maxdist_over_fixed": round(m / f, 4)}
    out["code_sha256"] = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    (P / "RSI_HO27_ADDENDUM_CONDITIONAL.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "arms"}, indent=1))
    for k, v in out["arms"].items():
        print(f"  {k:15s} mean={v['mean_crossing']} median={v['median_crossing']} "
              f"reached={v['reached']}/{v['n']}")


if __name__ == "__main__":
    main()
