#!/usr/bin/env python3
"""Standalone verifier for RSI-RGD-1. Imports no CAIN code. Recomputes every per-arm mean,
sign test, flag, the gate and the verdict from the exported rows; checks the per-row identity
rejection_rate = n_rejected / near_n; checks the learned weights against the reported
counterexample counts and the pruning rule; checks prereg binding and SHA256SUMS."""
import hashlib, json, math, pathlib, statistics as st, sys

D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
REG = ("MIDBAND", "LONGBAND")
ARMS = ("SHORT", "MID", "LONG", "RAND", "REGION", "REGION_SHUF", "ORACLE_BAND", "ORACLE")
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n

pre_raw = (D / "RSI_RGD1_PREREGISTRATION.json").read_bytes()
res = json.loads((D / "RSI_RGD1_RESULTS.json").read_text())
check("prereg sha bound", hashlib.sha256(pre_raw).hexdigest() == res["prereg_sha256"])
pre = json.loads(pre_raw)
sums = D / "SHA256SUMS.txt"
if sums.exists():
    for line in sums.read_text().splitlines():
        h, f = line.split(maxsplit=1)
        check(f"sha256 {f}", hashlib.sha256((D / f).read_bytes()).hexdigest() == h)
rows = res["rows"]
check("rate identity", all(abs(r["rejection_rate"] - r["n_rejected"] / r["near_n"]) < 1e-12 and r["near_n"] >= 8 for r in rows))
for reg in REG:
    lw = res["learned"][reg]["curve"]["8"]
    w = [(c / a) if a else 0.0 for c, a in zip(lw["counterexamples"], lw["available"])]
    check(f"{reg} weights recompute", all(abs(x - y) < 1e-12 for x, y in zip(w, lw["weights"])))
    m = max(w)
    check(f"{reg} prune rule", res["learned"][reg]["pruned"] == [x if (m > 0 and x >= 0.25 * m) else 0.0 for x in w])
    check(f"{reg} shuffled is a permutation", sorted(res["learned"][reg]["shuffled"]) == sorted(w))
mean, pairs = {}, {}
for reg in REG:
    R = {(r["key"], r["arm"]): r["rejection_rate"] for r in rows if r["regime"] == reg and not r["arm"].startswith("CURVE_")}
    keys = sorted({k for k, _ in R})
    A = res["analysis"][reg]
    check(f"{reg} n_tasks", len(keys) == A["n_tasks"] == res["scans"][reg]["n_test"])
    mean[reg] = {a: st.fmean(R[(k, a)] for k in keys) for a in ARMS}
    for a in ARMS:
        check(f"{reg} mean {a}", abs(mean[reg][a] - A["mean_rejection"][a]) < 1e-12)
    for a1, a2, name in (("REGION", "RAND", "REGION_vs_RAND"), ("REGION", "REGION_SHUF", "REGION_vs_SHUF")):
        b = sum(1 for k in keys if R[(k, a1)] > R[(k, a2)])
        c = sum(1 for k in keys if R[(k, a1)] < R[(k, a2)])
        pairs[(reg, name)] = sign_p(b, c)
        check(f"{reg} {name}", A[name]["b"] == b and A[name]["c"] == c and abs(A[name]["p_one_sided"] - sign_p(b, c)) < 1e-12)
    for n in ("1", "2", "4", "8"):
        cv = st.fmean(r["rejection_rate"] for r in rows if r["regime"] == reg and r["arm"] == f"CURVE_{n}")
        check(f"{reg} curve {n}", abs(cv - res["learning_curve"][reg][n]) < 1e-12)
best = max(min(mean[r][a] for r in REG) for a in ("SHORT", "MID", "LONG", "RAND"))
F = {"H1": all(pairs[(r, "REGION_vs_RAND")] < 0.05 for r in REG),
     "H2": all(mean[r]["REGION"] >= 0.9 * mean[r]["ORACLE_BAND"] for r in REG),
     "H3": min(mean[r]["REGION"] for r in REG) > best,
     "H4": all(pairs[(r, "REGION_vs_SHUF")] < 0.05 for r in REG),
     "GATE": all(res["scans"][r]["n_test"] >= 150 for r in REG) and all(mean[r]["SHORT"] == 0 for r in REG)
             and mean["LONGBAND"]["MID"] == 0}
for k, v in F.items():
    check(f"flag {k}", v == res["flags"][k])
v = ("REGION_DISCOVERY_SUPPORTED" if F["GATE"] and all(F[h] for h in ("H1", "H2", "H3", "H4"))
     else "PARTIAL" if F["GATE"] and F["H1"] and F["H3"] else "NOT_SUPPORTED")
check("verdict", v == res["verdict"])
check("status line", res["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
check("model calls 0", res["model_calls"] == 0)
print("VERDICT", v, "| FAILED" if fails else "| ALL PASS", len(fails))
sys.exit(1 if fails else 0)
