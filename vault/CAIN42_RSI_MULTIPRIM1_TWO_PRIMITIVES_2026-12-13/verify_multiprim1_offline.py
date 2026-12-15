#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-MULTIPRIM-1 (two invented primitives).

Recomputes per-arm/per-type solve, mean ops, primitive routing counts, flags and verdict
from raw rows; checks the prereg hash, code hashes, held-seed coverage and the
no-external-replication claim. Exit 0 = VERIFIED.
"""
import hashlib
import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("ALL12", "NO_P2", "NO_P1", "ALL10", "ALWAYS")
KINDS = ("P1", "P2", "D3", "D2")


def fail(m):
    print("FAIL:", m)
    print("MULTIPRIM1 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "MULTIPRIM1_RESULTS.json").read_text())
    pre = json.loads((HERE / "MULTIPRIM1_PREREGISTRATION.json").read_text())
    pb = (HERE / "MULTIPRIM1_PREREGISTRATION.json").read_bytes()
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
        d["used"] = {k: sum(1 for r in by[a] if r["kind"] == k and r["used"] == k)
                     for k in ("P1", "P2")}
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

    F = {
        "H1": all((stats["ALL12"][k] or 0) >= 0.95 for k in KINDS),
        "H2": (stats["NO_P2"]["P2"] or 0) <= 0.05 and (stats["NO_P1"]["P1"] or 0) <= 0.05,
        "H3": stats["ALL12"]["ops"] <= 0.80 * stats["ALWAYS"]["ops"],
        "H4": stats["ALL12"]["ops"] <= 1.50 * stats["ALL10"]["ops"],
        "H5": ((stats["ALL12"]["used"]["P1"] / 24.0) >= 0.90
               and (stats["ALL12"]["used"]["P2"] / 24.0) >= 0.90),
    }
    verdict = ("MULTI_PRIMITIVE_COMPOSITION_SUPPORTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H2"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")

    print("stats", {a: {k: (round(stats[a][k], 3) if stats[a][k] is not None else None)
                        for k in KINDS} | {"ops": round(stats[a]["ops"], 1),
                                           "used": stats[a]["used"]}
                    for a in ARMS})
    print("flags", F, "verdict", verdict)
    print("MULTIPRIM1 VERIFIED")
    return 0


sys.exit(main())
