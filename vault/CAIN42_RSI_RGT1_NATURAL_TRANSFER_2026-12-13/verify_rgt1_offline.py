#!/usr/bin/env python3
"""Standalone verifier for RSI-RGT-1 (imports no CAIN code). Recomputes per-arm wrong-accept and solve
totals, every sign test, the flags and the verdict from the raw rows; checks label counts (8 for S8,
16 for the +8 arms, 32 for S8_RAND24), that fixed arms charge no selection compute and selected arms
do, task counts, the prereg binding, the seed rule and SHA256SUMS."""
import hashlib, json, math, pathlib, sys
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
ARMS = ("S8", "S8_RAND8", "S8_COMP8", "S8_DISAG8", "S8_RESID8", "S8_RAND24")
LAB = {"S8": 8, "S8_RAND24": 32}
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n
pre_raw = (D / "RSI_RGT1_PREREGISTRATION.json").read_bytes()
pre = json.loads(pre_raw)
res = json.loads((D / "RSI_RGT1_RESULTS.json").read_text())
check("prereg sha bound", hashlib.sha256(pre_raw).hexdigest() == res["prereg_sha256"])
if (D / "SHA256SUMS.txt").exists():
    for line in (D / "SHA256SUMS.txt").read_text().splitlines():
        h, f = line.split(maxsplit=1)
        check(f"sha256 {f}", hashlib.sha256((D / f).read_bytes()).hexdigest() == h)
rows = res["rows"]
check("label counts", all(r["labels"] == LAB.get(r["arm"], 16) for r in rows))
check("fixed arms charge no selection", all(r["select_ops"] == 0 for r in rows if r["arm"] in ("S8", "S8_RAND8", "S8_COMP8", "S8_RAND24")))
check("selected arms charge search", all(r["select_ops"] > 0 for r in rows if r["arm"] in ("S8_DISAG8", "S8_RESID8")))
base = pre["seed_base"]
P, A = {}, {}
for k in pre["design"]["k_train"]:
    R = [r for r in rows if r["k_train"] == k]
    seeds = sorted({r["seed"] for r in R})
    check(f"K{k} seed rule", seeds == sorted(base + 7919 * i for i in range(pre["design"]["n_tasks_per_k"])))
    an = res["analysis"][f"K{k}"]
    d = {(r["seed"], r["arm"]): r for r in R}
    check(f"K{k} rows complete", len(d) == len(R) == len(seeds) * len(ARMS))
    for a in ARMS:
        check(f"K{k} wrong {a}", sum(d[(s, a)]["wrong"] for s in seeds) == an["wrong"][a])
        check(f"K{k} solved {a}", sum(d[(s, a)]["solved"] for s in seeds) == an["solved"][a])
    for name, bt, wr in (("RESID_vs_RAND8", "S8_RESID8", "S8_RAND8"), ("RESID_vs_DISAG8", "S8_RESID8", "S8_DISAG8"),
                         ("RESID_vs_COMP8", "S8_RESID8", "S8_COMP8"), ("RESID_vs_RAND24", "S8_RESID8", "S8_RAND24"),
                         ("RAND8_vs_S8", "S8_RAND8", "S8")):
        b = sum(1 for s in seeds if d[(s, bt)]["wrong"] < d[(s, wr)]["wrong"])
        c = sum(1 for s in seeds if d[(s, bt)]["wrong"] > d[(s, wr)]["wrong"])
        P[(k, name)] = sign_p(b, c)
        x = an[name]
        check(f"K{k} {name}", x["better"] == b and x["worse"] == c and abs(x["p_one_sided"] - sign_p(b, c)) < 1e-12)
    A[k] = an
F = {"T1": P[(2, "RESID_vs_RAND8")] < 0.01, "T2": P[(2, "RESID_vs_DISAG8")] < 0.05,
     "T3": P[(2, "RESID_vs_COMP8")] < 0.05,
     "T4": A[2]["solved"]["S8_RESID8"] >= 0.98 * A[2]["solved"]["S8_RAND8"],
     "T6": P[(3, "RESID_vs_RAND8")] < 0.01,
     "T5_prediction_expected_false": A[2]["wrong"]["S8_RESID8"] <= A[2]["wrong"]["S8_RAND24"]}
for k, v in F.items():
    check(f"flag {k}", v == res["flags"][k])
core = all(F[t] for t in ("T1", "T2", "T3", "T4", "T6"))
v = "NATURAL_TRANSFER_SUPPORTED" if core else "PARTIAL" if F["T1"] else "NOT_SUPPORTED"
check("verdict", v == res["verdict"])
check("status line", res["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
check("model calls 0", res["model_calls"] == 0)
print("VERDICT", v, "| FAILED" if fails else "| ALL PASS", len(fails))
sys.exit(1 if fails else 0)
