#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-COMP-3 (compute/composition-aware selection).

Recomputes arm statistics, flags and verdict from raw rows; checks the prereg hash, code
hashes, held-seed coverage, dev bundle identity and the no-external-replication claim.
Exit 0 = VERIFIED.
"""
import hashlib
import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("ALL10", "FWD_SOLVE", "FWD_SINGLE", "FWD_PAIR", "LODO_COST", "ONLY3", "NO_BEAM",
        "RAND", "CM")
SOLVE_TOL = 0.02


def fail(m):
    print("FAIL:", m)
    print("COMP3 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "COMP3_RESULTS.json").read_text())
    pre = json.loads((HERE / "COMP3_PREREGISTRATION.json").read_text())
    pb = (HERE / "COMP3_PREREGISTRATION.json").read_bytes()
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
    if len(seeds) != 16 or len(set(seeds)) != 16:
        return fail("held seeds")

    by = {}
    for r in res["raw_rows"]:
        by.setdefault(r["arm"], []).append(r)
    if set(by) != set(ARMS):
        return fail("arms")
    for a in ARMS:
        if a == "CM":
            if len(by[a]) != 7:
                return fail("CM rows")
        elif len(by[a]) != 7 * 16:
            return fail(f"rows {a}")

    def mean(a, f):
        if f in ("d3", "d2"):
            vals = [r[f] for r in by[a] if r["task"].startswith(f) and r.get(f) is not None]
        else:
            vals = [r[f] for r in by[a] if r.get(f) is not None]
        return st.fmean(vals) if vals else None

    stats = {a: {"d3": mean(a, "d3"), "d2": mean(a, "d2"),
                 "ops": mean(a, "ops"), "size": max(r["size"] for r in by[a])}
             for a in ARMS}
    for a in ARMS:
        if a == "CM":
            continue
        s = res["stats"][a]
        for f in ("d3", "d2", "ops"):
            if s[f] is not None and abs(s[f] - stats[a][f]) > 1e-9:
                return fail(f"stat {a}.{f}")
        if s["size"] != stats[a]["size"]:
            return fail(f"size {a}")

    fwd_solve = set(res["arms"]["FWD_SOLVE"])
    fwd_single = set(res["arms"]["FWD_SINGLE"])
    fwd_pair = set(res["arms"]["FWD_PAIR"])
    lodo_cost = set(res["arms"]["LODO_COST"])
    if fwd_pair != lodo_cost:
        return fail("FWD_PAIR != LODO_COST (dev expectation)")
    if len(fwd_pair) >= 10:
        return fail("FWD_PAIR not a proper subset")

    F = {
        "H1": (stats["FWD_PAIR"]["d3"] >= stats["ALL10"]["d3"] - SOLVE_TOL
               and stats["FWD_PAIR"]["d2"] >= stats["ALL10"]["d2"] - SOLVE_TOL),
        "H2": stats["FWD_PAIR"]["ops"] <= 0.95 * stats["FWD_SOLVE"]["ops"],
        "H3": stats["FWD_PAIR"]["ops"] <= 1.02 * stats["ALL10"]["ops"],
        "H4": len(fwd_pair) < 10,
        "H5": stats["FWD_PAIR"]["d2"] > stats["FWD_SINGLE"]["d2"],
    }
    verdict = ("COMPOSITION_AWARE_COMPUTE_SELECTION_SUPPORTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H2"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")
    if res["dev_selection"]["fwd_single"] != sorted(fwd_single) or \
            res["dev_selection"]["fwd_pair"] != sorted(fwd_pair):
        return fail("dev bundle recording")
    if res["dev_selection"]["single_steps"][-1]["solve"]["d2"] != 0.0:
        return fail("single-lever dev trap not reproduced")
    if res["dev_selection"]["pair_steps"][-1]["solve"]["d2"] == 0.0:
        return fail("pair fallback did not recover d2")

    print("stats", {a: {"d3": round(stats[a]["d3"], 3) if stats[a]["d3"] is not None else None,
                        "d2": round(stats[a]["d2"], 3) if stats[a]["d2"] is not None else None,
                        "ops": round(stats[a]["ops"], 1), "size": stats[a]["size"]}
                    for a in ARMS})
    print("bundles FWD_SOLVE", sorted(fwd_solve), "FWD_SINGLE", sorted(fwd_single),
          "FWD_PAIR", sorted(fwd_pair))
    print("flags", F, "verdict", verdict)
    print("COMP3 VERIFIED")
    return 0


sys.exit(main())
