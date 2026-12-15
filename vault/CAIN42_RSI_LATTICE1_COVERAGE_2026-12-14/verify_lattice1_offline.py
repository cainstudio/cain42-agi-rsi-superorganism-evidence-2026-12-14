#!/usr/bin/env python3
"""Replay verifier for RSI-LATTICE-1.

Reimplements the extended declaration (DENSE order, COINCIDENT_EXT) and the band families; the
tier/cover/scaled-search components are sealed modules imported read-only. Replays every row,
aggregates and verdicts.
"""
from __future__ import annotations

import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER = 16
BANDS = (("MAG20_38", M.mag_band(20, 38), ("mag", 20, 38)),
         ("MAG60_72", M.mag_band(60, 72), ("mag", 60, 72)),
         ("MAG100_120", M.mag_band(100, 120), ("mag", 100, 120)),
         ("MAG140_160", M.mag_band(140, 160), ("mag", 140, 160)),
         ("LEN20_38", M.len_band(20, 38), ("len", 20, 38)))
ARMS = ("DECL", "DENSE", "ORACLE", "NORMAL")
DENSE_ORDER = [("mag", 110), ("mag", 150)] + list(G.REORDER)


def oracle_program(axis, a, b):
    if axis == "len":
        return lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0)
    return (lambda x, _a=a, _b=b:
            sum(x) + (1 if _a <= max((abs(v) for v in x), default=0) <= _b else 0))


def coincident_ext(seed):
    rng = random.Random(f"lattice1|coincident_ext|{seed}")
    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(12, 16))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(129, 192))] for _ in range(12)]
    obs = set(O.domain_set()) | {tuple([110]), tuple([150])} | {tuple(x) for x in vis}
    for _ in range(20):
        obs.add(tuple([rng.randint(-3, 3) for _ in range(rng.randint(1, 8))]))

    def fn(x):
        return sum(x) + (1 if tuple(x) not in obs else 0)

    return {"kind": "COINCIDENT_EXT", "name": "sum+1[ext-div]", "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid]}


def eval_band(t, truth, pol, pats):
    axis, a, b = truth
    fn = oracle_program(axis, a, b)
    ok = all(fn(x) == y for x, y in t["hidden"])
    nk = all(sum(x) == y for x, y in t["hidden"])
    return {"DECL": G.evaluate_tier(t, pol, pats, order=G.REORDER, k=len(G.REORDER)),
            "DENSE": G.evaluate_tier(t, pol, pats, order=DENSE_ORDER, k=len(DENSE_ORDER)),
            "ORACLE": {"identified": True, "correct": ok, "false_commit": not ok,
                       "abstained": False, "detected": True, "labels": 0, "status": "oracle"},
            "NORMAL": {"identified": True, "correct": nk, "false_commit": not nk,
                       "abstained": False, "detected": False, "labels": 0, "status": "normal"}}


def summ(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows if a in r["arms"]]
        if not rs:
            continue
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def main():
    res = json.loads((HERE / "LATTICE1_RESULTS.json").read_text())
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
    by = {(r["seed"], r["group"], r["family"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for name, fam, truth in BANDS:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, "BAND", name, i)]
                arms = eval_band(t, truth, pol, pats)
                rec = {"seed": s, "group": "BAND", "family": name, "i": i, "arms": arms}
                for a in ARMS:
                    for f in ("correct", "false_commit", "abstained", "labels", "status"):
                        check(f"row {s}:{name}:{i} {a} {f}", arms[a].get(f),
                              got["arms"][a].get(f))
                rows.append(rec)
        for i in range(PER):
            td = O.build_task(M.coincident(), s * 100 + i)
            te = coincident_ext(s * 100 + i)
            got = by[(s, "COIN", "COIN_PAIR", i)]
            arms = {"DECL": G.evaluate_tier(td, pol, pats, order=G.REORDER, k=len(G.REORDER)),
                    "DENSE": G.evaluate_tier(te, pol, pats, order=DENSE_ORDER, k=len(DENSE_ORDER))}
            rec = {"seed": s, "group": "COIN", "family": "COIN_PAIR", "i": i, "arms": arms}
            for a in ("DECL", "DENSE"):
                for f in ("correct", "false_commit", "abstained", "labels", "status"):
                    check(f"row {s}:coin:{i} {a} {f}", arms[a].get(f), got["arms"][a].get(f))
            rows.append(rec)
        for i in range(PER):
            t = O.build_task(M.head_only(), s * 100 + i)
            got = by[(s, "HEAD", "HEAD_ONLY", i)]
            nk = all(sum(x) == y for x, y in t["hidden"])
            arms = {"DECL": G.evaluate_tier(t, pol, pats, order=G.REORDER, k=len(G.REORDER)),
                    "DENSE": G.evaluate_tier(t, pol, pats, order=DENSE_ORDER, k=len(DENSE_ORDER)),
                    "NORMAL": {"identified": True, "correct": nk, "false_commit": False,
                               "abstained": False, "detected": False, "labels": 0,
                               "status": "normal"}}
            rec = {"seed": s, "group": "HEAD", "family": "HEAD_ONLY", "i": i, "arms": arms}
            for a in ("DECL", "DENSE", "NORMAL"):
                for f in ("correct", "false_commit", "abstained", "labels", "status"):
                    check(f"row {s}:head:{i} {a} {f}", arms[a].get(f), got["arms"][a].get(f))
            rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    bands = {k: summ([r for r in rows if r["family"] == k], ARMS) for k, _, _ in BANDS}
    coin = summ([r for r in rows if r["group"] == "COIN"], ("DECL", "DENSE"))
    head = summ([r for r in rows if r["group"] == "HEAD"], ("DECL", "DENSE", "NORMAL"))
    for k, v in bands.items():
        for a in v:
            if a == "n":
                continue
            for f, w in v[a].items():
                check(f"agg {k} {a} {f}", res["bands"][k][a][f], w)
    for g, v in (("coincident", coin), ("head", head)):
        for a in v:
            if a == "n":
                continue
            for f, w in v[a].items():
                check(f"agg {g} {a} {f}", res[g][a][f], w)
    b = bands
    aligned = ("MAG20_38", "MAG60_72", "LEN20_38")
    h1 = b["MAG140_160"]["DECL"]["solve"] <= 0.05 and b["MAG140_160"]["DECL"]["false_rate"] >= 0.90
    h2 = b["MAG140_160"]["DENSE"]["solve"] >= 0.90 and b["MAG140_160"]["DENSE"]["false_rate"] <= 0.05
    h3 = all(b["MAG100_120"][a]["detect"] >= 0.95 for a in ("DECL", "DENSE")) and \
        all(b["MAG100_120"][a]["solve"] <= 0.05 and b["MAG100_120"][a]["false_rate"] <= 0.05
            for a in ("DECL", "DENSE"))
    h4 = all(b[k]["DECL"]["solve"] >= 0.90 and b[k]["DENSE"]["solve"] >= 0.90 for k in aligned) and \
        all(b[k]["DENSE"]["labels"] <= b[k]["DECL"]["labels"] + 3 for k in aligned)
    h5 = coin["DECL"]["false_rate"] >= 0.95 and coin["DENSE"]["false_rate"] >= 0.95
    h6 = all(head[a]["solve"] >= 0.95 and head[a]["false_rate"] <= 0.01 for a in ("DECL", "DENSE"))
    h7 = all(b[k]["ORACLE"]["solve"] >= 0.95 for k, _, _ in BANDS)
    verdict = "LATTICE_EXTENSION_SUPPORTED" if all([h1, h2, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent declaration-coverage replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
