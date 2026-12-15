#!/usr/bin/env python3
"""Standalone verifier for RSI-RGD-2 (imports no CAIN code). Recomputes per-arm wrong-accept
totals, near-miss rejection means, every sign test, the flags and the verdict from the raw
rows; checks battery composition (8 short probes in every S8_* arm, 16 probes everywhere),
the learned weights, prereg binding and SHA256SUMS."""
import hashlib, json, math, pathlib, statistics as st, sys
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
REG = ("MIDBAND", "LONGBAND", "MIXED")
ARMS = ("SHORT16", "S8_RAND8", "S8_REGION8", "S8_NOPRUNE8", "S8_BAND8", "MID16", "LONG16")
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n
pre_raw = (D / "RSI_RGD2_PREREGISTRATION.json").read_bytes()
res = json.loads((D / "RSI_RGD2_RESULTS.json").read_text())
check("prereg sha bound", hashlib.sha256(pre_raw).hexdigest() == res["prereg_sha256"])
if (D / "SHA256SUMS.txt").exists():
    for line in (D / "SHA256SUMS.txt").read_text().splitlines():
        h, f = line.split(maxsplit=1)
        check(f"sha256 {f}", hashlib.sha256((D / f).read_bytes()).hexdigest() == h)
rows = res["rows"]
check("16 probes per battery", all(r["bat_short"] + r["bat_mid"] + r["bat_long"] == 16 for r in rows))
check("S8 arms keep 8 shorts", all(r["bat_short"] >= 8 for r in rows if r["arm"].startswith("S8_")))
check("wrong in 0..4", all(0 <= r["wrong"] <= 4 for r in rows))
for reg in REG:
    L = res["learned"][reg]
    w = [(c / a) if a else 0.0 for c, a in zip(L["counterexamples"], L["available"])]
    check(f"{reg} weights", all(abs(x - y) < 1e-12 for x, y in zip(w, L["weights"])))
P = {}
for reg in REG:
    R = [r for r in rows if r["regime"] == reg]
    A = res["analysis"][reg]
    d = {(r["key"], r["arm"]): r["wrong"] for r in R}
    keys = sorted({k for k, _ in d})
    check(f"{reg} n_tasks", len(keys) == A["n_tasks"] == 200)
    for a in ARMS:
        check(f"{reg} wrong {a}", sum(d[(k, a)] for k in keys) == A["wrong"][a])
        nr = st.fmean(r["n_rejected"] / r["near_n"] for r in R if r["arm"] == a)
        check(f"{reg} near {a}", abs(nr - A["near_rejection"][a]) < 1e-12)
    for name, bt, wr in (("REGION_vs_RAND", "S8_REGION8", "S8_RAND8"), ("REGION_vs_SHORT16", "S8_REGION8", "SHORT16"),
                         ("REGION_vs_NOPRUNE", "S8_REGION8", "S8_NOPRUNE8"), ("BAND_vs_REGION", "S8_BAND8", "S8_REGION8")):
        b = sum(1 for k in keys if d[(k, bt)] < d[(k, wr)]); c = sum(1 for k in keys if d[(k, bt)] > d[(k, wr)])
        P[(reg, name)] = sign_p(b, c)
        check(f"{reg} {name}", A[name]["b"] == b and A[name]["c"] == c and abs(A[name]["p_one_sided"] - sign_p(b, c)) < 1e-12)
F = {"GATE": all(res["analysis"][r]["wrong"]["SHORT16"] >= 50 for r in REG),
     "A1": all(P[(r, "REGION_vs_RAND")] < 0.05 for r in ("MIDBAND", "LONGBAND")),
     "A2": all(P[(r, "REGION_vs_SHORT16")] < 0.05 for r in REG),
     "A3": P[("MIXED", "REGION_vs_RAND")] < 0.05}
for k, v in F.items():
    check(f"flag {k}", v == res["flags"][k])
v = ("ADDITIVE_REGION_SUPPORTED" if all(F.values()) else "HEADROOM_FAILED" if not F["GATE"]
     else "PARTIAL" if F["A1"] or F["A2"] else "NOT_SUPPORTED")
check("verdict", v == res["verdict"])
check("status line", res["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
check("model calls 0", res["model_calls"] == 0)
print("VERDICT", v, "| FAILED" if fails else "| ALL PASS", len(fails))
sys.exit(1 if fails else 0)
