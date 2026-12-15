#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-INH-1 (inherited prior under a band shift).

Recomputes row coverage, battery invariants, every mean, exact sign tests, flags and the
verdict from raw rows; checks the prereg hash, code hashes, prior/harvest consistency and
the no-external-replication claim. Exit 0 = VERIFIED.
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
N_GRID = (0, 2, 8, 16, 32, 120)
DEFAULTS = ("SHORT", "INHERIT_MID", "LONG")
N_TEST, K, R = 480, 16, 16
FIXED = ("SHORT", "MID", "LONG")
FLAG_KEYS = {"GATE", "H1", "H2", "H3", "H4", "H5", "H5b"}


def fail(m):
    print("FAIL:", m)
    print("INH1 VERIFY FAILED")
    return 1


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    res = json.loads((HERE / "RSI_INH1_RESULTS.json").read_text())
    pb = (HERE / "RSI_INH1_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if res["external_replications"] != 0:
        return fail("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return fail(f"code hash {f}")
    if set(res["flags"]) != FLAG_KEYS:
        return fail("flag set")

    arms = [f"IND|{n}|{d}" for n in N_GRID for d in DEFAULTS] + list(FIXED)
    if len(arms) != 21:
        return fail("arm count")
    by = {}
    for r in res["raw_rows"]:
        by.setdefault(r["task_id"], {})[r["arm"]] = r
    if len(by) != N_TEST:
        return fail(f"tasks {len(by)}")
    for tid, v in by.items():
        if set(v) != set(arms):
            return fail(f"arm coverage {tid}")
        for a, r in v.items():
            if r["near_n"] < 8:
                return fail("near headroom")
            if sum(r[f"bat_{s}"] for s in ("short", "mid", "long")) != K:
                return fail("battery size")
            if abs(r["rejection_rate"] - r["n_rejected"] / r["near_n"]) > 1e-12:
                return fail("rate")

    def mean(a):
        return st.fmean(v[a]["rejection_rate"] for v in by.values())

    def pair(a1, a2):
        b = c = 0
        for v in by.values():
            r1, r2 = v[a1]["rejection_rate"], v[a2]["rejection_rate"]
            if r1 > r2:
                b += 1
            elif r1 < r2:
                c += 1
        return b, c, sp(b, c)

    means = {a: mean(a) for a in arms}
    ref = {a: means[a] for a in FIXED}
    long_frac = {f"{n}|{d}": st.fmean(v[f"IND|{n}|{d}"]["bat_long"] for v in by.values()) / K
                 for n in N_GRID for d in DEFAULTS}
    p0 = pair("IND|0|INHERIT_MID", "IND|0|SHORT")
    F = {
        "GATE": len(by) >= N_TEST,
        "H1": p0[2] < 0.05 and means["IND|0|INHERIT_MID"] > means["IND|0|SHORT"],
        "H2": means[f"IND|{R}|INHERIT_MID"] >= ref["LONG"] - 0.05,
        "H3": means[f"IND|{R}|INHERIT_MID"] >= means[f"IND|{R}|SHORT"] - 0.02,
        "H4": long_frac["0|INHERIT_MID"] < 0.30 and long_frac[f"{R}|INHERIT_MID"] >= 0.50,
        "H5": (res["harvest"][f"IND|{R}|INHERIT_MID"]["n_cex"]
               < res["harvest"][f"IND|{R}|SHORT"]["n_cex"]
               and res["harvest"][f"IND|{R}|INHERIT_MID"]["n_wrong"]
               < res["harvest"][f"IND|{R}|SHORT"]["n_wrong"]),
        "H5b": abs(means["IND|32|INHERIT_MID"] - means["IND|32|LONG"]) <= 0.05,
    }
    if not F["GATE"]:
        v = "HEADROOM_FAILED"
    elif F["H1"] and F["H2"] and F["H3"] and F["H4"]:
        v = "STALE_PRIOR_SELF_CORRECTS"
    elif F["H1"] and not (F["H2"] and F["H3"]) and F["H5"]:
        v = "NEGATIVE_TRANSFER_ERROR_STARVATION"
    elif F["H1"] and not (F["H2"] and F["H3"]):
        v = "INHERITANCE_TRAP"
    elif not F["H1"]:
        v = "NOT_INFORMATIVE"
    else:
        v = "PARTIAL"

    if res["flags"] != F or res["verdict"] != v:
        return fail(f"flags/verdict {F} {v} vs {res['flags']} {res['verdict']}")
    for a in arms:
        if abs(res["stats"]["mean"][a] - means[a]) > 1e-12:
            return fail(f"mean {a}")
    # prior/harvest consistency
    for n in N_GRID:
        for d in DEFAULTS:
            k = f"IND|{n}|{d}"
            pr, h = res["priors"][k], res["harvest"][k]
            if not pr:
                return fail(f"empty prior {k}")
            if h["n_cex"] > 0 and len(pr) != h["n_cex"]:
                return fail(f"prior/harvest size {k}")
            if h["n_cex"] == 0 and n > 0 and len(pr) != K:
                return fail(f"fallback prior size {k}")

    for n in N_GRID:
        print(n, {d: round(means[f"IND|{n}|{d}"], 3) for d in DEFAULTS},
              "long", {d: round(long_frac[f"{n}|{d}"], 2) for d in DEFAULTS})
    print("ref", {a: round(x, 3) for a, x in ref.items()})
    print("H2 margin", round(means[f"IND|{R}|INHERIT_MID"] - (ref["LONG"] - 0.05), 4))
    print("flags", F, "verdict", v)
    print("INH1 VERIFIED")
    return 0


sys.exit(main())
