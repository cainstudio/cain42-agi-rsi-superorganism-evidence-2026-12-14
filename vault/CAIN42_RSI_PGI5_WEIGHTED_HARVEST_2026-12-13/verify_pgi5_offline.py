#!/usr/bin/env python3
"""Zero-CAIN offline verifier for RSI-PGI-5. Stdlib only.

Recomputes from raw rows, per family: every mean rejection, long-probe fraction, replay count,
sign test; the Holm adjustment over {LB W>U, SI W>RAND, LB W>RAND}; every flag; the verdict.
Checks rejection = n_rejected/|N|, K=16, SHORT and MID reject 0 on LB, SHORT rejects 0 on SI,
priors U/U16 == pooled harvest and W/W16 == per-accept lists, and the prereg hash binding.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and pathlib.Path(sys.argv[1]).is_dir() else pathlib.Path(__file__).parent
R = json.loads((D / "RSI_PGI5_RESULTS.json").read_text())
ARMS = ("SHORT", "RAND", "MID", "LONG", "U", "W", "U16", "W16")
fails = []


def ck(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def holm(ps):
    order = sorted(ps, key=lambda k: ps[k])
    out, m, prev = {}, len(ps), 0.0
    for i, k in enumerate(order):
        prev = min(1.0, max(prev, ps[k] * (m - i)))
        out[k] = prev
    return out


ck("prereg_sha256 binds", hashlib.sha256((D / "RSI_PGI5_PREREGISTRATION.json").read_bytes()).hexdigest() == R["prereg_sha256"])
rows = R["raw_rows"]
ck("identity rejection", all(abs(r["rejection_rate"] - r["n_rejected"] / r["near_n"]) < 1e-12 for r in rows))
ck("16 probes, lengths per probe", all(len(r["battery"]) == 16 == len(r["battery_lengths"]) for r in rows))
ck("battery band consistent with lengths", all(
    all((s == "short") == (L <= 3) and (s == "mid") == (4 <= L <= 9) and (s == "long") == (L >= 40)
        for (s, _i), L in zip(r["battery"], r["battery_lengths"])) for r in rows))
P = {}
for fam in ("SI", "LB"):
    by = {}
    for r in rows:
        if r["family"] == fam:
            by.setdefault(r["task_id"], {})[r["arm"]] = r
    S = R["stats"]["families"][fam]
    ck(f"{fam}: 480 tasks x 8 arms", len(by) == 480 and all(set(v) == set(ARMS) for v in by.values()))
    zero = ("SHORT", "MID") if fam == "LB" else ("SHORT",)
    ck(f"{fam}: construction zero arms {zero}", all(v[a]["n_rejected"] == 0 for v in by.values() for a in zero))
    mean = {a: st.fmean(v[a]["rejection_rate"] for v in by.values()) for a in ARMS}
    ck(f"{fam}: means", all(abs(mean[a] - S["mean_rejection"][a]) < 1e-12 for a in ARMS))
    lf = {a: st.fmean(sum(1 for L in v[a]["battery_lengths"] if L >= 40) / 16 for v in by.values()) for a in ARMS}
    ck(f"{fam}: long fractions", all(abs(lf[a] - S["battery_long_frac"][a]) < 1e-12 for a in ARMS))
    ck(f"{fam}: replay counts", {a: sum(v[a]["wrong_accept_replay"] for v in by.values()) for a in ARMS} == S["replay_wrong_accepts"])
    for n, (a, b) in {"W_vs_U": ("W", "U"), "W_vs_RAND": ("W", "RAND"), "W16_vs_U16": ("W16", "U16"),
                      "W_vs_LONG": ("W", "LONG"), "W_vs_MID": ("W", "MID")}.items():
        bb = sum(1 for v in by.values() if v[a]["rejection_rate"] > v[b]["rejection_rate"])
        cc = sum(1 for v in by.values() if v[a]["rejection_rate"] < v[b]["rejection_rate"])
        ok = bb == S["pairs"][n]["b"] and cc == S["pairs"][n]["c"] and abs(sign_p(bb, cc) - S["pairs"][n]["p"]) <= 1e-9 * max(1e-300, sign_p(bb, cc)) + 1e-300
        ck(f"{fam}: pair {n}", ok)
        P[(fam, n)] = sign_p(bb, cc)
    recs = R["families"][fam]["harvest_records"]
    pr = R["families"][fam]["priors"]
    pooled = [x for r in recs for x in r["cex_lengths"]]
    ck(f"{fam}: U prior == pooled harvest", pr["U"] == (pooled or [1]))
    ck(f"{fam}: U16 prior == first 16", pr["U16"] == ([x for r in recs[:16] for x in r["cex_lengths"]] or [1]))
    ck(f"{fam}: W prior == per-accept lists", pr["W"] == ([r["cex_lengths"] for r in recs if r["cex_lengths"]] or [[1]]))
    ck(f"{fam}: W16 prior == per-accept lists, first 16", pr["W16"] == ([r["cex_lengths"] for r in recs[:16] if r["cex_lengths"]] or [[1]]))
    ck(f"{fam}: cex only on wrong accepts", all(r["wrong"] == 1 or not r["cex_lengths"] for r in recs))
    S["_mean"], S["_n"], S["_nn"], S["_wrong"] = mean, len(by), st.fmean(v["W"]["near_n"] for v in by.values()), sum(r["wrong"] for r in recs)
hp = holm({"SI_W_vs_RAND": P[("SI", "W_vs_RAND")], "LB_W_vs_RAND": P[("LB", "W_vs_RAND")], "LB_W_vs_U": P[("LB", "W_vs_U")]})
SI, LB = R["stats"]["families"]["SI"], R["stats"]["families"]["LB"]
F = {"GATE": all(x["_n"] >= 480 and x["_nn"] >= 12 and x["_wrong"] >= 20 for x in (SI, LB)),
     "H1": hp["LB_W_vs_U"] < 0.05, "H2": LB["_mean"]["W"] >= LB["_mean"]["LONG"] - 0.02,
     "H3": SI["_mean"]["W"] >= SI["_mean"]["U"] - 0.02, "H4": SI["_mean"]["W"] >= SI["_mean"]["MID"] - 0.05,
     "H5": hp["SI_W_vs_RAND"] < 0.05 and hp["LB_W_vs_RAND"] < 0.05}
ck("flags recompute", F == R["flags"])
if not F["GATE"]:
    v = "GATE_FAILED"
elif all(F[h] for h in ("H1", "H2", "H3", "H4", "H5")):
    v = "WEIGHTING_CLOSES_GAP"
elif F["H1"] and F["H3"]:
    v = "WEIGHTING_HELPS_PARTIAL"
else:
    v = "NOT_SUPPORTED"
ck("verdict recompute", v == R["verdict"])
ck("status line", R["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
ck("model_calls == 0", R["model_calls"] == 0)
print("RESULT", "PASS" if not fails else f"FAIL {len(fails)}", "verdict", v)
sys.exit(1 if fails else 0)
