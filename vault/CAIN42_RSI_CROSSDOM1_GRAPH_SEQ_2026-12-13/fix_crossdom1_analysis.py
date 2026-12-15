#!/usr/bin/env python3
"""Correct the CROSS-DOM-1 routing-count analysis.

The raw rows are unchanged. The original summarizer counted `used` by comparing it to the
task kind (`S1`/`G1`) instead of the primitive label (`SEQ`/`GRAPH`), so both counts were 0.
This recomputes the stats/flags/verdict from the same raw rows; only the analysis is fixed.
"""
import json, pathlib, statistics as st
HERE = pathlib.Path(__file__).resolve().parent
res = json.loads((HERE / "CROSSDOM1_RESULTS.json").read_text())
pre = json.loads((HERE / "CROSSDOM1_PREREGISTRATION.json").read_text())
ARMS = ("ALL12", "NO_GRAPH", "NO_SEQ", "ALL10", "ALWAYS")
KINDS = ("S1", "G1", "D3", "D2")
by = {a: [] for a in ARMS}
for r in res["raw_rows"]:
    by[r["arm"]].append(r)
stats = {}
for a in ARMS:
    d = {k: st.fmean([r["solve"] for r in by[a] if r["kind"] == k]) for k in KINDS}
    d["ops"] = st.fmean(r["ops"] for r in by[a])
    d["fp"] = sum(r["fp"] for r in by[a])
    d["used"] = {
        "SEQ": sum(1 for r in by[a] if r["kind"] == "S1" and r["used"] == "SEQ"),
        "GRAPH": sum(1 for r in by[a] if r["kind"] == "G1" and r["used"] == "GRAPH"),
    }
    stats[a] = d
thr = pre["dev_calibration"]["H3_threshold"]
F = {
    "H1": all(stats["ALL12"][k] >= 0.95 for k in KINDS),
    "H2": stats["NO_GRAPH"]["G1"] <= 0.05 and stats["NO_SEQ"]["S1"] <= 0.05,
    "H3": stats["ALL12"]["ops"] <= (1 - thr) * stats["ALWAYS"]["ops"],
    "H4": stats["ALL12"]["ops"] <= 1.50 * stats["ALL10"]["ops"],
    "H5": stats["ALL12"]["used"]["SEQ"] / 24.0 >= 0.90
          and stats["ALL12"]["used"]["GRAPH"] / 24.0 >= 0.90,
}
v = ("CROSS_DOMAIN_SELECTION_SUPPORTED" if all(F.values()) else
     "PARTIAL" if (F["H1"] and F["H2"]) else "NOT_SUPPORTED")
old = {"flags": res["flags"], "verdict": res["verdict"]}
res["analysis_correction"] = {
    "issue": "routing counter compared used to kind (S1/G1) instead of primitive (SEQ/GRAPH)",
    "old": old, "new_flags": F, "new_verdict": v,
    "raw_rows_unchanged": True,
}
res["stats"] = stats; res["flags"] = F; res["verdict"] = v
(HERE / "CROSSDOM1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps({"old": old, "new": {"flags": F, "verdict": v},
                  "used": stats["ALL12"]["used"]}, indent=1))
