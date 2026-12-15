#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-INV-3 (active boundary identification)."""
import hashlib, json, math, pathlib, statistics as st, sys
HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

def fail(m):
    print("FAIL:", m); print("INV3 VERIFY FAILED"); return 1

def main():
    res = json.loads((HERE / "INV3_RESULTS.json").read_text())
    pre = json.loads((HERE / "INV3_PREREGISTRATION.json").read_text())
    if hashlib.sha256((HERE / "INV3_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    rows = res["raw_rows"]
    if len(rows) != 96 or len(pre["held_seeds"]) != 12:
        return fail("row/seed count")
    if {r["seed"] for r in rows} != set(pre["held_seeds"]):
        return fail("seeds")
    amb = [r for r in rows if r["candidates"] > 1]
    unamb = [r for r in rows if r["candidates"] == 1]
    if len(amb) != res["n_ambiguous"] or len(unamb) != res["n_unambiguous"]:
        return fail("ambiguity counts")
    def rate(rs, a): return st.fmean(r[a] for r in rs) if rs else float("nan")
    def sign(rs, a, b):
        w = sum(1 for r in rs if r[a] > r[b]); l = sum(1 for r in rs if r[a] < r[b])
        n = w + l
        return {"wins": w, "losses": l,
                "p": 1.0 if n == 0 else sum(math.comb(n, k) for k in range(w, n + 1)) / 2 ** n}
    for a in ("passive", "active", "active_r", "oracle", "ablate"):
        if abs(rate(rows, a) - res["overall"][a]) > 1e-12:
            return fail(f"mean {a}")
    s1, s3 = sign(amb, "active", "passive"), sign(rows, "active", "active_r")
    if s1 != res["ambiguous"]["sign"]:
        return fail("sign H1")
    mq = st.fmean(r["queries"] for r in rows)
    if abs(mq - res["mean_queries"]) > 1e-12:
        return fail("queries")
    F = {"H1": bool(amb) and s1["p"] < 0.05 and rate(amb, "active") > rate(amb, "passive"),
         "H2": rate(rows, "active") >= 0.95,
         "H3": s3["p"] < 0.05 and rate(rows, "active") > rate(rows, "active_r"),
         "H4": mq <= 3,
         "H5": (not unamb) or rate(unamb, "active") >= rate(unamb, "passive") - 0.01}
    if F != res["flags"]:
        return fail(f"flags {F} != {res['flags']}")
    verdict = ("ACTIVE_IDENTIFIABILITY_SUPPORTED" if all(F.values()) else
               "PARTIAL" if F["H1"] and F["H2"] and F["H4"] else "NOT_SUPPORTED")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != {res['verdict']}")
    print("rows", len(rows), "ambiguous", len(amb), "unambiguous", len(unamb))
    print("overall", {a: round(res["overall"][a], 4) for a in res["overall"]})
    print("ambiguous", {"passive": round(rate(amb, "passive"), 4), "active": round(rate(amb, "active"), 4),
                        "active_r": round(rate(amb, "active_r"), 4), "sign": s1})
    print("mean queries", round(mq, 3), "flags", F, "VERDICT", verdict)
    print("INV3 VERIFIED")
    return 0

if __name__ == "__main__":
    sys.exit(main())
