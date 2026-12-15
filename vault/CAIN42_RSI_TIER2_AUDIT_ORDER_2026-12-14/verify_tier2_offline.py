#!/usr/bin/env python3
"""Replay verifier for RSI-TIER-2.

The new object is the audit-order/early-stop tier. This verifier reimplements the tier mapping
and orders, and recomputes from the frozen components (exact cover, scaled boundary search).
Sealed components are imported read-only. Replays every row, aggregates and verdicts.
"""
from __future__ import annotations

import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER = 16
ARMS = ("FULL", "R2", "R4", "R6", "LF4", "MF4")
CELLS = (("LEN20_38", M.len_band(20, 38)), ("MAG20_38", M.mag_band(20, 38)),
         ("LEN60_72", M.len_band(60, 72)), ("MAG60_72", M.mag_band(60, 72)))
MAG = ("MAG20_38", "MAG60_72")
LEN = ("LEN20_38", "LEN60_72")
DECLARED = []
_L = (8, 16, 24, 32, 48, 64, 80, 96, 112, 128)
_V = (1, 2, 3, 5, 9, 17, 33, 65, 129, 257, 513)
for _i in range(max(len(_L), len(_V))):
    if _i < len(_L):
        DECLARED.append(("len", _L[_i]))
    if _i < len(_V):
        DECLARED.append(("mag", _V[_i]))
REORDER = [("mag", 33), ("len", 24), ("mag", 65), ("len", 64),
           ("mag", 257), ("len", 128), ("mag", 17), ("len", 32),
           ("mag", 129), ("len", 96), ("mag", 9), ("len", 16),
           ("mag", 5), ("len", 48), ("mag", 513), ("len", 80),
           ("mag", 3), ("len", 112), ("mag", 2), ("len", 8), ("mag", 1)]
LEN_FIRST = [("len", v) for v in _L] + [("mag", v) for v in _V]
MAG_FIRST = [("mag", v) for v in _V] + [("len", v) for v in _L]
ORDERS = {"R2": (REORDER, 2), "R4": (REORDER, 4), "R6": (REORDER, 6),
          "LF4": (LEN_FIRST, 4), "MF4": (MAG_FIRST, 4)}


def probe(task, a, v):
    x = [1] * v if a == "len" else [v]
    return task["fn"](x) - sum(x) == 1


def full(t, pol, pats):
    cover = L.evaluate_dp(t, pol, pats, R=4)
    if cover["detected"]:
        return {"identified": cover["identified"], "correct": cover["correct"],
                "false_commit": cover["false_commit"], "abstained": cover["abstained"],
                "detected": True, "labels": cover["labels"], "status": "cover"}
    synth = S.evaluate(t, arm="SCALED", truth=None)
    labels = cover["labels"] + synth["labels"]
    if synth["status"] == "commit_inferred":
        return {"identified": True, "correct": synth["correct"],
                "false_commit": not synth["correct"], "abstained": False, "detected": True,
                "labels": labels, "status": "synthesized"}
    if synth["status"] in ("axis_ambiguous", "refuse", "base_failed", "no_axis"):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "detected": False, "labels": labels,
                "status": synth["status"]}
    return {"identified": bool(synth["identified"]), "correct": bool(synth["correct"]),
            "false_commit": bool(synth["false_commit"]),
            "abstained": not synth["identified"], "detected": False,
            "labels": labels, "status": synth["status"]}


def gated(t, pol, pats, order, k):
    cover = L.evaluate_dp(t, pol, pats, R=4)
    if cover["detected"]:
        return {"identified": cover["identified"], "correct": cover["correct"],
                "false_commit": cover["false_commit"], "abstained": cover["abstained"],
                "detected": True, "labels": cover["labels"], "status": "cover"}
    labels = cover["labels"]
    axis = w = None
    for j in range(min(k, len(order))):
        a, v = order[j]
        labels += 1
        if probe(t, a, v):
            axis, w = a, v
            break
    if axis is None:
        ok = all(sum(x) == y for x, y in t["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "detected": False, "labels": labels,
                "status": "no_witness_within_k"}
    cross = [w] if axis == "len" else [1] * w
    labels += 1
    if t["fn"](cross) - sum(cross) == 1:
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "detected": False, "labels": labels,
                "status": "axis_ambiguous"}
    maxv = S.FIXED_MAXV if axis == "len" else min(S.FIXED_MAXV, 2 * w + 2)
    a, b, n, fn = S.infer(t, axis, w, maxv)
    labels += n
    ok = all(fn(x) == y for x, y in t["hidden"])
    return {"identified": True, "correct": ok, "false_commit": not ok,
            "abstained": False, "detected": True, "labels": labels,
            "status": "synthesized"}


