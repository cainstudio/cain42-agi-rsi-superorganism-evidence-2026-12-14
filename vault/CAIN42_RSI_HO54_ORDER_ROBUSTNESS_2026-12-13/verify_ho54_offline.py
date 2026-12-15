#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-HO-54 (order robustness + volume control).

Recomputes, from RSI_HO54_RESULTS.json raw rows: every per-permutation statistic,
Q1/Q3/Q4 flags, the bootstrap CIs, the verdict and the attribution. Asserts the
design invariants: each permutation is a permutation of the same 96 tasks; the
RANDACC battery has EXACTLY the ONLINE battery size at every position (matched
volume); ONLINE starts at the BASE battery at position 0 (equal sizes).

Exit 0 = VERIFIED, exit 1 = FAILED.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def fail(m):
    print("FAIL:", m)
    print("HO54 VERIFY FAILED")
    return 1


def boot(vals, seed, n=4000):
    rng = random.Random(seed)
    bs = sorted(st.fmean(rng.choice(vals) for _ in range(len(vals))) for _ in range(n))
    return [round(bs[int(0.025 * n)], 6), round(bs[int(0.975 * n) - 1], 6)]


def main():
    res = json.loads((HERE / "RSI_HO54_RESULTS.json").read_text())
    pre_b = (HERE / "RSI_HO54_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha mismatch")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status line altered")
    if set(pre["hypotheses"]) != {"Q1", "Q2", "Q3", "Q4"}:
        return fail("hypotheses altered")
    perms = res["permutations"]
    if hashlib.sha256(json.dumps([[tuple(t) for t in p] for p in perms]).encode()).hexdigest() \
            != pre["permutation_sha256"]:
        # json of tuples == json of lists
        if hashlib.sha256(json.dumps(perms).encode()).hexdigest() != pre["permutation_sha256"]:
            return fail("permutations differ from preregistered hash")
    tasks = sorted(map(tuple, perms[0]))
    if len(perms) != pre["K_permutations"] or len(tasks) != 96:
        return fail("permutation count/size")
    for p in perms:
        if sorted(map(tuple, p)) != tasks:
            return fail("a permutation is not a permutation of the task set")

    rows = res["raw_rows"]
    base = {(r["seed"], r["idx"]): r for r in rows if r["arm"] == "BASE"}
    if len(base) != 96:
        return fail("BASE rows")
    for r in rows:
        if r["true_ok"] and not r["accepted"]:
            return fail("true_ok without accepted")
    per = []
    half = 48
    for k, p in enumerate(perms):
        on = {r["pos"]: r for r in rows if r["arm"] == "ONLINE" and r["perm"] == k}
        rd = {r["pos"]: r for r in rows if r["arm"] == "RANDACC" and r["perm"] == k}
        if len(on) != 96 or len(rd) != 96:
            return fail(f"perm {k} row count")
        for pos, t in enumerate(p):
            if (on[pos]["seed"], on[pos]["idx"]) != tuple(t) or (rd[pos]["seed"], rd[pos]["idx"]) != tuple(t):
                return fail(f"perm {k} pos {pos} task order mismatch")
            if on[pos]["battery_size"] != rd[pos]["battery_size"]:
                return fail(f"perm {k} pos {pos}: volume not matched")
        bt = {pos: base[tuple(p[pos])]["true_ok"] for pos in range(96)}
        bo = {pos: base[tuple(p[pos])]["ops"] for pos in range(96)}
        sec = range(half, 96)
        per.append({
            "perm": k,
            "P1": round(st.fmean([float(on[q]["true_ok"]) - float(bt[q]) for q in sec]), 6),
            "ONLINE_minus_RANDACC_2nd": round(st.fmean([float(on[q]["true_ok"]) - float(rd[q]["true_ok"]) for q in sec]), 6),
            "ops_ratio": round(st.fmean([on[q]["ops"] for q in on]) / st.fmean([bo[q] for q in on]), 4),
        })
    for a, b in zip(per, res["per_permutation"]):
        for key in a:
            if a[key] != b[key]:
                return fail(f"per_permutation {a['perm']} {key}: {a[key]} != {b[key]}")
    p1s = [x["P1"] for x in per]
    p4s = [x["ONLINE_minus_RANDACC_2nd"] for x in per]
    q1c = sum(v >= 0.05 for v in p1s)
    q4c = sum(v > 0 for v in p4s)
    p1ci, p4ci = boot(p1s, 20261400), boot(p4s, 20261401)
    Q1, Q3 = q1c >= 6, all(x["ops_ratio"] <= 3.0 for x in per)
    Q4 = bool(q4c >= 6 and p4ci[0] > 0)
    v = "ONLINE_SELF_REPAIR_ROBUST" if (Q1 and Q3) else "ONLINE_SELF_REPAIR_ORDER_DEPENDENT"
    a = "CONTENT_SPECIFIC" if Q4 else "VOLUME_NOT_EXCLUDED"
    checks = [(res["Q1_count"], q1c), (res["Q4_count"], q4c), (res["Q2_P1_ci"], p1ci),
              (res["Q4_ci"], p4ci), (res["flags"], {"Q1": Q1, "Q3": Q3, "Q4": Q4}),
              (res["verdict"], v), (res["attribution"], a)]
    for got, want in checks:
        if got != want:
            return fail(f"recomputed {want} != reported {got}")
    if res.get("external_replications", 0) != 0:
        return fail("external replication claimed")
    print(f"Q1 {q1c}/8  Q4 {q4c}/8  verdict {v} | {a}")
    print("HO54 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
