#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-HO-55 (fresh-task, cross-family transfer).

Recomputes from raw rows: per-family second-half ONLINE-BASE and its task bootstrap
CI, ONLINE-RANDACC, ops ratios, the pooled R3 CI, flags, verdict and attribution.
Asserts: each family has 96 positions x 3 arms in preregistered seed order; ONLINE
and RANDACC batteries are equal in size at every position (volume-matched); at
position 0 all three arms have the BASE battery size (arms start identical).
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
ARMS = ("BASE", "ONLINE", "RANDACC")


def fail(m):
    print("FAIL:", m)
    print("HO55 VERIFY FAILED")
    return 1


def boot(vals, seed, n=4000):
    rng = random.Random(seed)
    bs = sorted(st.fmean(rng.choice(vals) for _ in range(len(vals))) for _ in range(n))
    return [round(bs[int(0.025 * n)], 6), round(bs[int(0.975 * n) - 1], 6)]


def main():
    res = json.loads((HERE / "RSI_HO55_RESULTS.json").read_text())
    pb = (HERE / "RSI_HO55_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha mismatch")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status line")
    if set(pre["hypotheses"]) != {"R1", "R2", "R3", "R4"}:
        return fail("hypotheses altered")
    if res["seeds"] != pre["seeds"]:
        return fail("seeds differ from prereg")
    rows = res["raw_rows"]
    for r in rows:
        if r["true_ok"] and not r["accepted"]:
            return fail("true_ok without accepted")
    per, pooled = {}, []
    for fam in sorted(pre["seeds"]):
        order = [(s, k) for s in pre["seeds"][fam] for k in range(6)]
        tv = {(r["pos"], r["arm"]): r for r in rows if r["family"] == fam}
        if len(tv) != 96 * 3:
            return fail(f"{fam} row count")
        for p, (s, k) in enumerate(order):
            for a in ARMS:
                if (tv[(p, a)]["seed"], tv[(p, a)]["idx"]) != (s, k):
                    return fail(f"{fam} pos {p} order")
            if tv[(p, "ONLINE")]["battery_size"] != tv[(p, "RANDACC")]["battery_size"]:
                return fail(f"{fam} pos {p} volume not matched")
        if not (tv[(0, "BASE")]["battery_size"] == tv[(0, "ONLINE")]["battery_size"]
                == tv[(0, "RANDACC")]["battery_size"]):
            return fail(f"{fam} arms do not start identical")
        sec = range(48, 96)
        d1 = [float(tv[(p, "ONLINE")]["true_ok"]) - float(tv[(p, "BASE")]["true_ok"]) for p in sec]
        d4 = [float(tv[(p, "ONLINE")]["true_ok"]) - float(tv[(p, "RANDACC")]["true_ok"]) for p in sec]
        pooled += d4
        mo = lambda a: st.fmean([tv[(p, a)]["ops"] for p in range(96)])
        x = res["per_family"][fam]
        want = {"P1": round(st.fmean(d1), 6), "P1_ci": boot(d1, 20261550 + ord(fam)),
                "ON_minus_RAND_2nd": round(st.fmean(d4), 6),
                "ops_ratio": round(mo("ONLINE") / mo("BASE"), 4)}
        for key, v in want.items():
            if x[key] != v:
                return fail(f"{fam} {key}: {x[key]} != {v}")
        per[fam] = want
    r3 = boot(pooled, 20261553)
    R1 = per["B"]["P1"] >= 0.05 and per["B"]["P1_ci"][0] > 0
    R2 = per["A"]["P1"] >= 0.05 and per["A"]["P1_ci"][0] > 0
    R3 = r3[0] > 0
    R4 = all(per[f]["ops_ratio"] <= 3.0 for f in per)
    v = ("TRANSFER_SUPPORTED" if (R1 and R2 and R4) else
         "FRESH_ONLY" if (R1 and R4) else "NOT_SUPPORTED")
    a = "CONTENT_SPECIFIC" if R3 else "VOLUME_NOT_EXCLUDED"
    for got, want in ((res["R3_ci"], r3), (res["flags"], {"R1": R1, "R2": R2, "R3": R3, "R4": R4}),
                      (res["verdict"], v), (res["attribution"], a)):
        if got != want:
            return fail(f"recomputed {want} != reported {got}")
    if res.get("external_replications") != 0:
        return fail("external replication claimed")
    print(f"flags R1={R1} R2={R2} R3={R3} R4={R4} -> {v} | {a}")
    print("HO55 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
