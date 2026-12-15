#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-HO-65 (error-population sampling, family C).

Recomputes every mean, paired sign test, flag and both verdicts from the raw rows; checks
the task/arm grid, headroom, rejection arithmetic, battery sizes, CATCTRL/SEQCTRL charged
cost and composition, and disjointness. Exit 0 = VERIFIED, 1 = FAILED.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
BUDGETS = (8, 16)
POL = ("MID", "RAND", "PREFIX", "CAT", "CATCTRL", "SEQCAT", "SEQCTRL")
ARMS = tuple(f"{p}_{b}" for b in BUDGETS for p in POL)
KEYS = {"H1", "H2", "H3", "H4", "H5", "H6", "H7", "DISJOINT"}
MARGIN = 0.01


def fail(m):
    print("FAIL:", m)
    print("HO65 VERIFY FAILED")
    return 1


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    res = json.loads((HERE / "RSI_HO65_RESULTS.json").read_text())
    pb = (HERE / "RSI_HO65_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if set(pre["hypotheses"]) != KEYS or pre["design"]["arms"] != list(ARMS):
        return fail("hypotheses/arms")
    if res.get("external_replications") != 0:
        return fail("external replications")
    rows = res["raw_rows"]
    by = {}
    for r in rows:
        by.setdefault(r["task"], {})[r["arm"]] = r
    ts = sorted(by)
    if len(ts) != pre["design"]["tasks"] or len(rows) != len(ts) * len(ARMS):
        return fail("grid size")
    if [by[t][ARMS[0]]["key"] for t in ts] != res["keys"] or len(set(res["keys"])) != len(ts):
        return fail("task keys")
    for t in ts:
        nn = by[t][ARMS[0]]["near_n"]
        if nn < 8:
            return fail("headroom")
        if set(by[t]) != set(ARMS):
            return fail("arm set")
        for a in ARMS:
            r = by[t][a]
            if r["near_n"] != nn or r["overlap"] != 0 or not 0 <= r["n_rejected"] <= nn:
                return fail("row invariants")
            if abs(r["rejection_rate"] - r["n_rejected"] / nn) > 1e-12:
                return fail("rejection arithmetic")
            if r["battery_size"] != int(a.split("_")[1]):
                return fail(f"battery size {a}")
        for B in BUDGETS:
            for x, y in (("CAT", "CATCTRL"), ("SEQCAT", "SEQCTRL")):
                rx, ry = by[t][f"{x}_{B}"], by[t][f"{y}_{B}"]
                if rx["select_ops"] != ry["select_ops"]:
                    return fail(f"{y} not charged {x}'s cost")
                if (rx["bat_short"], rx["bat_mid"]) != (ry["bat_short"], ry["bat_mid"]):
                    return fail(f"{y} composition")
            if by[t][f"MID_{B}"]["bat_mid"] != B:
                return fail("MID not all mid")
    R = lambda t, a: by[t][a]["rejection_rate"]

    def pair(a1, a2):
        b = sum(1 for t in ts if R(t, a1) > R(t, a2))
        c = sum(1 for t in ts if R(t, a1) < R(t, a2))
        return {"b": b, "c": c, "p": sp(b, c)}
    s = res["stats"]
    mr = {a: st.fmean(R(t, a) for t in ts) for a in ARMS}
    for a in ARMS:
        if abs(mr[a] - s["mean_rejection"][a]) > 1e-12:
            return fail(f"mean {a}")
    for B in BUDGETS:
        for k, (x, y) in {f"cat_vs_prefix_{B}": (f"CAT_{B}", f"PREFIX_{B}"), f"cat_vs_ctrl_{B}": (f"CAT_{B}", f"CATCTRL_{B}"),
                          f"cat_vs_mid_{B}": (f"CAT_{B}", f"MID_{B}"), f"mid_vs_cat_{B}": (f"MID_{B}", f"CAT_{B}"),
                          f"seqcat_vs_cat_{B}": (f"SEQCAT_{B}", f"CAT_{B}"), f"seqcat_vs_mid_{B}": (f"SEQCAT_{B}", f"MID_{B}"),
                          f"seqcat_vs_ctrl_{B}": (f"SEQCAT_{B}", f"SEQCTRL_{B}")}.items():
            q = pair(x, y)
            if (q["b"], q["c"]) != (s[k]["b"], s[k]["c"]) or abs(q["p"] - s[k]["p"]) > 1e-12:
                return fail(f"pair {k}")
    F = {"DISJOINT": True,
         "H1_catalog_beats_prefix": pair("CAT_16", "PREFIX_16")["p"] < 0.05,
         "H2_catalog_matches_hint": mr["CAT_16"] >= mr["MID_16"] - MARGIN,
         "H3_ranking_causal": pair("CAT_16", "CATCTRL_16")["p"] < 0.05,
         "H4_sequential_revived": pair("SEQCAT_8", "CAT_8")["p"] < 0.05,
         "H5_seq8_matches_hint16": mr["SEQCAT_8"] >= mr["MID_16"] - MARGIN,
         "H6_seq8_beats_hint8": pair("SEQCAT_8", "MID_8")["p"] < 0.05,
         "H7_seq_ranking_causal": pair("SEQCAT_8", "SEQCTRL_8")["p"] < 0.05}
    if F != res["flags"]:
        return fail(f"flags {F} vs {res['flags']}")
    if F["H1_catalog_beats_prefix"] and F["H2_catalog_matches_hint"] and F["H3_ranking_causal"]:
        v = "ERROR_POPULATION_SUPPORTED"
    elif F["H1_catalog_beats_prefix"] and F["H3_ranking_causal"]:
        v = "PARTIAL"
    else:
        v = "ERROR_POPULATION_NOT_SUPPORTED"
    v2 = ("SEQUENTIAL_ERROR_POPULATION_SUPPORTED" if all(F[k] for k in ("H4_sequential_revived", "H5_seq8_matches_hint16",
          "H6_seq8_beats_hint8", "H7_seq_ranking_causal")) else "SEQUENTIAL_ERROR_POPULATION_NOT_SUPPORTED")
    if v != res["verdict"] or v2 != res["verdict_sequential"]:
        return fail("verdicts")
    print("mean rejection", {a: round(mr[a], 4) for a in ARMS})
    print("flags", F)
    print("VERDICT", v, "|", v2)
    print("HO65 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
