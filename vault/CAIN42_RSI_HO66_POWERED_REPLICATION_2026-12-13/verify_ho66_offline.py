#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-HO-66 (powered replication of HO-65).

Recomputes every mean, paired sign test, mean paired difference and 95% CI, the two primary
flags (Bonferroni alpha 0.025 each) and the verdict from the raw rows; checks the task/arm
grid, headroom, rejection arithmetic, battery sizes, control cost/composition, disjointness.
Exit 0 = VERIFIED, 1 = FAILED.
"""
import hashlib, json, math, pathlib, statistics as st, sys

HERE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
POL = ("MID", "RAND", "PREFIX", "CAT", "CATCTRL", "SEQCAT", "SEQCTRL")
ARMS = tuple(f"{p}_{b}" for b in (8, 16) for p in POL)
ALPHA = 0.025


def fail(m):
    print("FAIL:", m); print("HO66 VERIFY FAILED"); return 1


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    res = json.loads((HERE / "RSI_HO66_RESULTS.json").read_text())
    pb = (HERE / "RSI_HO66_PREREGISTRATION.json").read_bytes(); pre = json.loads(pb)
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]: return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS: return fail("status")
    if set(pre["hypotheses"]) != {"R1", "R2", "DISJOINT"} or pre["design"]["arms"] != list(ARMS): return fail("design")
    if res.get("external_replications") != 0: return fail("external replications")
    rows = res["raw_rows"]; by = {}
    for r in rows: by.setdefault(r["task"], {})[r["arm"]] = r
    ts = sorted(by)
    if len(ts) != pre["design"]["tasks"] or len(rows) != len(ts) * len(ARMS): return fail("grid")
    if [by[t][ARMS[0]]["key"] for t in ts] != res["keys"] or len(set(res["keys"])) != len(ts): return fail("keys")
    for t in ts:
        nn = by[t][ARMS[0]]["near_n"]
        if nn < 8 or set(by[t]) != set(ARMS): return fail("headroom/arms")
        for a in ARMS:
            r = by[t][a]
            if r["near_n"] != nn or r["overlap"] != 0 or not 0 <= r["n_rejected"] <= nn: return fail("row")
            if abs(r["rejection_rate"] - r["n_rejected"] / nn) > 1e-12: return fail("arith")
            if r["battery_size"] != int(a.split("_")[1]): return fail("size")
        for B in (8, 16):
            for x, y in (("CAT", "CATCTRL"), ("SEQCAT", "SEQCTRL")):
                rx, ry = by[t][f"{x}_{B}"], by[t][f"{y}_{B}"]
                if rx["select_ops"] != ry["select_ops"] or (rx["bat_short"], rx["bat_mid"]) != (ry["bat_short"], ry["bat_mid"]):
                    return fail("control cost/composition")
            if by[t][f"MID_{B}"]["bat_mid"] != B: return fail("MID")
    R = lambda t, a: by[t][a]["rejection_rate"]

    def pair(a1, a2):
        d = [R(t, a1) - R(t, a2) for t in ts]
        b = sum(1 for x in d if x > 0); c = sum(1 for x in d if x < 0)
        m, sd = st.fmean(d), st.stdev(d); h = 1.959964 * sd / math.sqrt(len(d))
        return {"b": b, "c": c, "p": sp(b, c), "mean_diff": m, "ci95": [m - h, m + h]}
    s = res["stats"]
    for a in ARMS:
        if abs(st.fmean(R(t, a) for t in ts) - s["mean_rejection"][a]) > 1e-12: return fail(f"mean {a}")
    for k, (x, y) in {"R1_seq8_vs_mid8": ("SEQCAT_8", "MID_8"), "R2_seq16_vs_mid16": ("SEQCAT_16", "MID_16"),
                      "seq8_vs_cat8": ("SEQCAT_8", "CAT_8"), "seq8_vs_ctrl8": ("SEQCAT_8", "SEQCTRL_8"),
                      "seq8_vs_mid16": ("SEQCAT_8", "MID_16"), "cat16_vs_mid16": ("CAT_16", "MID_16")}.items():
        q, ref = pair(x, y), s[k]
        if (q["b"], q["c"]) != (ref["b"], ref["c"]) or abs(q["p"] - ref["p"]) > 1e-12 or \
           abs(q["mean_diff"] - ref["mean_diff"]) > 1e-12 or any(abs(u - v) > 1e-12 for u, v in zip(q["ci95"], ref["ci95"])):
            return fail(f"pair {k}")
    F = {"DISJOINT": True, "R1": pair("SEQCAT_8", "MID_8")["p"] < ALPHA, "R2": pair("SEQCAT_16", "MID_16")["p"] < ALPHA}
    if F != res["flags"]: return fail("flags")
    v = ("REPLICATED_BOTH" if F["R1"] and F["R2"] else "REPLICATED_8_ONLY" if F["R1"]
         else "REPLICATED_16_ONLY" if F["R2"] else "NOT_REPLICATED")
    if v != res["verdict"]: return fail("verdict")
    for k in ("R1_seq8_vs_mid8", "R2_seq16_vs_mid16"):
        print(k, {x: (round(y, 5) if isinstance(y, float) else y) for x, y in s[k].items() if x != "ci95"}, "ci95", [round(z, 4) for z in s[k]["ci95"]])
    print("flags", F, "VERDICT", v); print("HO66 VERIFIED"); return 0


if __name__ == "__main__":
    sys.exit(main())
