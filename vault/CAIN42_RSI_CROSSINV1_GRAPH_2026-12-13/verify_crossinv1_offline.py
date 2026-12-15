#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-CROSS-INV-1 (graph-domain primitive invention).

Recomputes arm means, ops, seed-level sign tests, flags and verdict from raw rows; checks
the prereg hash, code hashes, held-seed coverage and the no-external-replication claim.
Exit 0 = VERIFIED.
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
ARMS = ("BASE", "BASE_8X", "SYNTH", "RAND", "ABLATE")


def fail(m):
    print("FAIL:", m)
    print("CROSSINV1 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "CROSSINV1_RESULTS.json").read_text())
    pre = json.loads((HERE / "CROSSINV1_PREREGISTRATION.json").read_text())
    pb = (HERE / "CROSSINV1_PREREGISTRATION.json").read_bytes()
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
        if len(by[a]) != 3 * 12 * 2:
            return fail(f"rows {a}")

    mean = {a: st.fmean(r["solve"] for r in by[a]) for a in ARMS}
    ops = {a: st.fmean(r["ops"] for r in by[a]) for a in ARMS}

    def sign(a, b):
        va = {s: [r["solve"] for r in by[a] if r["seed"] == s] for s in seeds}
        vb = {s: [r["solve"] for r in by[b] if r["seed"] == s] for s in seeds}
        w = sum(1 for s in seeds if st.fmean(va[s]) > st.fmean(vb[s]))
        l = sum(1 for s in seeds if st.fmean(va[s]) < st.fmean(vb[s]))
        n = w + l
        return {"wins": w, "losses": l,
                "p": 1.0 if n == 0 else sum(math.comb(n, k) for k in range(w, n + 1)) / 2 ** n}

    s3, s4 = sign("SYNTH", "RAND"), sign("SYNTH", "ABLATE")
    F = {
        "H1": mean["BASE_8X"] <= 0.10,
        "H2": mean["SYNTH"] >= 0.80,
        "H3": mean["SYNTH"] > mean["RAND"] and s3["p"] < 0.05,
        "H4": mean["SYNTH"] > mean["ABLATE"] and s4["p"] < 0.05,
        "H5": all(r["novelty"] == 0 for r in by["SYNTH"]),
        "H6": ops["SYNTH"] <= 2.0 * ops["BASE_8X"],
    }
    verdict = ("CROSS_DOMAIN_PRIMITIVE_INVENTED" if all(F.values()) else
               "PARTIAL" if (F["H1"] and F["H2"] and F["H5"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")
    for a in ARMS:
        if abs(res["mean"][a] - mean[a]) > 1e-12:
            return fail(f"mean {a}")
        if abs(res["ops"][a] - ops[a]) > 1e-9:
            return fail(f"ops {a}")
    if res["sign"] != {"H3": s3, "H4": s4}:
        return fail("sign tests")

    print("mean", {a: round(mean[a], 4) for a in ARMS})
    print("ops", {a: round(ops[a], 1) for a in ARMS})
    print("sign", s3, s4, "flags", F, "verdict", verdict)
    print("CROSSINV1 VERIFIED")
    return 0


sys.exit(main())
