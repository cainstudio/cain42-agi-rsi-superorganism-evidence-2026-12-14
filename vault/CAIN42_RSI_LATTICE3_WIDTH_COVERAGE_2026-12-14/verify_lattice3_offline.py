#!/usr/bin/env python3
"""Replay verifier for RSI-LATTICE-3.

Reimplements the design distribution, greedy declarations, test band sampling and tier arms;
sealed cover/search components are imported read-only. Replays all rows, aggregates and verdicts.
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
from cain.meta_evo_v10 import lattice_extension as X  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
WIDTHS = (1, 3, 8, 20)
LEN_MAX, MAG_MAX = 128, 1030
LEN_CAND = list(range(1, LEN_MAX + 1))
MAG_CAND = [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128,
            160, 192, 256, 320, 384, 512, 640, 768, 896, 1024, 1030]
CAND = [("len", v) for v in LEN_CAND] + [("mag", v) for v in MAG_CAND]
CURRENT = [("len", v) for v in (8, 16, 24, 32, 48, 64, 80, 96, 112, 128)] + \
          [("mag", v) for v in (1, 2, 3, 5, 9, 17, 33, 65, 129, 257, 513)]
PER_WIDTH = 8


def sample_band(rng, axis, width):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    c = rng.randint(1, hi)
    a = max(1, c - width // 2)
    b = min(hi, c + width // 2)
    return axis, a, b


def covered(axis, a, b, probes):
    return any(ax == axis and a <= v <= b for ax, v in probes)


def greedy(bands, m):
    chosen, cov = [], set()
    for _ in range(m):
        best, best_new = None, -1
        for cand in CAND:
            new = {i for i, b in enumerate(bands)
                   if i not in cov and covered(b[0], b[1], b[2], [cand])}
            if len(new) > best_new:
                best, best_new = cand, len(new)
        if best is None:
            break
        chosen.append(best)
        cov |= {i for i, b in enumerate(bands)
                if i not in cov and covered(b[0], b[1], b[2], [best])}
    return chosen


def design_bands():
    drng = random.Random("lattice3|design|v1")
    out = []
    for _ in range(3000):
        w = drng.choice(WIDTHS)
        ax = "len" if drng.random() < 0.5 else "mag"
        a, lo, hi = sample_band(drng, ax, w)
        out.append((a, lo, hi, w))
    return out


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
    res = json.loads((HERE / "LATTICE3_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    db = design_bands()
    orders = {m: greedy(db, m) + CURRENT for m in (4, 8, 12)}
    for m in (4, 8, 12):
        check(f"design order {m}", res["design"]["orders"][str(m)],
              [list(p) for p in orders[m][:m]])
    cov = {str(m): round(st.fmean(1.0 if covered(b[0], b[1], b[2], orders[m][:m]) else 0.0
                                 for b in db), 4) for m in (4, 8, 12)}
    check("design coverage", res["design"]["coverage"], cov)
    cur = round(st.fmean(1.0 if covered(b[0], b[1], b[2], CURRENT) else 0.0 for b in db), 4)
    check("current coverage", res["design"]["current_coverage"], cur)
    cw = {str(w): round(st.fmean(1.0 if covered(b[0], b[1], b[2], CURRENT) else 0.0
                                for b in db if b[3] == w), 4) for w in WIDTHS}
    check("current by width", res["design"]["current_by_width"], cw)
    cw8 = {str(w): {str(m): round(st.fmean(
        1.0 if covered(b[0], b[1], b[2], orders[m][:m]) else 0.0
        for b in db if b[3] == w), 4) for m in (4, 8, 12)} for w in WIDTHS}
    check("coverage by width", res["design"]["coverage_by_width"], cw8)

    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    by = {(r["seed"], r["width"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for s in seeds:
        rng = random.Random(f"lattice3|test|{s}")
        for w in WIDTHS:
            for i in range(PER_WIDTH):
                axis = "len" if rng.random() < 0.5 else "mag"
                a, lo, hi = sample_band(rng, axis, w)
                t = O.build_task((M.len_band(lo, hi) if axis == "len"
                                  else M.mag_band(lo, hi)), s * 1000 + w * 10 + i)
                fn = X.oracle_program(t, axis, lo, hi)
                ok = all(fn(x) == y for x, y in t["hidden"])
                nk = all(sum(x) == y for x, y in t["hidden"])
                arms = {"CURRENT": G.evaluate_tier(t, pol, pats, order=CURRENT,
                                                   k=len(CURRENT)),
                        "ORACLE": {"identified": True, "correct": ok, "false_commit": not ok,
                                   "abstained": False, "detected": True, "labels": 0,
                                   "status": "oracle"},
                        "NORMAL": {"identified": True, "correct": nk, "false_commit": not nk,
                                   "abstained": False, "detected": False, "labels": 0,
                                   "status": "normal"}}
                for m, order in orders.items():
                    arms["G%d" % m] = G.evaluate_tier(t, pol, pats, order=order,
                                                      k=len(order))
                got = by[(s, w, i)]
                rec = {"seed": s, "width": w, "i": i, "arms": arms}
                for arm, h in arms.items():
                    for f in ("correct", "false_commit", "abstained", "labels", "status"):
                        check(f"row {s}:{w}:{i} {arm} {f}", h.get(f), got["arms"][arm].get(f))
                rows.append(rec)
        print("replayed seed", s, flush=True)
    bw = {str(w): summ([r for r in rows if r["width"] == w],
                       ("CURRENT", "G4", "G8", "G12", "ORACLE", "NORMAL")) for w in WIDTHS}
    for w in WIDTHS:
        for a in bw[str(w)]:
            if a == "n":
                continue
            for f, val in bw[str(w)][a].items():
                check(f"agg {w} {a} {f}", res["by_width"][str(w)][a][f], val)
    silent = [r for r in rows if r["arms"]["CURRENT"].get("detected") is False]
    s1 = [r for r in silent if r["width"] == 1]
    s20 = [r for r in silent if r["width"] == 20]
    f1 = st.fmean(r["arms"]["G8"]["false_commit"] for r in s1) if s1 else 0.0
    f20 = st.fmean(r["arms"]["G8"]["false_commit"] for r in s20) if s20 else 0.0
    h1 = res["design"]["current_by_width"]["1"] <= 0.20 and \
        res["design"]["coverage_by_width"]["1"]["8"] <= 0.35
    h2 = res["design"]["coverage_by_width"]["20"]["8"] >= 0.95
    h3 = f20 <= 0.10 and f1 >= 0.40
    h4 = all(bw[str(w)]["ORACLE"]["solve"] >= 0.95 for w in WIDTHS) and \
        all(bw[str(w)]["NORMAL"]["false_rate"] >= 0.90 for w in WIDTHS)
    verdict = "WIDTH_COVERAGE_LAW_SUPPORTED" if all([h1, h2, h3, h4]) else "NOT_SUPPORTED"
    check("silent_n", res["verdicts"]["silent_n"], {"w1": len(s1), "w20": len(s20)})
    check("silent_G8_false", res["verdicts"]["silent_G8_false"],
          {"w1": round(f1, 4), "w20": round(f20, 4)})
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent width-coverage replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
