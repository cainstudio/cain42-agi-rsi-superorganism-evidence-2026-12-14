#!/usr/bin/env python3
"""Standalone verifier for RSI-RGD-4 (imports no CAIN code). Recomputes per-arm wrong-accept totals,
mean selection ops, every sign test, the Holm-corrected flags and the verdict from the raw rows;
checks label counts (16 per arm, 32 for S8_RAND24), >=8 short probes per arm, that fixed arms
charge only their labels, that selected arms charge search, prereg binding and SHA256SUMS."""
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
pre_raw = (D / "RSI_RGD4_PREREGISTRATION.json").read_bytes()
pre = json.loads(pre_raw)
res = json.loads((D / "RSI_RGD4_RESULTS.json").read_text())
check("prereg sha bound", hashlib.sha256(pre_raw).hexdigest() == res["prereg_sha256"])
if (D / "SHA256SUMS.txt").exists():
    for line in (D / "SHA256SUMS.txt").read_text().splitlines():
        h, f = line.split(maxsplit=1)
        if f in ("SHA256SUMS.txt",): continue
        check(f"sha256 {f}", hashlib.sha256((D / f).read_bytes()).hexdigest() == h)
ARMS = tuple(pre["design"]["arms"])
SELECTED = [a for a in ARMS if a not in ("S8_RAND8", "S8_RAND24")]
rows = res["rows"]
size = lambda r: r["bat_short"] + r["bat_mid"] + r["bat_long"]
check("arm set", sorted({r["arm"] for r in rows}) == sorted(ARMS))
check("probe counts", all(size(r) == r["labels"] == (32 if r["arm"] == "S8_RAND24" else 16) for r in rows))
check(">=8 short per arm", all(r["bat_short"] >= 8 for r in rows))
check("fixed arms charge labels only", all(r["select_ops"] == r["labels"] for r in rows if r["arm"] in ("S8_RAND8", "S8_RAND24")))
check("selected arms charge search", all(r["select_ops"] > 32 for r in rows if r["arm"] in SELECTED))
check("reuse never uses own run (declared)", "never its own" in pre["design"]["reuse_rule"])
P, D_ = {}, {}
for reg in REG:
    R = [r for r in rows if r["regime"] == reg]
    A = res["analysis"][reg]
    d = {(r["key"], r["arm"]): r["wrong"] for r in R}
    keys = sorted({k for k, _ in d})
    check(f"{reg} n_tasks", len(keys) == A["n_tasks"] == pre["design"]["n_test"])
    for a in ARMS:
        check(f"{reg} wrong {a}", sum(d[(k, a)] for k in keys) == A["wrong"][a])
        ops = st.fmean(r["select_ops"] for r in R if r["arm"] == a)
        check(f"{reg} ops {a}", abs(round(ops, 1) - A["select_ops_mean"][a]) < 1e-9)
    D_[reg] = A
    for name, (bt, wr) in pre["design"]["contrasts"].items():
        b = sum(1 for k in keys if d[(k, bt)] < d[(k, wr)]); c = sum(1 for k in keys if d[(k, bt)] > d[(k, wr)])
        P[(reg, name)] = sign_p(b, c)
        got = A["contrasts"][name]
        check(f"{reg} {name}", got["b"] == b and got["c"] == c and abs(got["p_one_sided"] - sign_p(b, c)) < 1e-12)
m = D_["MIXED"]
conf = pre["design"]["confirmatory"]
hp = holm({k: P[("MIXED", k)] for k in conf})
check("holm", all(abs(hp[k] - res["holm"][k]) < 1e-12 for k in conf))
F = {k: hp[k] < 0.05 for k in conf}
W, O = m["wrong"], m["select_ops_mean"]
F["E2"] = W["ES_C16"] <= 1.10 * W["RESID_B3200_C48"] and O["ES_C16"] <= 0.75 * O["RESID_B3200_C48"]
F["E4"] = W["REUSE_C16"] <= 1.15 * W["RESID_B3200_C48"] and O["REUSE_C16"] <= 0.40 * O["RESID_B3200_C48"]
for k, v in F.items():
    check(f"flag {k}", v == res["flags"][k])
F = {k: F[k] for k in ("E1", "E2", "E3", "E4")}
v = ("AMORTIZED_SELECTION_SUPPORTED" if all(F.values())
     else "PARTIAL" if ((F["E1"] and F["E2"]) or (F["E3"] and F["E4"])) else "NOT_SUPPORTED")
check("verdict", v == res["verdict"])
check("status line", res["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
check("model calls 0", res["model_calls"] == 0)
print("VERDICT", v, "| FAILED" if fails else "| ALL PASS", len(fails))
sys.exit(1 if fails else 0)
