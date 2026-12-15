#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-COMP-1.

Recomputes arm means, paired contrasts, the compute ratio, flags and verdict from the raw
rows; checks the prereg hash, code hashes, seed coverage, the dev bundle identity, the
forward-step diagnostic and the no-external-replication claim. Exit 0 = VERIFIED.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("ALL10", "LODO", "FWD", "RAND", "CM")


def fail(m):
    print("FAIL:", m)
    print("COMP1 VERIFY FAILED")
    return 1


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    res = json.loads((HERE / "COMP1_RESULTS.json").read_text())
    pre = json.loads((HERE / "COMP1_PREREGISTRATION.json").read_text())
    pb = (HERE / "COMP1_PREREGISTRATION.json").read_bytes()
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if res["external_replications"] != 0:
        return fail("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return fail(f"code hash {f}")

    seeds = pre["confirm"]["seeds"]
    if len(seeds) != 24:
        return fail("seed count")
    by = {}
    for r in res["raw_rows"]:
        by.setdefault(r["arm"], {})[r["seed"]] = r
    if set(by) != set(ARMS):
        return fail("arms")
    for a in ARMS:
        if set(by[a]) != set(seeds):
            return fail(f"seed coverage {a}")
    g = lambda a: [by[a][s]["solve"] for s in seeds]
    means = {a: st.fmean(g(a)) for a in ARMS}
    ops = {a: st.fmean(by[a][s]["ops"] for s in seeds) for a in ARMS}
    fp = {a: sum(by[a][s]["fp"] for s in seeds) for a in ARMS}

    def pair(a1, a2):
        b = c = 0
        for x, y in zip(g(a1), g(a2)):
            if x > y:
                b += 1
            elif x < y:
                c += 1
        return {"b": b, "c": c, "p": sp(b, c)}

    p_lodo = pair("FWD", "LODO")
    p_rand = pair("FWD", "RAND")
    p_all = pair("FWD", "ALL10")
    p_cm = pair("FWD", "CM")
    ratio = ops["FWD"] / ops["ALL10"]
    F = {"H1": p_lodo["p"] < 0.05, "H2": means["ALL10"] - means["FWD"] <= 0.03,
         "H3": p_rand["p"] < 0.05, "H4": means["FWD"] - means["LODO"] >= 0.03,
         "H5": ratio <= 1.05}
    verdict = ("COMPLEMENTARITY_SELECTION_SUPPORTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H3"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")

    dev = json.loads((HERE / "COMP1_DEV.json").read_text())
    diag = json.loads((HERE / "COMP1_DIAG.json").read_text())
    if dev["fwd_bundle"] != dev["lodo_bundle"] or dev["forward_steps"] != []:
        return fail("fwd/lodo identity")
    if max(diag["marginal_gain_of_adding_to_lodo"].values()) > 0.02:
        return fail("a dropped lever exceeded the forward threshold")
    if abs(diag["marginal_gain_of_adding_to_lodo"]["el_three_stage_pipeline_synth"]) > 1e-12:
        return fail("three-stage diagnostic")
    if res["dev_bundle"]["lodo"] != dev["lodo_bundle"] or res["dev_bundle"]["fwd"] != dev["fwd_bundle"]:
        return fail("dev bundle recording")
    if p_all["b"] != 0 or p_all["c"] != 24:
        return fail("FWD vs ALL should lose on every seed")
    if p_rand["b"] != 24 or p_rand["c"] != 0:
        return fail("FWD vs RAND should win on every seed")

    print("means", {a: round(x, 4) for a, x in means.items()})
    print("ops", {a: round(x) for a, x in ops.items()}, "fp", fp,
          "ratio FWD/ALL", round(ratio, 4))
    print("FWD<LODO", p_lodo, "FWD<RAND", p_rand, "FWD<ALL", p_all, "FWD<CM", p_cm)
    print("flags", F, "verdict", verdict)
    print("COMP1 VERIFIED")
    return 0


sys.exit(main())
