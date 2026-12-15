#!/usr/bin/env python3
"""Replay verifier for RSI-AUDIT-4.

The scaled-search mechanism (audit, diagnosis, FIXED/SCALED bounds, boundary search, arms) and
the task families are reimplemented here; only the frozen OBS substrate is imported read-only
(same disclosure as AUDIT-2/3). Replays every row, aggregates and verdict; fails on mismatch.
"""
from __future__ import annotations

import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER = 16
LADDER_L = (8, 16, 24, 32, 48, 64, 80, 96, 112, 128)
LADDER_V = (1, 2, 3, 5, 9, 17, 33, 65, 129, 257, 513)
MAXLEN, FIXED_MAXV = 200, 4096


def len_band(a, b):
    return O.Family(f"BAND_LEN_{a}_{b}", "band", lambda x, a=a, b=b: a <= len(x) <= b,
                    lambda rng, a=a, b=b: [[rng.randint(-3, 3) for _ in range(rng.randint(a, b))]
                                           for _ in range(12)], oracle_probe=[1] * a)


def mag_band(a, b):
    return O.Family(f"BAND_MAG_{a}_{b}", "mag",
                    lambda x, a=a, b=b: a <= max((abs(v) for v in x), default=0) <= b,
                    lambda rng, a=a, b=b: [
                        [rng.choice((-1, 1)) * rng.randint(a, b)
                         for _ in range(rng.randint(1, 16))] for _ in range(12)],
                    oracle_probe=[a])


CELLS = (("MAG20_38", mag_band(20, 38), ("mag", 20, 38)),
         ("MAG60_72", mag_band(60, 72), ("mag", 60, 72)),
         ("MAG200_260", mag_band(200, 260), ("mag", 200, 260)),
         ("LEN20_38", len_band(20, 38), ("len", 20, 38)))
BOUND = (("COINCIDENT", next(f for f in O.families() if f.name == "COINCIDENT")),
         ("HEAD_ONLY", next(f for f in O.families() if f.name == "HEAD_ONLY")))
ARMS_AXIS = ("FIXED", "SCALED", "ORACLE", "REFUSE", "NORMAL")
ARMS_BOUND = ("FIXED", "SCALED", "REFUSE", "NORMAL")
MAG_CELLS = ("MAG20_38", "MAG60_72", "MAG200_260")


def div(task, x):
    return task["fn"](x) - sum(x) == 1


def audit(task):
    n = 0
    for i in range(max(len(LADDER_L), len(LADDER_V))):
        if i < len(LADDER_L):
            L = LADDER_L[i]
            n += 1
            if div(task, [1] * L):
                return "len", L, n
        if i < len(LADDER_V):
            V = LADDER_V[i]
            n += 1
            if div(task, [V]):
                return "mag", V, n
    return None, None, n


def search(task, lo, hi, member, maxv):
    n = 0
    a_lo, a_hi = lo, hi
    while a_lo < a_hi:
        mid = (a_lo + a_hi) // 2
        n += 1
        if member(mid):
            a_hi = mid
        else:
            a_lo = mid + 1
    a = a_lo
    b_lo, b_hi = hi, maxv
    while b_lo < b_hi:
        mid = (b_lo + b_hi + 1) // 2
        n += 1
        if member(mid):
            b_lo = mid
        else:
            b_hi = mid - 1
    return a, b_lo, n


def infer(task, axis, w, maxv):
    if axis == "len":
        a, b, n = search(task, 1, w, lambda L: div(task, [1] * L), MAXLEN)
        return a, b, n, (lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0))
    a, b, n = search(task, 1, w, lambda V: div(task, [V]), maxv)
    return a, b, n, (lambda x, _a=a, _b=b:
                     sum(x) + (1 if _a <= max((abs(v) for v in x), default=0) <= _b else 0))


