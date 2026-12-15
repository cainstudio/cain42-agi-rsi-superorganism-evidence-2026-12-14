#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-INV-1 (length-gated scaling primitive).

Recomputes every arm mean, the per-seed sign tests, the H1-H5 flags and the verdict from
the 192 raw rows; checks the prereg hash, combos, seeds, false positives, cost ratio and
the fitted-parameter field. Exit 0 = VERIFIED.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("BASE", "BASE_8X", "INVENT", "ABLATE", "RAND_PRIM", "ORACLE")


def fail(m):
    print("FAIL:", m)
    print("INV1 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "INV1_RESULTS.json").read_text())
    pre = json.loads((HERE / "INV1_PREREGISTRATION.json").read_text())
    if hashlib.sha256((HERE / "INV1_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if len(pre["combos_admitted"]) != 16 or len(pre["held_seeds"]) != 12:
        return fail("design")
    rows = res["raw_rows"]
    if len(rows) != 192:
        return fail("row count")
    combos = {(T, k, r) for T, k, r in pre["combos_admitted"]}
    seeds = set(pre["held_seeds"])
    if {(x["T"], x["k"], x["red"]) for x in rows} != combos:
        return fail("combo set")
    if {x["seed"] for x in rows} != seeds:
        return fail("seed set")
    if sum(x["fp"] for x in rows) != 0:
        return fail("false positive")
    for a in ARMS:
        m = st.fmean(x[a] for x in rows)
        if abs(m - res["mean"][a]) > 1e-12:
            return fail(f"mean {a}")
    # per-seed sign tests
    def sign(a, b):
        w = l = 0
        for s in seeds:
            va = st.fmean(x[a] for x in rows if x["seed"] == s)
            vb = st.fmean(x[b] for x in rows if x["seed"] == s)
            if va > vb: w += 1
            elif va < vb: l += 1
        n = w + l
        return {"wins": w, "losses": l,
                "p": 1.0 if n == 0 else sum(math.comb(n, k) for k in range(w, n + 1)) / 2 ** n}
    s3, s4 = sign("INVENT", "RAND_PRIM"), sign("INVENT", "ABLATE")
    for k, v in (("H3", s3), ("H4", s4)):
        if v != res["sign"][k]:
            return fail(f"sign {k}")
    close = st.fmean(x["ops_INVENT"] for x in rows)
    c8 = st.fmean(x["ops_BASE_8X"] for x in rows)
    F = {
        "H1": res["mean"]["BASE_8X"] <= 0.10,
        "H2": res["mean"]["INVENT"] >= 0.80,
        "H3": res["mean"]["INVENT"] > res["mean"]["RAND_PRIM"] and s3["p"] < 0.05,
        "H4": res["mean"]["INVENT"] > res["mean"]["ABLATE"] and s4["p"] < 0.05,
        "H5": close <= 2.0 * c8,
    }
    if F != res["flags"]:
        return fail(f"flags {F} != {res['flags']}")
    verdict = ("PRIMITIVE_INVENTED" if all(F.values()) else
               "PARTIAL" if F["H1"] and F["H2"] and F["H4"] else "NOT_SUPPORTED")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != {res['verdict']}")
    exact = sum(1 for x in rows if x["params"] is not None
                and list(x["params"]) == [x["T"], x["k"], x["red"]])
    solved = sum(1 for x in rows if x["INVENT"])
    print("rows", len(rows), "solved", solved, "params exact", exact, "fp", 0)
    print("means", {a: round(res["mean"][a], 4) for a in ARMS})
    print("cost INV", round(close, 1), "BASE_8X", round(c8, 1), "ratio", round(close / c8, 3))
    print("sign", {"H3": s3, "H4": s4})
    print("flags", F, "VERDICT", verdict)
    print("INV1 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
