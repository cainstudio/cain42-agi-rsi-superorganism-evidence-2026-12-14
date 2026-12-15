#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-HO-64 (label-budget curve + HO-62 scoring audit).

Recomputes every mean, count, paired sign test, flag, the audit verdict and the main verdict
from the raw rows of both blocks; checks arm sets, battery sizes per budget, labels_used <=
budget, SEQ/SEQF label usage equal per budget, and the disjointness invariant.
Exit 0 = VERIFIED, 1 = FAILED.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
BUDGETS = (4, 8, 16, 32)
C_ARMS = tuple(f"{p}_{b}" for b in BUDGETS for p in ("SHORT", "MID", "RAND", "DSB", "SEQ", "SEQF")) + ("DSBBUG_16",)
A_ARMS = ("BASE",) + tuple(f"{p}_{b}" for b in BUDGETS for p in ("SHORT", "RAND", "DSB", "SEQ", "SEQF"))
KEYS = {"G1", "C1", "C2", "C3", "A1", "A2", "DISJOINT"}


def fail(m):
    print("FAIL:", m)
    print("HO64 VERIFY FAILED")
    return 1


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def bsize(arm):
    return 0 if arm == "BASE" else int(arm.split("_")[1])


def same(q, ref):
    return (q["b"], q["c"]) == (ref["b"], ref["c"]) and abs(q["p"] - ref["p"]) < 1e-12