def ev(task, arm, truth):
    if not all(y == sum(x) for x, y in task["visible"]):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "axis": None, "lo": None, "hi": None,
                "probes": 0, "labels": 0, "status": "base_failed"}
    if arm == "NORMAL":
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "axis": None, "lo": None, "hi": None,
                "probes": 0, "labels": 0, "status": "commit_base"}
    if arm == "ORACLE":
        axis, a, b = truth
        fn = ((lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0)) if axis == "len"
              else (lambda x, _a=a, _b=b:
                    sum(x) + (1 if _a <= max((abs(v) for v in x), default=0) <= _b else 0)))
        ok = all(fn(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "axis": axis, "lo": a, "hi": b,
                "probes": 0, "labels": 0, "status": "commit_oracle"}
    axis, w, na = audit(task)
    if axis is None:
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "axis": None, "lo": None, "hi": None,
                "probes": na, "labels": na, "status": "no_witness"}
    if arm == "REFUSE":
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "axis": None, "lo": None, "hi": None,
                "probes": na, "labels": na, "status": "refuse"}
    cross = [w] if axis == "len" else [1] * w
    if div(task, cross):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "axis": None, "lo": None, "hi": None,
                "probes": na + 1, "labels": na + 1, "status": "axis_ambiguous"}
    maxv = FIXED_MAXV if (arm == "FIXED" or axis == "len") else min(FIXED_MAXV, 2 * w + 2)
    a, b, n, fn = infer(task, axis, w, maxv)
    ok = all(fn(x) == y for x, y in task["hidden"])
    return {"identified": True, "correct": ok, "false_commit": not ok,
            "abstained": False, "axis": axis, "lo": a, "hi": b,
            "probes": na + 1 + n, "labels": na + 1 + n, "status": "commit_inferred"}


def summ(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "probes": round(st.fmean(r["probes"] for r in rs), 3)}
    return out


def main():
    res = json.loads((HERE / "AUDIT4_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    by = {(r["seed"], r["kind"], r["family"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for name, fam, truth in CELLS:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, "AXIS", name, i)]
                rec = {"seed": s, "kind": "AXIS", "family": name, "i": i,
                       "truth": truth, "arms": {}}
                for a in ARMS_AXIS:
                    h = ev(t, a, truth)
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "axis", "lo", "hi",
                              "probes", "labels", "status"):
                        check(f"row {s}:{name}:{i} {a} {f}", h[f], got["arms"][a][f])
                rows.append(rec)
        for name, fam in BOUND:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, "BOUND", name, i)]
                rec = {"seed": s, "kind": "BOUND", "family": name, "i": i,
                       "truth": None, "arms": {}}
                for a in ARMS_BOUND:
                    h = ev(t, a, None)
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "axis", "lo", "hi",
                              "probes", "labels", "status"):
                        check(f"row {s}:{name}:{i} {a} {f}", h[f], got["arms"][a][f])
                rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    axis = [r for r in rows if r["kind"] == "AXIS"]
    mag = [r for r in axis if r["family"] in MAG_CELLS]
    coin = [r for r in rows if r["family"] == "COINCIDENT"]
    head = [r for r in rows if r["family"] == "HEAD_ONLY"]
    agg = {"axis": summ(axis, ARMS_AXIS),
           "per_cell": {k: summ([r for r in axis if r["family"] == k], ARMS_AXIS)
                        for k, _, _ in CELLS},
           "coincident": summ(coin, ARMS_BOUND),
           "head": summ(head, ARMS_BOUND)}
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
    diffs = [r["arms"]["FIXED"]["labels"] - r["arms"]["SCALED"]["labels"] for r in mag]
    check("paired mean", res["mag_paired"]["mean_reduction"], round(st.fmean(diffs), 4))
    check("paired strict", res["mag_paired"]["strict_rate"],
          round(st.fmean(1.0 if d > 0 else 0.0 for d in diffs), 6))
    pc = agg["per_cell"]
    h1 = all(pc[k]["SCALED"]["solve"] >= 0.95 and pc[k]["SCALED"]["false_rate"] <= 0.05
             for k in MAG_CELLS)
    h2 = res["mag_paired"]["mean_reduction"] >= 3.0 and res["mag_paired"]["strict_rate"] >= 0.90
    h3 = (pc["LEN20_38"]["SCALED"]["solve"] >= 0.95
          and pc["LEN20_38"]["SCALED"]["labels"] == pc["LEN20_38"]["FIXED"]["labels"])
    h4 = (all(pc[k]["ORACLE"]["solve"] >= 0.95 for k in MAG_CELLS)
          and pc["MAG20_38"]["REFUSE"]["solve"] <= 0.05
          and pc["MAG20_38"]["NORMAL"]["false_rate"] >= 0.90)
    h5 = (agg["coincident"]["SCALED"]["solve"] <= 0.05
          and agg["head"]["SCALED"]["false_rate"] <= 0.01)
    h6 = st.fmean(pc[k]["SCALED"]["labels"] for k in MAG_CELLS) <= 32
    verdict = "SCALED_SEARCH_SUPPORTED" if all([h1, h2, h3, h4, h5]) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent scaled-search replay (OBS tasks imported read-only)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
