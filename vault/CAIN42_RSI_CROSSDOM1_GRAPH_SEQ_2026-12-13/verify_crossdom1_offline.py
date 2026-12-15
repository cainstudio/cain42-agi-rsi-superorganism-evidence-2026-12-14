#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-CROSS-DOM-1 (sequence + graph primitive selection).

Recomputes per-arm/per-type solve, mean ops, routing counts, flags and verdict from raw
rows; checks the prereg hash, code hashes, held-seed coverage, the dev-calibrated H3
threshold and the no-external-replication claim. Exit 0 = VERIFIED.
"""
import hashlib
import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("ALL12", "NO_GRAPH", "NO_SEQ", "ALL10", "ALWAYS")
KINDS = ("S1", "G1", "D3", "D2")


def fail(m):
    print("FAIL:", m)
    print("CROSSDOM1 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "CROSSDOM1_RESULTS.json").read_text())
    pre = json.loads((HERE / "CROSSDOM1_PREREGISTRATION.json").read_text())
    pb = (HERE / "CROSSDOM1_PREREGISTRATION.json").read_bytes()
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if res["external_replications"] != 0:
        return fail("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return fail(f"code hash {f}")
    seeds = res["held_seeds"]
    if len(seeds) != 12 or len(set(seeds)) != 12:
        return fail("held seeds")

    by = {}
    for r in res["raw_rows"]:
        by.setdefault(r["arm"], []).append(r)
    if set(by) != set(ARMS):
        return fail("arms")
    for a in ARMS:
        if len(by[a]) != 12 * 8:
            return fail(f"rows {a}")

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
    for a in ARMS:
        s = res["stats"][a]
        for k in KINDS:
            if abs(s[k] - stats[a][k]) > 1e-12:
                return fail(f"stat {a}.{k}")
        if abs(s["ops"] - stats[a]["ops"]) > 1e-9:
            return fail(f"ops {a}")
        if s["used"] != stats[a]["used"]:
            return fail(f"used {a}")

    thr = pre["dev_calibration"]["H3_threshold"]
    F = {
        "H1": all(stats["ALL12"][k] >= 0.95 for k in KINDS),
        "H2": stats["NO_GRAPH"]["G1"] <= 0.05 and stats["NO_SEQ"]["S1"] <= 0.05,
        "H3": stats["ALL12"]["ops"] <= (1 - thr) * stats["ALWAYS"]["ops"],
        "H4": stats["ALL12"]["ops"] <= 1.50 * stats["ALL10"]["ops"],
        "H5": (stats["ALL12"]["used"]["SEQ"] / 24.0 >= 0.90
               and stats["ALL12"]["used"]["GRAPH"] / 24.0 >= 0.90),
    }
    verdict = ("CROSS_DOMAIN_SELECTION_SUPPORTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H2"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")

    print("stats", {a: {k: round(stats[a][k], 3) for k in KINDS} |
                    {"ops": round(stats[a]["ops"], 1), "used": stats[a]["used"]}
                    for a in ARMS})
    print("threshold", thr, "flags", F, "verdict", verdict)
    print("CROSSDOM1 VERIFIED")
    return 0


sys.exit(main())
