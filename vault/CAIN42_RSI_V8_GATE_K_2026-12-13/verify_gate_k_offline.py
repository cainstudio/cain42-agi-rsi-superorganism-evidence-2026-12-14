#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-V8-GATE-K (unseen-family transfer).

Recomputes every mean, paired sign test and flag from the 48 raw run rows; checks the
preregistration hash, the unseen-set rule, arm/seed coverage, zero errors, zero false
positives, budget/generation constants, and the stored verdict. Exit 0 = VERIFIED.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("FULL_RECURSIVE_META_V3", "FIRST_ORDER_STATIC_V3", "NO_V5_EVOLUTION",
        "COMPUTE_MATCHED_SEARCH_CONTROL")


def fail(m):
    print("FAIL:", m)
    print("V8 GATE-K VERIFY FAILED")
    return 1


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def paired(vals, a1, a2):
    x = [v[a1] - v[a2] for v in vals]
    n = len(x)
    mean = st.fmean(x)
    sd = st.stdev(x) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    b = sum(1 for d in x if d > 0)
    c = sum(1 for d in x if d < 0)
    return {"n": n, "mean": mean, "sd": sd, "se": se,
            "wins": b, "losses": c, "ties": n - b - c, "p": sp(b, c),
            "ci95": [mean - 1.96 * se, mean + 1.96 * se] if se else [mean, mean]}


def main():
    res = json.loads((HERE / "RSI_V8_GATE_K_RESULTS.json").read_text())
    pb = (HERE / "RSI_V8_GATE_K_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if pre["arms"] != list(ARMS):
        return fail("arm list")
    if res["unseen"] != pre["unseen"] or len(res["unseen"]) != 12:
        return fail("unseen set")
    if pre["budget"] != 300 or pre["gens"] != 5 or len(pre["seeds"]) != 12:
        return fail("design constants")

    rows = res["raw_rows"]
    if len(rows) != 48:
        return fail("row count")
    if any("error" in r for r in rows):
        return fail("error row")
    by = {}
    for r in rows:
        by.setdefault(r["seed"], {})[r["arm"]] = r
    seeds = sorted(by)
    if seeds != sorted(pre["seeds"]):
        return fail("seed mismatch")
    if any(set(v) != set(ARMS) for v in by.values()):
        return fail("arm coverage")
    for r in rows:
        if r["final_process_fp"] != 0:
            return fail("false positive")
        if not (0.0 <= r["final_process_solve"] <= 1.0):
            return fail("solve range")
        if r["budget"] != 300 or r["gens"] != 5:
            return fail("run constants")

    vals = [{a: by[s][a]["final_process_solve"] for a in ARMS} for s in seeds]
    mean = {a: st.fmean(by[s][a]["final_process_solve"] for s in seeds) for a in ARMS}
    ops = {a: st.fmean(by[s][a]["final_process_ops"] for s in seeds) for a in ARMS}
    fp = {a: sum(by[s][a]["final_process_fp"] for s in seeds) for a in ARMS}
    pairs = {"SUCC_vs_PRED": paired(vals, ARMS[0], ARMS[1]),
             "SUCC_vs_NOV5": paired(vals, ARMS[0], ARMS[2]),
             "SUCC_vs_CTRL": paired(vals, ARMS[0], ARMS[3])}
    F = {
        "GATE": (len(rows) >= 40 and not any("error" in r for r in rows)
                 and sum(fp.values()) == 0 and 0.05 < mean[ARMS[1]] < 0.95),
        "H1": pairs["SUCC_vs_PRED"]["mean"] >= 0.03 and pairs["SUCC_vs_PRED"]["p"] < 0.05,
        "H2": pairs["SUCC_vs_NOV5"]["p"] < 0.05 and pairs["SUCC_vs_NOV5"]["mean"] > 0,
        "H3": pairs["SUCC_vs_CTRL"]["p"] < 0.05 and pairs["SUCC_vs_CTRL"]["mean"] > 0,
        "H4": sum(fp.values()) == 0,
        "H5": (ops[ARMS[0]] / ops[ARMS[1]] if ops[ARMS[1]] else 99) <= 1.10,
    }
    if not F["GATE"]:
        verdict = "GATE_FAILED"
    elif F["H1"] and F["H2"] and F["H3"] and F["H4"] and F["H5"]:
        verdict = "UNSEEN_TRANSFER_SUPPORTED"
    elif F["H1"] and F["H4"]:
        verdict = "PARTIAL"
    elif F["H4"]:
        verdict = "FAMILY_SPECIFIC"
    else:
        verdict = "NOT_SUPPORTED"
    if F != res["flags"]:
        return fail(f"flags {F} != {res['flags']}")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != {res['verdict']}")
    for a in ARMS:
        if abs(mean[a] - res["mean"][a]) > 1e-12:
            return fail(f"mean {a}")
        if abs(ops[a] - res["ops"][a]) > 1e-9:
            return fail(f"ops {a}")
    for k, v in pairs.items():
        for f in ("mean", "wins", "losses", "ties", "p"):
            if abs(v[f] - res["pairs"][k][f]) > 1e-12:
                return fail(f"pair {k} {f}")

    print("runs", len(rows), "seeds", len(seeds), "unseen", len(res["unseen"]))
    print("mean", {a: round(mean[a], 4) for a in ARMS})
    print("ops", {a: round(ops[a], 1) for a in ARMS}, "fp", fp)
    print("pairs", {k: (v["wins"], v["losses"], v["ties"], round(v["mean"], 4),
                        f"{v['p']:.3g}") for k, v in pairs.items()})
    print("flags", F, "VERDICT", verdict)
    print("V8 GATE-K VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