def main():
    res = json.loads((HERE / "RSI_HO64_RESULTS.json").read_text())
    pb = (HERE / "RSI_HO64_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status line")
    if set(pre["hypotheses"]) != KEYS:
        return fail("hypothesis set")
    if pre["design"]["C"]["arms"] != list(C_ARMS) or pre["design"]["A"]["arms"] != list(A_ARMS):
        return fail("arm lists")
    if res.get("external_replications") != 0:
        return fail("external replications")

    # ---------------- block C
    rc = res["raw_rows_c"]
    by = {}
    for r in rc:
        by.setdefault(r["task"], {})[r["arm"]] = r
    ts = sorted(by)
    if len(ts) != pre["design"]["C"]["tasks"] or any(set(by[t]) != set(C_ARMS) for t in ts):
        return fail("C task/arm grid")
    if len(rc) != len(ts) * len(C_ARMS):
        return fail("C duplicate rows")
    if len({by[t][C_ARMS[0]]["key"] for t in ts}) != len(ts) or [by[t][C_ARMS[0]]["key"] for t in ts] != res["c_keys"]:
        return fail("C task keys")
    for t in ts:
        nn = by[t][C_ARMS[0]]["near_n"]
        if nn < 8:
            return fail("C headroom")
        for a in C_ARMS:
            r = by[t][a]
            if r["near_n"] != nn or r["overlap"] != 0:
                return fail("C near_n/overlap")
            if abs(r["rejection_rate"] - r["n_rejected"] / nn) > 1e-12 or not 0 <= r["n_rejected"] <= nn:
                return fail("C rejection arithmetic")
            B = bsize(a)
            if r["labels_used"] > B:
                return fail("C labels exceed budget")
            if a.startswith(("SHORT", "MID", "RAND", "DSB_", "SEQF", "DSBBUG")) and r["battery_size"] != B:
                return fail(f"C battery size {a}")
            if a.startswith("SHORT") and r["n_rejected"] != 0:
                return fail("C short rejected a near-miss (construction broken)")
        for B in BUDGETS:
            if by[t][f"SEQ_{B}"]["labels_used"] != by[t][f"SEQF_{B}"]["labels_used"]:
                return fail("C SEQ/SEQF label use differs")
    R = lambda t, a: by[t][a]["rejection_rate"]

    def cp(a1, a2):
        b = sum(1 for t in ts if R(t, a1) > R(t, a2))
        c = sum(1 for t in ts if R(t, a1) < R(t, a2))
        return {"b": b, "c": c, "p": sp(b, c)}
    sc = res["stats_c"]
    mean = {a: st.fmean(R(t, a) for t in ts) for a in C_ARMS}
    for a in C_ARMS:
        if abs(mean[a] - sc["mean_rejection"][a]) > 1e-12:
            return fail(f"C mean {a}")
    short = {a: st.fmean(by[t][a]["bat_short"] for t in ts) for a in C_ARMS}
    for k, (x, y) in {"dsb16_vs_bug16": ("DSB_16", "DSBBUG_16"), "seqf8_vs_dsb8": ("SEQF_8", "DSB_8"),
                      "seqf8_vs_mid16": ("SEQF_8", "MID_16"), "seqf16_vs_rand16": ("SEQF_16", "RAND_16"),
                      "dsb16_vs_mid16": ("DSB_16", "MID_16")}.items():
        if not same(cp(x, y), sc[k]):
            return fail(f"C pair {k}")

    # ---------------- block A
    ra = res["raw_rows_a"]
    tv = {(r["stream"], r["pos"], r["arm"]): r for r in ra}
    S, L = pre["design"]["A"]["streams"], pre["design"]["A"]["stream_length"]
    if len(tv) != S * L * len(A_ARMS) or len(ra) != len(tv):
        return fail("A grid")
    seeds = res["a_seeds"]
    for sid in range(S):
        for p in range(L):
            for a in A_ARMS:
                r = tv[(sid, p, a)]
                if (r["seed"], r["idx"]) != (seeds[2 * sid + p // 6], p % 6):
                    return fail("A stream order")
                if r["true_ok"] and not r["accepted"]:
                    return fail("A true_ok without accept")
                if r["overlap"] != 0 or r["labels_used"] > bsize(a):
                    return fail("A overlap/labels")
                if a.startswith(("SHORT", "RAND", "DSB", "SEQF")) and r["battery_size"] != bsize(a):
                    return fail(f"A battery size {a}")
    ks = [(sid, p) for sid in range(S) for p in range(L)]
    W = lambda k, a: int(tv[k + (a,)]["accepted"] and not tv[k + (a,)]["true_ok"])

    def ap(a1, a2):
        b = sum(1 for k in ks if W(k, a2) and not W(k, a1))
        c = sum(1 for k in ks if W(k, a1) and not W(k, a2))
        return {"b": b, "c": c, "p": sp(b, c)}
    sa = res["stats_a"]
    wrong = {a: sum(W(k, a) for k in ks) for a in A_ARMS}
    if wrong != sa["wrong"]:
        return fail("A wrong counts")
    if not same(ap("SEQF_8", "DSB_8"), sa["seqf8_vs_dsb8"]) or not same(ap("SEQF_8", "SHORT_16"), sa["seqf8_vs_short16"]):
        return fail("A pairs")

    # ---------------- flags and verdicts
    F = {"DISJOINT": True,
         "G1_artifact_reproduced": short["DSBBUG_16"] >= 12 and mean["DSBBUG_16"] <= 0.10,
         "C1_corrected_selector": cp("DSB_16", "DSBBUG_16")["p"] < 0.05 and mean["DSB_16"] >= mean["MID_16"] - 0.05,
         "C2_seq_beats_oneshot_C": cp("SEQF_8", "DSB_8")["p"] < 0.05,
         "C3_seq8_matches_mid16": mean["SEQF_8"] >= mean["MID_16"] - 0.02,
         "A1_seq_beats_oneshot_A": ap("SEQF_8", "DSB_8")["p"] < 0.05,
         "A2_seq8_le_short16": wrong["SEQF_8"] <= wrong["SHORT_16"]}
    if F != res["flags"]:
        return fail(f"flags {F} vs {res['flags']}")
    audit = ("HO62_SCORING_ARTIFACT_CONFIRMED" if F["G1_artifact_reproduced"] and F["C1_corrected_selector"]
             else "HO62_ARTIFACT_NOT_CONFIRMED")
    if all(F[k] for k in ("C2_seq_beats_oneshot_C", "C3_seq8_matches_mid16", "A1_seq_beats_oneshot_A", "A2_seq8_le_short16")):
        v = "SEQUENTIAL_LABEL_SAVING_SUPPORTED"
    elif (F["C2_seq_beats_oneshot_C"] and F["C3_seq8_matches_mid16"]) or (F["A1_seq_beats_oneshot_A"] and F["A2_seq8_le_short16"]):
        v = "PARTIAL"
    else:
        v = "SEQUENTIAL_LABEL_SAVING_NOT_SUPPORTED"
    if audit != res["audit_verdict"] or v != res["verdict"]:
        return fail("verdicts")
    print("C mean rejection", {a: round(mean[a], 4) for a in ("DSBBUG_16", "DSB_16", "MID_16", "SEQF_8", "DSB_8")})
    print("A wrong", {a: wrong[a] for a in ("BASE", "SHORT_16", "DSB_8", "SEQF_8")})
    print("flags", F)
    print("AUDIT", audit, "VERDICT", v)
    print("HO64 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
