#!/usr/bin/env python3
"""Standalone verifier for RSI-RGD-3 (imports no CAIN code). Recomputes per-arm wrong-accept
totals, every sign test, band-inference accuracy, the flags and the verdict from the raw rows;
checks probe/label counts (16 per arm, 32 for S8_RAND24), >=8 short probes in every S8 arm,
selection-op accounting, prereg binding and SHA256SUMS."""
import hashlib, json, math, pathlib, statistics as st, sys
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
REG = ("MIXED", "MIDBAND", "LONGBAND")
ARMS = ("S8_RAND8", "S8_REGION8", "S8_RESID8", "S8_RESIDNS8", "S8_RESIDB8", "S8_RESIDM8", "S8_BAND8", "S8_RAND24")
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n
pre_raw = (D / "RSI_RGD3_PREREGISTRATION.json").read_bytes()
res = json.loads((D / "RSI_RGD3_RESULTS.json").read_text())
check("prereg sha bound", hashlib.sha256(pre_raw).hexdigest() == res["prereg_sha256"])
if (D / "SHA256SUMS.txt").exists():
    for line in (D / "SHA256SUMS.txt").read_text().splitlines():
        h, f = line.split(maxsplit=1)
        check(f"sha256 {f}", hashlib.sha256((D / f).read_bytes()).hexdigest() == h)
rows = res["rows"]
size = lambda r: r["bat_short"] + r["bat_mid"] + r["bat_long"]
check("probe counts", all(size(r) == r["labels"] == (32 if r["arm"] == "S8_RAND24" else 16) for r in rows))
check(">=8 short in S8 arms", all(r["bat_short"] >= 8 for r in rows))
check("fixed arms charge labels only", all(r["select_ops"] == r["labels"] for r in rows if r["arm"] in ("S8_RAND8", "S8_REGION8", "S8_BAND8", "S8_RAND24")))
check("selected arms charge search", all(r["select_ops"] > 32 for r in rows if r["arm"] in ("S8_RESID8", "S8_RESIDNS8", "S8_RESIDB8", "S8_RESIDM8")))
P = {}
for reg in REG:
    R = [r for r in rows if r["regime"] == reg]
    A = res["analysis"][reg]
    d = {(r["key"], r["arm"]): r["wrong"] for r in R}
    keys = sorted({k for k, _ in d})
    check(f"{reg} n_tasks", len(keys) == A["n_tasks"] == 200)
    for a in ARMS:
        check(f"{reg} wrong {a}", sum(d[(k, a)] for k in keys) == A["wrong"][a])
    acc = st.fmean(int(r["inferred_band"] == r["true_band"]) for r in R if r["arm"] == "S8_RESIDB8")
    check(f"{reg} band acc", abs(acc - A["band_inference_accuracy"]) < 1e-12)
    for name, bt, wr in (("RESID_vs_REGION", "S8_RESID8", "S8_REGION8"), ("RESID_vs_RAND", "S8_RESID8", "S8_RAND8"),
                         ("RESID_vs_RESIDM", "S8_RESID8", "S8_RESIDM8"), ("RESID_vs_RAND24", "S8_RESID8", "S8_RAND24"),
                         ("RESID_vs_RESIDNS", "S8_RESID8", "S8_RESIDNS8"), ("BAND_vs_RESID", "S8_BAND8", "S8_RESID8")):
        b = sum(1 for k in keys if d[(k, bt)] < d[(k, wr)]); c = sum(1 for k in keys if d[(k, bt)] > d[(k, wr)])
        P[(reg, name)] = sign_p(b, c)
        check(f"{reg} {name}", A[name]["b"] == b and A[name]["c"] == c and abs(A[name]["p_one_sided"] - sign_p(b, c)) < 1e-12)
m = res["analysis"]["MIXED"]["wrong"]
F = {"B1": P[("MIXED", "RESID_vs_REGION")] < 0.05, "B2": P[("MIXED", "RESID_vs_RAND")] < 0.05,
     "B4": m["S8_RESID8"] <= 1.15 * m["S8_BAND8"], "B5": P[("MIXED", "RESID_vs_RESIDM")] < 0.05}
for k, v in F.items():
    check(f"flag {k}", v == res["flags"][k])
v = "RESIDUAL_SELECTION_SUPPORTED" if all(F.values()) else "PARTIAL" if F["B2"] else "NOT_SUPPORTED"
check("verdict", v == res["verdict"])
check("status line", res["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
check("model calls 0", res["model_calls"] == 0)
print("VERDICT", v, "| FAILED" if fails else "| ALL PASS", len(fails))
sys.exit(1 if fails else 0)
