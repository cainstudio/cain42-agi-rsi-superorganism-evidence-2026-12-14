#!/usr/bin/env python3
"""Standalone verifier for RSI-RGD-5 (imports no CAIN code). Recomputes per-arm wrong totals, mean
selection ops, every sign test, the Holm adjustment, the flags and the verdict from the raw rows;
checks label counts, short-probe floor, op accounting, prereg binding and SHA256SUMS."""
import hashlib, json, math, pathlib, statistics as st, sys
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
REG = ("MIXED", "MIDBAND", "LONGBAND")
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n
def holm(ps):
    order = sorted(ps, key=lambda k: ps[k]); m = len(ps); out = {}; run = 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out
pre_raw = (D / "RSI_RGD5_PREREGISTRATION.json").read_bytes(); pre = json.loads(pre_raw)
res = json.loads((D / "RSI_RGD5_RESULTS.json").read_text())
check("prereg sha bound", hashlib.sha256(pre_raw).hexdigest() == res["prereg_sha256"])
if (D / "SHA256SUMS.txt").exists():
    for line in (D / "SHA256SUMS.txt").read_text().splitlines():
        h, f = line.split(maxsplit=1)
        check(f"sha256 {f}", hashlib.sha256((D / f).read_bytes()).hexdigest() == h)
ARMS = tuple(pre["design"]["arms"]); rows = res["rows"]
size = lambda r: r["bat_short"] + r["bat_mid"] + r["bat_long"]
check("arm set", sorted({r["arm"] for r in rows}) == sorted(ARMS))
check("probe counts", all(abs(size(r) - r["labels"]) < 1e-9 and r["labels"] == (32 if r["arm"] == "S8_RAND24" else 16) for r in rows))
check(">=8 short", all(r["bat_short"] >= 8 for r in rows))
check("fixed arms charge labels only", all(r["select_ops"] == r["labels"] for r in rows if r["arm"] in ("S8_RAND8", "S8_RAND24")))
check("selected arms charge ops", all(r["select_ops"] > 32 for r in rows if r["arm"] not in ("S8_RAND8", "S8_RAND24")))
check("reuse never own run (declared)", "never its own" in pre["design"]["reuse_rule"])
P, A_ = {}, {}
for reg in REG:
    R = [r for r in rows if r["regime"] == reg]; A = res["analysis"][reg]; A_[reg] = A
    d = {(r["key"], r["arm"]): r["wrong"] for r in R}; keys = sorted({k for k, _ in d})
    check(f"{reg} n_tasks", len(keys) == A["n_tasks"] == pre["design"]["n_test"])
    for a in ARMS:
        check(f"{reg} wrong {a}", sum(d[(k, a)] for k in keys) == A["wrong"][a])
        check(f"{reg} ops {a}", abs(round(st.fmean(r["select_ops"] for r in R if r["arm"] == a), 1) - A["select_ops_mean"][a]) < 1e-9)
    for n, (bt, wr) in pre["design"]["contrasts"].items():
        b = sum(1 for k in keys if d[(k, bt)] < d[(k, wr)]); c = sum(1 for k in keys if d[(k, bt)] > d[(k, wr)])
        P[(reg, n)] = sign_p(b, c); g = A["contrasts"][n]
        check(f"{reg} {n}", g["b"] == b and g["c"] == c and abs(g["p_one_sided"] - sign_p(b, c)) < 1e-12)
hp = holm({"F1": P[("MIDBAND", "F1")], "F3": P[("MIXED", "F3")]})
check("holm", all(abs(hp[k] - res["holm"][k]) < 1e-12 for k in hp))
md, mx = A_["MIDBAND"], A_["MIXED"]
F = {"F1": hp["F1"] < 0.05,
     "F2": md["wrong"]["REUSE_C48"] <= 1.10 * md["wrong"]["RESID_B3200_C48"] and md["select_ops_mean"]["REUSE_C48"] <= 0.60 * md["select_ops_mean"]["RESID_B3200_C48"],
     "F3": hp["F3"] < 0.05,
     "F4": mx["wrong"]["REUSE_C48"] <= 1.10 * mx["wrong"]["RESID_B3200_C48"] and mx["select_ops_mean"]["REUSE_C48"] <= 0.60 * mx["select_ops_mean"]["RESID_B3200_C48"]}
for k, v in F.items(): check(f"flag {k}", v == res["flags"][k])
v = "CAP_DIAGNOSIS_SUPPORTED" if all(F.values()) else "PARTIAL" if F["F1"] else "NOT_SUPPORTED"
check("verdict", v == res["verdict"])
check("status line", res["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
check("model calls 0", res["model_calls"] == 0)
print("VERDICT", v, "| FAILED" if fails else "| ALL PASS", len(fails))
sys.exit(1 if fails else 0)
