#!/usr/bin/env python3
"""Replay verifier for RSI-AUDIT-2.

The *new* mechanism (length-ladder audit, boundary binary search, band program, all arms) is
reimplemented here independently of `band_synthesis.py`. The OBS task framework is imported
read-only because it is the frozen, already-sealed substrate (same disclosure as AUDIT-1's
verifier). The verifier replays every row, recomputes aggregates and verdicts, and fails on any
mismatch.

Replay determinism is not external replication or scientific truth.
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
BANDS = {"BAND20_38": (O._band(20, 38), (20, 38)),
         "BAND60_72": (O._band(60, 72), (60, 72))}
ARMS_BAND = ("INFER", "INFER2", "REFUSE", "ORACLE", "EXT16", "NORMAL")
ARMS_BOUND = ("INFER", "INFER2", "REFUSE", "EXT16", "NORMAL")
LADDER = (8, 16, 24, 32, 48, 64, 80, 96, 112, 128)
MAXLEN = 160


def member(task, L):
    return task["fn"]([1] * L) - L == 1


def audit(task):
    n = 0
    for L in LADDER:
        n += 1
        if member(task, L):
            return L, n
    return None, n


def infer(task, L0):
    n = 0
    lo, hi = 1, L0
    while lo < hi:
        mid = (lo + hi) // 2
        n += 1
        if member(task, mid):
            hi = mid
        else:
            lo = mid + 1
    a = lo
    lo, hi = L0, MAXLEN
    while lo < hi:
        mid = (lo + hi + 1) // 2
        n += 1
        if member(task, mid):
            lo = mid
        else:
            hi = mid - 1
    return a, lo, n


def bg(a, b):
    return lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0)


def ev(task, arm, tb):
    if not all(y == sum(x) for x, y in task["visible"]):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "probes": 0, "labels": 0, "band_ops": 0,
                "status": "base_failed", "lo": None, "hi": None}
    if arm == "NORMAL":
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "probes": 0, "labels": 0, "band_ops": 0,
                "status": "commit_base", "lo": None, "hi": None}
    if arm == "ORACLE":
        a, b = tb
        fn = bg(a, b)
        ok = all(fn(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "probes": 0, "labels": 0, "band_ops": 0,
                "status": "commit_oracle", "lo": a, "hi": b}
    L0, na = audit(task)
    if L0 is None:
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "probes": na, "labels": na, "band_ops": 2 * na,
                "status": "no_witness", "lo": None, "hi": None}
    if arm == "REFUSE":
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "probes": na, "labels": na, "band_ops": 2 * na,
                "status": "refuse", "lo": None, "hi": None}
    if arm == "EXT16":
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "probes": na + 16, "labels": na + 16,
                "band_ops": 2 * (na + 16), "status": "refuse_after_extra",
                "lo": None, "hi": None}
    if arm == "INFER2":
        n = 0
        for m in (max(1, L0 - 1), L0 + 1):
            member(task, m)
            n += 1
        a, b = L0 - 1, L0 + 1
    else:
        a, b, n = infer(task, L0)
    fn = bg(a, b)
    ok = all(fn(x) == y for x, y in task["hidden"])
    return {"identified": True, "correct": ok, "false_commit": not ok,
            "abstained": False, "probes": na + n, "labels": na + n,
            "band_ops": 2 * (na + n), "status": "commit_inferred", "lo": a, "hi": b}


def summ(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "probes": round(st.fmean(r["probes"] for r in rs), 3),
                  "band_ops": round(st.fmean(r["band_ops"] for r in rs), 1)}
    return out


def main():
    res = json.loads((HERE / "AUDIT2_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    by = {(r["seed"], r["kind"], r["family"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for name, (fam, tb) in BANDS.items():
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, "BAND", name, i)]
                rec = {"seed": s, "kind": "BAND", "family": name, "i": i, "arms": {}}
                for a in ARMS_BAND:
                    h = ev(t, a, tb)
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "probes",
                              "labels", "band_ops", "status", "lo", "hi"):
                        check(f"row {s}:{name}:{i} {a} {f}", h[f], got["arms"][a][f])
                rows.append(rec)
        for fname in ("COINCIDENT", "HEAD_ONLY"):
            fam = next(f for f in O.families() if f.name == fname)
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, fname, fname, i)]
                rec = {"seed": s, "kind": fname, "family": fname, "i": i, "arms": {}}
                for a in ARMS_BOUND:
                    h = ev(t, a, None)
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "probes",
                              "labels", "band_ops", "status", "lo", "hi"):
                        check(f"row {s}:{fname}:{i} {a} {f}", h[f], got["arms"][a][f])
                rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    band = [r for r in rows if r["kind"] == "BAND"]
    coin = [r for r in rows if r["kind"] == "COINCIDENT"]
    head = [r for r in rows if r["kind"] == "HEAD_ONLY"]
    agg = {"band": summ(band, ARMS_BAND),
           "per_band": {k: summ([r for r in band if r["family"] == k], ARMS_BAND)
                        for k in BANDS},
           "coincident": summ(coin, ARMS_BOUND),
           "head": summ(head, ARMS_BOUND)}
    for k, v in agg.items():
        if k == "per_band":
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

    b = agg["band"]
    h1 = b["INFER"]["solve"] >= 0.95 and b["INFER"]["false_rate"] <= 0.05
    h2 = all(agg["per_band"][k]["INFER"]["solve"] >= 0.90 for k in BANDS)
    h3 = b["INFER2"]["solve"] <= 0.10
    h4 = b["REFUSE"]["solve"] <= 0.05
    h5 = b["ORACLE"]["solve"] >= 0.95
    h6 = agg["coincident"]["INFER"]["solve"] <= 0.05
    h7 = (agg["head"]["NORMAL"]["false_rate"] <= 0.01
          and agg["head"]["INFER"]["false_rate"] <= 0.01)
    h8 = b["INFER"]["labels"] <= 24
    verdict = "AUDIT2_SOLVE_SUPPORTED" if all([h1, h2, h4, h5, h6, h7]) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("H8", h8), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent band-mechanism replay (OBS tasks imported read-only)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
