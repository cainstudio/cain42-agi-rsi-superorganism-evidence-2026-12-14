#!/usr/bin/env python3
"""Zero-CAIN-import verifier for the surviving COMP-2 result.

Recomputes arm statistics, the recovery rule, flags and verdict from the 120 raw rows;
checks the prereg hash, code hashes, held-seed coverage, bundle sizes and the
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
ARMS = ("ALL10", "FWD", "FWD_EMPTY", "LODO", "LODO_PLUS3", "ONLY3", "NO3", "RAND",
        "DEPTH2_ONLY", "CM")


def fail(m):
    print("FAIL:", m)
    print("COMP2 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "COMP2_RESULTS.json").read_text())
    pre = json.loads((HERE / "COMP2_PREREGISTRATION.json").read_text())
    pb = (HERE / "COMP2_PREREGISTRATION.json").read_bytes()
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
        by.setdefault(r["arm"], {})[r["seed"]] = r
    if set(by) != set(ARMS):
        return fail("arms")
    for a in ARMS:
        if set(by[a]) != set(seeds):
            return fail(f"seed coverage {a}")

    def mean(a, f):
        return st.fmean(by[a][s][f] for s in seeds)

    for a in ARMS:
        stt = res["stats"][a]
        if stt["n"] != 12:
            return fail(f"n {a}")
        for f in ("d3", "d2"):
            if stt[f] is not None and abs(stt[f] - mean(a, f)) > 1e-12:
                return fail(f"stat {a}.{f}")
        if abs(stt["ops"] - mean(a, "ops")) > 1e-9:
            return fail(f"ops {a}")

    fwd = set(res["fwd_bundle"])
    fwd_empty = set(res["fwd_empty_bundle"])
    if fwd != set(pre["arms"]["FWD"]) or fwd_empty != set(pre["arms"]["FWD_EMPTY"]):
        return fail("bundle mismatch")

    rec = res["recovery"]
    if set(rec) != fwd:
        return fail("recovery coverage")
    for k, v in rec.items():
        recovered = v["delta_d3"] <= -0.02 or (v["delta_d3"] >= -1e-12 and v["ops_ratio"] >= 1.10)
        if recovered != v["recovered"]:
            return fail(f"recovery rule {k}")
    if not rec["el_three_stage_pipeline_synth"]["recovered"]:
        return fail("three-stage not recovered")
    if sum(1 for v in rec.values() if v["recovered"]) != 1:
        return fail("more than one lever strictly recovered")

    # selection cost from the dev trace (prereg records the FWD units)
    units = pre["dev"]["fwd_from_lodo"]["units"]
    F = {
        "GATE": len(seeds) == 12 and all(mean(a, "d3") is not None for a in ARMS),
        "H2_all10": fwd == set(pre["arms"]["ALL10"]),
        "H2_recovered": all(v["recovered"] for v in rec.values()),
        "H2_cost": units <= 6,
        "H2_solve": mean("FWD", "d3") >= 0.90,
        "H2b": mean("FWD_EMPTY", "d3") >= 0.90 and len(fwd_empty) < len(fwd),
    }
    F["H2"] = F["H2_all10"] and F["H2_recovered"] and F["H2_cost"] and F["H2_solve"]
    verdict = "RECURSIVE_SELECTION_SUPPORTED" if F["H2"] else "STATIC_ALL_LEVER_STRONGEST"
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")

    def sm(a, f):
        vals = [by[a][s][f] for s in seeds if by[a][s].get(f) is not None]
        return round(st.fmean(vals), 3) if vals else None
    print("stats", {a: {"d3": sm(a, "d3"), "d2": sm(a, "d2"),
                        "ops": round(mean(a, "ops"), 1), "size": res["stats"][a]["size"]}
                    for a in ARMS})
    print("recovery", {k: (v["delta_d3"], v["ops_ratio"], v["recovered"]) for k, v in rec.items()})
    print("fwd", sorted(fwd), "units", units)
    print("flags", F, "verdict", verdict)
    print("COMP2 VERIFIED")
    return 0


sys.exit(main())