def summ(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def main():
    res = json.loads((HERE / "TIER2_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    decl = next(f for f in O.get_families() if f.f > 0)
    by = {(r["seed"], r["group"], r["family"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        fams = [("AXIS", n, f) for n, f in CELLS] + \
               [("DECL", decl.name, decl), ("UNION", "UNION20_38", M.union_band(20, 38)),
                ("COINCIDENT", "COINCIDENT", M.coincident()),
                ("HEAD_ONLY", "HEAD_ONLY", M.head_only())]
        for group, name, fam in fams:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, group, name, i)]
                rec = {"seed": s, "group": group, "family": name, "i": i,
                       "f": fam.f, "arms": {}}
                arms = {"FULL": full(t, pol, pats)}
                for lab, (order, k) in ORDERS.items():
                    arms[lab] = gated(t, pol, pats, order, k)
                for a in ARMS:
                    rec["arms"][a] = arms[a]
                    for f in ("correct", "false_commit", "abstained", "labels", "status",
                              "detected"):
                        if f in arms[a] or f in got["arms"][a]:
                            check(f"row {s}:{name}:{i} {a} {f}",
                                  arms[a].get(f), got["arms"][a].get(f))
                rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    axis = [r for r in rows if r["group"] == "AXIS"]
    mag = [r for r in axis if r["family"] in MAG]
    lenr = [r for r in axis if r["family"] in LEN]
    declr = [r for r in rows if r["group"] == "DECL"]
    union = [r for r in rows if r["group"] == "UNION"]
    coin = [r for r in rows if r["group"] == "COINCIDENT"]
    head = [r for r in rows if r["group"] == "HEAD_ONLY"]
    agg = {"axis": summ(axis, ARMS),
           "per_cell": {k: summ([r for r in axis if r["family"] == k], ARMS) for k, _ in CELLS},
           "decl": summ(declr, ARMS), "union": summ(union, ARMS),
           "coincident": summ(coin, ARMS), "head": summ(head, ARMS)}
    for k, v in agg.items():
        if k == "per_cell":
            for sub, sv in v.items():
                for a in sv:
                    if a == "n":
                        continue
                    for f, w in sv[a].items():
                        check(f"agg {k}.{sub} {a} {f}", res[k][sub][a][f], w)
        else:
            for a in v:
                if a == "n":
                    continue
                for f, w in v[a].items():
                    check(f"agg {k} {a} {f}", res[k][a][f], w)
    diffs = [r["arms"]["FULL"]["labels"] - r["arms"]["R4"]["labels"] for r in axis]
    check("paired mean", res["axis_paired"]["mean_reduction"], round(st.fmean(diffs), 4))
    check("paired strict", res["axis_paired"]["strict_rate"],
          round(st.fmean(1.0 if d > 0 else 0.0 for d in diffs), 6))
    a = agg["axis"]
    h1 = a["R4"]["solve"] >= 0.95 and a["R4"]["false_rate"] <= 0.05
    h2 = (agg["head"]["R4"]["solve"] >= 0.95 and agg["head"]["R4"]["false_rate"] <= 0.01
          and agg["coincident"]["R4"]["false_rate"] >= 0.95
          and agg["head"]["R4"]["labels"] <= 10 and agg["coincident"]["R4"]["labels"] <= 10)
    h3 = a["R2"]["solve"] <= 0.60
    h4 = (res["axis_paired"]["mean_reduction"] >= 5.0
          and res["axis_paired"]["strict_rate"] >= 0.90)
    h5 = (summ(mag, ARMS)["LF4"]["solve"] <= 0.10 and summ(lenr, ARMS)["MF4"]["solve"] <= 0.10)
    h6 = (agg["union"]["R4"]["false_rate"] <= 0.05 and agg["union"]["R4"]["solve"] <= 0.10)
    h7 = (agg["decl"]["R4"]["detect"] >= 0.99
          and agg["decl"]["R4"]["labels"] == agg["decl"]["FULL"]["labels"])
    verdict = "AUDIT_ORDER_SUPPORTED" if all([h1, h2, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent audit-order replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
