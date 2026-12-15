#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-HO-56 (cross-family carry-over).
Recomputes C1-C4, the verdict, and the headroom ceiling (EMPTY first-half wrong
accepts / 48) from raw rows; checks prereg hash, seeds, arm order and starts.
Exit 0 = VERIFIED, exit 1 = FAILED."""
import hashlib, json, pathlib, random, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
def fail(m): print("FAIL:", m); print("HO56 VERIFY FAILED"); return 1
def boot(v, s, n=4000):
    g = random.Random(s); b = sorted(st.fmean(g.choice(v) for _ in v) for _ in range(n))
    return [round(b[int(0.025*n)], 6), round(b[int(0.975*n)-1], 6)]
def main():
    res = json.loads((HERE/"RSI_HO56_RESULTS.json").read_text())
    pb = (HERE/"RSI_HO56_PREREGISTRATION.json").read_bytes(); pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]: return fail("prereg sha")
    if res["status_line"] != STATUS or res["seeds"] != pre["seeds"]: return fail("status/seeds")
    if set(pre["hypotheses"]) != {"C1","C2","C3","C4"}: return fail("hypotheses")
    order = [(s,k) for s in pre["seeds"]["A"] for k in range(6)]
    tv = {(x["pos"], x["arm"]): x for x in res["raw_rows"] if x["family"] == "A"}
    for p,(s,k) in enumerate(order):
        for a in ("BASE","EMPTY","CARRY","CARRY_RAND"):
            if (tv[(p,a)]["seed"], tv[(p,a)]["idx"]) != (s,k): return fail("order")
            if tv[(p,a)]["true_ok"] and not tv[(p,a)]["accepted"]: return fail("true w/o accept")
    if tv[(0,"CARRY")]["battery_size"] != tv[(0,"BASE")]["battery_size"] + res["H_B_size"]: return fail("carry start")
    if tv[(0,"CARRY_RAND")]["battery_size"] != tv[(0,"CARRY")]["battery_size"]: return fail("rand carry volume")
    t = lambda p,a: float(tv[(p,a)]["true_ok"])
    d1 = [t(p,"CARRY")-t(p,"EMPTY") for p in range(48)]
    d2 = [t(p,"CARRY")-t(p,"CARRY_RAND") for p in range(48)]
    d3 = [t(p,"CARRY")-t(p,"EMPTY") for p in range(96)]
    mo = lambda a: st.fmean([tv[(p,a)]["ops"] for p in range(96)])
    c1, c2 = boot(d1, 20261561), boot(d2, 20261562)
    C = {"C1": st.fmean(d1) >= 0.05 and c1[0] > 0, "C2": st.fmean(d2) > 0 and c2[0] > 0,
         "C3": st.fmean(d3) >= -0.02, "C4": mo("CARRY") <= 3.0*mo("BASE")}
    v = "CARRYOVER_SUPPORTED" if (C["C1"] and C["C3"] and C["C4"]) else "CARRYOVER_NOT_SUPPORTED"
    if res["flags"] != C or res["verdict"] != v or res["C1_ci"] != c1 or res["C2_ci"] != c2: return fail("recompute mismatch")
    ceiling = sum(1 for p in range(48) if tv[(p,"EMPTY")]["accepted"] and not tv[(p,"EMPTY")]["true_ok"]) / 48
    print(f"flags {C} verdict {v}; headroom ceiling for C1 = {ceiling:.4f} (bar 0.05)")
    print("HO56 VERIFIED"); return 0
sys.exit(main())
