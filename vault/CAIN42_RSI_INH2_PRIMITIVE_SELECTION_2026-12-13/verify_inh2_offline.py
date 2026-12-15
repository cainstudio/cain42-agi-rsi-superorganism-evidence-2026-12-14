#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-INH-2 (primitive inheritance into selection).

Recomputes per-arm/per-type solve, mean ops, flags and verdict from raw rows; checks the
prereg hash, code hashes, held-seed coverage, arm bundles and the no-external-replication
claim. Exit 0 = VERIFIED.
"""
import hashlib
import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("ALL11", "SELECTED", "ALL10", "SELECTED_NO_PRIM", "ONLY_PRIM")
KINDS = ("L", "D3", "D2")
SOLVE_TOL = 0.02


def fail(m):
    print("FAIL:", m)
    print("INH2 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "INH2_RESULTS.json").read_text())
    pre = json.loads((HERE / "INH2_PREREGISTRATION.json").read_text())
    pb = (HERE / "INH2_PREREGISTRATION.json").read_bytes()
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
        d = {}
        for k in KINDS:
            vals = [r["solve"] for r in by[a] if r["kind"] == k]
            d[k] = st.fmean(vals) if vals else None
        d["ops"] = st.fmean(r["ops"] for r in by[a])
        d["fp"] = sum(r["fp"] for r in by[a])
        stats[a] = d
    for a in ARMS:
        s = res["stats"][a]
        for k in KINDS:
            if abs(s[k] - stats[a][k]) > 1e-12:
                return fail(f"stat {a}.{k}")
        if abs(s["ops"] - stats[a]["ops"]) > 1e-9:
            return fail(f"ops {a}")

    sel = res["arms"]["SELECTED"]
    F = {
        "H1": all(stats["SELECTED"][k] >= 0.95 for k in KINDS),
        "H2": bool(sel["prim"]),
        "H3": stats["SELECTED"]["ops"] <= 0.95 * stats["ALL11"]["ops"],
        "H4": stats["ALL10"]["L"] <= 0.05,
        "H5": (stats["SELECTED"]["D3"] >= stats["ALL11"]["D3"] - SOLVE_TOL
               and stats["SELECTED"]["D2"] >= stats["ALL11"]["D2"] - SOLVE_TOL),
    }
    verdict = ("PRIMITIVE_INHERITED_AND_SELECTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H2"] and F["H4"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")
    if res["selection"] != pre["selection"]:
        return fail("selection recording")
    if res["arms"] != pre["arms"]:
        return fail("arms recording")

    print("stats", {a: {k: (round(stats[a][k], 3) if stats[a][k] is not None else None)
                        for k in KINDS} | {"ops": round(stats[a]["ops"], 1),
                                           "size": res["stats"][a]["size"]}
                    for a in ARMS})
    print("selected", res["selection"]["bundle"], "prim", res["selection"]["prim"])
    print("flags", F, "verdict", verdict)
    print("INH2 VERIFIED")
    return 0


sys.exit(main())
