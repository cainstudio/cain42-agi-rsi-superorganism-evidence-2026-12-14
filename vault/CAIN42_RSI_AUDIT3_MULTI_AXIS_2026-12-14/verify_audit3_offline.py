#!/usr/bin/env python3
"""Replay verifier for RSI-AUDIT-3.

The new multi-axis mechanism (interleaved ladder, cross-probe diagnosis, per-axis boundary
search, all arms) is reimplemented here independently of `multi_axis.py`. The OBS task framework
is imported read-only as the frozen, already-sealed substrate (same disclosure as AUDIT-2's
verifier). Replays every row, aggregates and verdict; fails on any mismatch.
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


def union_band(a, b):
    return O.Family(f"UNION_LEN_MAG_{a}_{b}", "union",
                    lambda x, a=a, b=b: (a <= len(x) <= b) or
                    (a <= max((abs(v) for v in x), default=0) <= b),
                    lambda rng, a=a, b=b: [
                        ([rng.randint(-3, 3) for _ in range(rng.randint(a, b))]
                         if rng.random() < 0.5 else
                         [rng.choice((-1, 1)) * rng.randint(a, b)
                          for _ in range(rng.randint(1, 16))]) for _ in range(12)],
                    oracle_probe=[1] * a)


CELLS = (("LEN20_38", len_band(20, 38), "len"),
         ("MAG20_38", mag_band(20, 38), "mag"),
         ("LEN60_72", len_band(60, 72), "len"),
         ("MAG60_72", mag_band(60, 72), "mag"))
BOUND = (("UNION20_38", union_band(20, 38)),
         ("COINCIDENT", next(f for f in O.families() if f.name == "COINCIDENT")),
         ("HEAD_ONLY", next(f for f in O.families() if f.name == "HEAD_ONLY")))
ARMS_AXIS = ("MULTI", "AXIS_ORACLE", "LENGTH_ONLY", "MAG_ONLY", "REFUSE", "NORMAL")
ARMS_BOUND = ("MULTI", "LENGTH_ONLY", "MAG_ONLY", "REFUSE", "NORMAL")
LADDER_L = (8, 16, 24, 32, 48, 64, 80, 96, 112, 128)
LADDER_V = (1, 2, 3, 5, 9, 17, 33, 65, 129)
MAXLEN, MAXV = 200, 4096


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


def band(task, axis, witness):
    n = 0
    if axis == "len":
        member = lambda L: div(task, [1] * L)
        maxv = MAXLEN
    else:
        member = lambda V: div(task, [V])
        maxv = MAXV
    lo, hi = 1, witness
    while lo < hi:
        mid = (lo + hi) // 2
        n += 1
        if member(mid):
            hi = mid
        else:
            lo = mid + 1
    a = lo
    lo, hi = witness, maxv
    while lo < hi:
        mid = (lo + hi + 1) // 2
        n += 1
        if member(mid):
            lo = mid
        else:
            hi = mid - 1
    b = lo
    if axis == "len":
        fn = lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0)
    else:
        fn = (lambda x, _a=a, _b=b:
              sum(x) + (1 if _a <= max((abs(v) for v in x), default=0) <= _b else 0))
    return a, b, n, fn


def ev(task, arm, true_axis):
    if not all(y == sum(x) for x, y in task["visible"]):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "axis": None, "lo": None, "hi": None,
                "probes": 0, "labels": 0, "status": "base_failed"}
    if arm == "NORMAL":
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "axis": None, "lo": None, "hi": None,
                "probes": 0, "labels": 0, "status": "commit_base"}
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
    if arm == "AXIS_ORACLE":
        chosen, diag = true_axis, 0
    elif arm == "LENGTH_ONLY":
        chosen, diag = "len", 0
    elif arm == "MAG_ONLY":
        chosen, diag = "mag", 0
    else:
        cross = [w] if axis == "len" else [1] * w
        diag = 1
        if div(task, cross):
            return {"identified": False, "correct": False, "false_commit": False,
                    "abstained": True, "axis": None, "lo": None, "hi": None,
                    "probes": na + diag, "labels": na + diag, "status": "axis_ambiguous"}
        chosen = axis
    if chosen is None:
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "axis": None, "lo": None, "hi": None,
                "probes": na + diag, "labels": na + diag, "status": "no_axis"}
    a, b, n, fn = band(task, chosen, w)
    ok = all(fn(x) == y for x, y in task["hidden"])
    return {"identified": True, "correct": ok, "false_commit": not ok,
            "abstained": False, "axis": chosen, "lo": a, "hi": b,
            "probes": na + diag + n, "labels": na + diag + n, "status": "commit_inferred"}


def summ(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        rec = [r["arms"][a]["axis"] == r["true_axis"] for r in rows
               if r["arms"][a]["correct"] and r["true_axis"] is not None]
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "axis_recovery": round(st.fmean(1.0 if x else 0.0 for x in rec), 6)
                  if rec else 0.0,
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "probes": round(st.fmean(r["probes"] for r in rs), 3)}
    return out


def main():
    res = json.loads((HERE / "AUDIT3_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    by = {(r["seed"], r["kind"], r["family"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for name, fam, ta in CELLS:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, "AXIS", name, i)]
                rec = {"seed": s, "kind": "AXIS", "family": name, "true_axis": ta, "i": i,
                       "arms": {}}
                for a in ARMS_AXIS:
                    h = ev(t, a, ta)
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "axis", "lo", "hi",
                              "probes", "labels", "status"):
                        check(f"row {s}:{name}:{i} {a} {f}", h[f], got["arms"][a][f])
                rows.append(rec)
        for name, fam in BOUND:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, "BOUND", name, i)]
                rec = {"seed": s, "kind": "BOUND", "family": name, "true_axis": None, "i": i,
                       "arms": {}}
                for a in ARMS_BOUND:
                    h = ev(t, a, None)
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "axis", "lo", "hi",
                              "probes", "labels", "status"):
                        check(f"row {s}:{name}:{i} {a} {f}", h[f], got["arms"][a][f])
                rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    axis = [r for r in rows if r["kind"] == "AXIS"]
    union = [r for r in rows if r["family"] == "UNION20_38"]
    coin = [r for r in rows if r["family"] == "COINCIDENT"]
    head = [r for r in rows if r["family"] == "HEAD_ONLY"]
    agg = {"axis": summ(axis, ARMS_AXIS),
           "per_cell": {k: summ([r for r in axis if r["family"] == k], ARMS_AXIS)
                        for k, _, _ in CELLS},
           "union": summ(union, ARMS_BOUND),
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

    a = agg["axis"]
    len_rows = [r for r in axis if r["true_axis"] == "len"]
    mag_rows = [r for r in axis if r["true_axis"] == "mag"]
    h1 = a["MULTI"]["solve"] >= 0.90 and a["MULTI"]["false_rate"] <= 0.05
    h2 = all(agg["per_cell"][k]["MULTI"]["solve"] >= 0.85 for k, _, _ in CELLS)
    h3 = a["MULTI"]["axis_recovery"] >= 0.95
    h4 = (summ(mag_rows, ARMS_AXIS)["LENGTH_ONLY"]["solve"] <= 0.10
          and summ(len_rows, ARMS_AXIS)["MAG_ONLY"]["solve"] <= 0.10)
    h5 = a["AXIS_ORACLE"]["solve"] >= 0.95
    h6 = a["REFUSE"]["solve"] <= 0.05
    h7 = (agg["union"]["MULTI"]["false_rate"] <= 0.05
          and agg["union"]["MULTI"]["solve"] <= 0.10)
    h8 = (agg["coincident"]["MULTI"]["solve"] <= 0.05
          and agg["head"]["MULTI"]["false_rate"] <= 0.01
          and agg["head"]["NORMAL"]["false_rate"] <= 0.01)
    h9 = a["MULTI"]["labels"] <= 40
    verdict = "AUDIT3_MULTI_AXIS_SUPPORTED" if all([h1, h2, h3, h4, h5, h6, h7, h8]) \
        else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("H8", h8), ("H9", h9), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent multi-axis replay (OBS tasks imported read-only)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
