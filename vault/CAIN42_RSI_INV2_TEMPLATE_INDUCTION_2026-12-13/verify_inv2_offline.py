#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-INV-2 (residual-driven template induction)."""
import hashlib, json, math, pathlib, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("BASE", "INDUCED", "SUPPLIED", "RANDOM", "ABLATE")
FAMILIES = ("GATED_SCALE", "GATED_NEG", "GATED_SHIFT", "PLAIN_SCALE")

def fail(m):
    print("FAIL:", m); print("INV2 VERIFY FAILED"); return 1

def main():
    res = json.loads((HERE / "INV2_RESULTS.json").read_text())
    pre = json.loads((HERE / "INV2_PREREGISTRATION.json").read_text())
    dev = json.loads((HERE / "INV2_DEV.json").read_text())
    if hashlib.sha256((HERE / "INV2_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if len(pre["held_seeds"]) != 12 or pre["families"] != list(FAMILIES):
        return fail("design")
    rows = res["raw_rows"]
    if len(rows) != 96:
        return fail("row count")
    if {r["seed"] for r in rows} != set(pre["held_seeds"]):
        return fail("seed set")
    if {r["true"] for r in rows} != set(FAMILIES):
        return fail("families")
    if sum(r["fp"] for r in rows) != 0:
        return fail("fp")
    for a in ARMS:
        if abs(st.fmean(r[a] for r in rows) - res["mean"][a]) > 1e-12:
            return fail(f"mean {a}")
    w = l = 0
    for s in pre["held_seeds"]:
        va = st.fmean(r["INDUCED"] for r in rows if r["seed"] == s)
        vb = st.fmean(r["RANDOM"] for r in rows if r["seed"] == s)
        if va > vb: w += 1
        elif va < vb: l += 1
    n = w + l
    p = 1.0 if n == 0 else sum(math.comb(n, k) for k in range(w, n + 1)) / 2 ** n
    if {"wins": w, "losses": l, "p": p} != res["sign"]["H5"]:
        return fail("sign H5")
    ci = st.fmean(r["ops_INDUCED"] for r in rows)
    cs = st.fmean(r["ops_SUPPLIED"] for r in rows)
    F = {"H1": res["mean"]["BASE"] <= 0.10, "H2": res["mean"]["INDUCED"] >= 0.90,
         "H3": res["mean"]["INDUCED"] >= res["mean"]["SUPPLIED"] - 0.05,
         "H4": dev["accuracy"] == 1.0,
         "H5": res["mean"]["INDUCED"] > res["mean"]["RANDOM"] and p < 0.05,
         "H6": ci <= 4.0 * cs}
    if F != res["flags"]:
        return fail(f"flags {F} != {res['flags']}")
    verdict = ("TEMPLATE_INDUCTION_SUPPORTED" if all(F.values()) else
               "PARTIAL" if F["H1"] and F["H2"] and F["H4"] else "NOT_SUPPORTED")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != {res['verdict']}")
    exact = sum(1 for r in rows if r["selected"] == r["true"])
    print("rows", len(rows), "template-correct", exact, "/", len(rows), "fp 0")
    print("means", {a: round(res["mean"][a], 4) for a in ARMS})
    print("ops", {"INDUCED": round(ci, 1), "SUPPLIED": round(cs, 1)})
    print("sign H5", {"wins": w, "losses": l, "p": p}, "dev acc", dev["accuracy"])
    print("flags", F, "VERDICT", verdict)
    print("INV2 VERIFIED")
    return 0

if __name__ == "__main__":
    sys.exit(main())
