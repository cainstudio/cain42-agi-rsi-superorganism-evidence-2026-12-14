#!/usr/bin/env python3
"""Zero-CAIN offline verifier for RSI-PGI-5R. Stdlib only. Recomputes pooled and per-harvest means,
sign tests, P1/P2 and the verdict from raw rows; re-derives U/W priors from each harvest; checks
row identities and the prereg hash binding."""
import hashlib, json, math, pathlib, statistics as st, sys
D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and pathlib.Path(sys.argv[1]).is_dir() else pathlib.Path(__file__).parent
R = json.loads((D / "RSI_PGI5R_RESULTS.json").read_text())
ARMS = ("SHORT", "RAND", "MID", "LONG", "U", "W", "U16", "W16")
fails = []
def ck(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n
ck("prereg binds", hashlib.sha256((D / "RSI_PGI5R_PREREGISTRATION.json").read_bytes()).hexdigest() == R["prereg_sha256"])
rows = R["raw_rows"]
ck("identity rejection", all(abs(r["rejection_rate"] - r["n_rejected"] / r["near_n"]) < 1e-12 for r in rows))
ck("16 probes", all(len(r["battery"]) == 16 == len(r["battery_lengths"]) for r in rows))
by = {}
for r in rows: by.setdefault(r["gid"], {})[r["arm"]] = r
ck("1600 tasks x 8 arms, 4 harvests x 400", len(by) == 1600 and all(set(v) == set(ARMS) for v in by.values())
   and all(sum(1 for k in by if k.startswith(f"{h}|")) == 400 for h in range(4)))
ck("SHORT and MID reject 0 (construction)", all(v["SHORT"]["n_rejected"] == 0 == v["MID"]["n_rejected"] for v in by.values()))
S = R["stats"]
mean = {a: st.fmean(v[a]["rejection_rate"] for v in by.values()) for a in ARMS}
ck("pooled means", all(abs(mean[a] - S["mean_rejection"][a]) < 1e-12 for a in ARMS))
def pair(sub, a, b):
    bb = sum(1 for v in sub.values() if v[a]["rejection_rate"] > v[b]["rejection_rate"])
    cc = sum(1 for v in sub.values() if v[a]["rejection_rate"] < v[b]["rejection_rate"])
    return bb, cc, sp(bb, cc)
for n, (a, b) in {"W_vs_U": ("W", "U"), "W_vs_LONG": ("W", "LONG"), "U_vs_LONG": ("U", "LONG")}.items():
    bb, cc, p = pair(by, a, b)
    ck(f"pair {n}", bb == S["pairs"][n]["b"] and cc == S["pairs"][n]["c"] and math.isclose(p, S["pairs"][n]["p"], rel_tol=1e-9))
P1 = pair(by, "W", "U")[2] < 0.05
nge = 0
for h, hm in enumerate(S["per_harvest"]):
    sub = {k: v for k, v in by.items() if k.startswith(f"{h}|")}
    mW = st.fmean(v["W"]["rejection_rate"] for v in sub.values()); mU = st.fmean(v["U"]["rejection_rate"] for v in sub.values())
    ck(f"harvest {h} means", math.isclose(mW, hm["W"], abs_tol=1e-12) and math.isclose(mU, hm["U"], abs_tol=1e-12))
    nge += mW >= mU
    recs = R["harvests"][h]["harvest_records"]; pr = R["harvests"][h]["priors"]
    ck(f"harvest {h} priors re-derive", pr["U"] == ([x for r in recs for x in r["cex_lengths"]] or [1])
       and pr["W"] == ([r["cex_lengths"] for r in recs if r["cex_lengths"]] or [[1]]))
    ck(f"harvest {h} wrong accepts", hm["wrong_accepts"] == sum(r["wrong"] for r in recs))
GATE = len(by) >= 1600 and all(h["wrong_accepts"] >= 20 for h in S["per_harvest"])
F = {"GATE": GATE, "P1": P1, "P2": nge >= 3}
ck("flags", F == R["flags"])
v = "GATE_FAILED" if not GATE else ("WEIGHTING_EFFECT_REPLICATED" if F["P1"] and F["P2"] else "WEIGHTING_EFFECT_NOT_REPLICATED")
ck("verdict", v == R["verdict"])
ck("status line", R["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
ck("model_calls == 0", R["model_calls"] == 0)
print("RESULT", "PASS" if not fails else f"FAIL {len(fails)}", "verdict", v)
sys.exit(1 if fails else 0)
