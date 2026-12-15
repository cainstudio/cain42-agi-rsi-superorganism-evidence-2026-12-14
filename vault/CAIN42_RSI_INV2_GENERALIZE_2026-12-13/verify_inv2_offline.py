#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-INV-2 (primitive generalization).

Recomputes means, seed-level sign tests, flags and verdict from raw rows; checks the
prereg hash, code hashes, combo/seed coverage, FP count and the no-external-replication
claim. Exit 0 = VERIFIED.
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
ARMS = ("BASE", "BASE_8X", "BASE_16X", "INVENT", "ABLATE", "RAND_PRIM", "ORACLE", "RECOVER")


def fail(m):
    print("FAIL:", m)
    print("INV2 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "INV2_RESULTS.json").read_text())
    pre = json.loads((HERE / "INV2_PREREGISTRATION.json").read_text())
    dev = json.loads((HERE / "INV2_DEV.json").read_text())
    pb = (HERE / "INV2_PREREGISTRATION.json").read_bytes()
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if res["external_replications"] != 0:
        return fail("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return fail(f"code hash {f}")

    combos = [tuple(x) for x in res["combos"]]
    admitted = [(x["T"], x["k"], x["red"]) for x in dev["admitted"]]
    if combos != admitted:
        return fail("combo list")
    seeds = res["held_seeds"]
    if len(seeds) != 12 or len(set(seeds)) != 12:
        return fail("held seeds")
    rows = res["raw_rows"]
    if len(rows) != len(combos) * len(seeds):
        return fail(f"rows {len(rows)}")
    if res.get("n_skipped") != 0:
        return fail("skipped tasks")
    if sum(r["fp"] for r in rows) != 0:
        return fail("false positives")

    def mean(a):
        return st.fmean(r[a] for r in rows)

    def sign(a, b):
        w = sum(1 for s in seeds if st.fmean(r[a] for r in rows if r["seed"] == s) >
                 st.fmean(r[b] for r in rows if r["seed"] == s))
        l = sum(1 for s in seeds if st.fmean(r[a] for r in rows if r["seed"] == s) <
                 st.fmean(r[b] for r in rows if r["seed"] == s))
        n = w + l
        return {"wins": w, "losses": l,
                "p": 1.0 if n == 0 else sum(math.comb(n, i) for i in range(w, n + 1)) / 2 ** n}

    s3, s4 = sign("INVENT", "RAND_PRIM"), sign("INVENT", "ABLATE")
    F = {
        "H1": mean("BASE_16X") <= 0.10,
        "H2": mean("INVENT") >= 0.80,
        "H3": mean("INVENT") > mean("RAND_PRIM") and s3["p"] < 0.05,
        "H4": mean("INVENT") > mean("ABLATE") and s4["p"] < 0.05,
        "H5": st.fmean(r["ops_INVENT"] for r in rows) <= 2.0 * st.fmean(r["ops_BASE_16X"] for r in rows),
        "H6": mean("RECOVER") >= 0.80,
    }
    verdict = ("PRIMITIVE_GENERALIZES" if all(F.values()) else
               "TEMPLATE_OVERFIT" if (F["H1"] and F["H2"] and F["H4"] and not (F["H3"] and F["H6"]))
               else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")
    for a in ARMS:
        if abs(res["mean"][a] - mean(a)) > 1e-12:
            return fail(f"mean {a}")
    if res["sign"] != {"H3": s3, "H4": s4}:
        return fail("sign tests")

    print("mean", {a: round(mean(a), 4) for a in ARMS})
    print("ops INVENT", round(st.fmean(r["ops_INVENT"] for r in rows), 1),
          "16X", round(st.fmean(r["ops_BASE_16X"] for r in rows), 1))
    print("sign", s3, s4, "flags", F, "verdict", verdict)
    print("INV2 VERIFIED")
    return 0


sys.exit(main())
