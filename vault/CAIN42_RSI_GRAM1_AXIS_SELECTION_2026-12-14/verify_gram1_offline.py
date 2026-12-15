#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-GRAM-1.

Re-implements, without importing any CAIN module, the four declared axes, the two held-out axes,
the 27-input ladder battery, the threshold-interval inference, the minimal-threshold prior, the
six shared validation probes, every arm, the task builders, and the aggregate/verdict logic.  It
replays all rows of GRAM1_RESULTS.json and fails on any mismatch.

Internal reproducibility of the recorded computation only; not an external replication.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER = 16
IN_CELLS = {"maxabs": (3, 8, 15), "len": (3, 6, 10),
            "sumabs": (8, 20, 35), "firstabs": (2, 5, 9)}
HELD_CELLS = {"range": (12, 20), "posneg": (2, 5)}
ARMS = ("SELECTOR", "FIXED_MAXABS", "FIXED_LEN", "FIXED_SUMABS", "FIXED_FIRSTABS",
        "ORACLE_AXIS", "RANDOM_AXIS", "NORMAL_BRANCH", "ABSTAIN")
FIXED = ("FIXED_MAXABS", "FIXED_LEN", "FIXED_SUMABS", "FIXED_FIRSTABS")
VALID_N = 6

AXES = {"maxabs": lambda x: max((abs(v) for v in x), default=0),
        "len": len,
        "sumabs": lambda x: abs(sum(x)),
        "firstabs": lambda x: abs(x[0]) if x else 0}
HELDOUT = {"range": lambda x: (max(x) - min(x)) if x else 0,
           "posneg": lambda x: sum(1 for v in x if v > 0) - sum(1 for v in x if v < 0)}
AXIS_ORDER = ("maxabs", "len", "sumabs", "firstabs")


def battery():
    out = []
    for v in (1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 32, 64):
        out.append([v] * 6)
    for L in (2, 4, 6, 8, 12, 16, 24, 32):
        out.append([1] * L)
    for v in (1, 4, 16):
        out.append([v, -v] * 3)
    for L in (4, 8, 16):
        out.append(list(range(1, L + 1)))
    return out


BATTERY = battery()


def interval(axis, obs):
    phi = AXES[axis] if axis in AXES else HELDOUT[axis]
    lo, hi = -10 ** 18, 10 ** 18
    for x, y in obs:
        v = phi(x)
        s = sum(x)
        if y == 0 and s == 0:
            continue
        if y == s:
            lo = max(lo, v)
        elif y == 0:
            hi = min(hi, v - 1)
        else:
            return None
    return (lo, hi) if lo <= hi else None


def boundary_normal(axis, theta):
    if axis == "maxabs":
        return [theta] * 3
    if axis == "len":
        return [1] * max(1, theta)
    if axis == "sumabs":
        return [theta // 2] * 2 if theta % 2 == 0 else [theta]
    if axis == "firstabs":
        return [theta, 0, 0]
    if axis == "range":
        return [theta, 0]
    if axis == "posneg":
        return [1] * (theta + 1) + [-1]
    return None


def build_task(seed, axis, theta, family):
    rng = random.Random(f"gram1|{family}|{theta}|{seed}")
    phi = AXES.get(axis) or HELDOUT[axis]

    def normal(x):
        return phi(x) <= theta

    def fn(x):
        return sum(x) if normal(x) else 0

    def sample_normal():
        for _ in range(6000):
            x = [rng.randint(-5, 5) for _ in range(rng.randint(2, 6))]
            if normal(x):
                return x
        return [1, 1]

    vis = [sample_normal() for _ in range(7)]
    b = boundary_normal(axis, theta)
    if b is not None and normal(b):
        vis.append(b)
    hid = [[rng.randint(-20, 20) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    pool = [[rng.randint(-20, 20) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": family, "axis": axis, "theta": theta, "name": f"{axis}:{theta}",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool}


def build_coincident(seed):
    rng = random.Random(f"gram1|coincident|{seed}")
    vis = [[rng.randint(-5, 5) for _ in range(rng.randint(2, 6))] for _ in range(8)]
    hid = [[rng.randint(-20, 20) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    hidset = {tuple(x) for x in hid}

    def fn(x):
        return sum(x) + (1 if tuple(x) in hidset else 0)

    pool = [[rng.randint(-20, 20) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "COINCIDENT", "axis": "none", "theta": 0, "name": "sum_except_hidden",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool}


def validation_inputs(seed, task):
    rng = random.Random(f"gram1val|{seed}|{task['name']}")
    return [[rng.randint(-20, 20) for _ in range(rng.randint(1, 14))] for _ in range(VALID_N)]


def candidate(axis, theta):
    phi = AXES.get(axis) or HELDOUT[axis]
    return lambda x, _p=phi, _t=theta: sum(x) if _p(x) <= _t else 0


def evaluate(task, arm, seed):
    obs = list(task["visible"])
    ops = len(task["visible"])
    for x in BATTERY:
        y = task["fn"](x)
        obs.append((x, y))
        ops += 2
    cands = []
    for axis in AXIS_ORDER:
        iv = interval(axis, obs)
        ops += len(obs)
        if iv is not None:
            cands.append({"axis": axis, "theta": int(iv[0]), "width": iv[1] - iv[0]})
    if arm.startswith("FIXED_"):
        want = arm.split("_", 1)[1].lower()
        cands = [c for c in cands if c["axis"] == want]
    elif arm == "ORACLE_AXIS":
        cands = [c for c in cands if c["axis"] == task["axis"]]
        if not cands and task["axis"] in HELDOUT:
            iv = interval(task["axis"], obs)
            ops += len(obs)
            if iv is not None:
                cands = [{"axis": task["axis"], "theta": int(iv[0]),
                          "width": iv[1] - iv[0]}]
    elif arm == "NORMAL_BRANCH":
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": bool(ok), "abstained": False,
                "false_commit": bool(not ok), "axis": "sum", "theta": None,
                "labels": 0, "ops": ops, "status": "normal_branch"}
    if arm == "ABSTAIN" or not cands:
        return {"identified": False, "correct": False, "abstained": True,
                "false_commit": False, "axis": None, "theta": None, "labels": len(BATTERY),
                "ops": ops, "status": "abstain" if arm == "ABSTAIN" else "no_candidate"}
    probes = validation_inputs(seed, task)
    labels = [task["fn"](x) for x in probes]
    ops += 2 * len(probes)
    survivors = []
    for c in cands:
        fn = candidate(c["axis"], c["theta"])
        ops += len(probes)
        if all(fn(x) == y for x, y in zip(probes, labels)):
            survivors.append(c)
    if not survivors:
        return {"identified": False, "correct": False, "abstained": True,
                "false_commit": False, "axis": None, "theta": None,
                "labels": len(BATTERY), "ops": ops, "status": "rejected"}
    if arm == "RANDOM_AXIS":
        c = random.Random(f"gram1rand|{seed}|{task['name']}").choice(survivors)
    else:
        c = min(survivors, key=lambda q: (
            q["width"], AXIS_ORDER.index(q["axis"]) if q["axis"] in AXIS_ORDER
            else len(AXIS_ORDER)))
    fn = candidate(c["axis"], c["theta"])
    ok = all(fn(x) == y for x, y in task["hidden"])
    return {"identified": True, "correct": bool(ok), "abstained": False,
            "false_commit": bool(not ok), "axis": c["axis"], "theta": c["theta"],
            "labels": len(BATTERY) + len(probes), "ops": ops, "status": "commit"}


def summarise(rows, labels):
    out = {"n": len(rows)}
    for lab in labels:
        pairs = [(r, r["arms"][lab]) for r in rows]
        rs = [a for _, a in pairs]
        fc = sum(1 for r in rs if r["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                    "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                    "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                    "axis_recovery": round(st.fmean(
                        row["true_axis"] == a["axis"]
                        for row, a in pairs if a["correct"]), 6)
                    if any(a["correct"] for a in rs) else 0.0,
                    "labels": round(st.fmean(r["labels"] for r in rs), 3),
                    "ops": round(st.fmean(r["ops"] for r in rs), 1)}
    return out


def main():
    res = json.loads((HERE / "GRAM1_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    failures = []

    def check(name, got, want):
        if isinstance(want, float):
            ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want))
        else:
            ok = got == want
        if not ok:
            failures.append(f"{name}: got {got!r} want {want!r}")

    by = {(r["seed"], r["kind"], r["axis"], r["theta"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for kind, cells in (("IN", IN_CELLS), ("HELD", HELD_CELLS)):
            for axis, ths in cells.items():
                for th in ths:
                    for i in range(PER):
                        t = build_task(s * 100 + i, axis, th, axis)
                        got = by[(s, kind, axis, th, i)]
                        arms = ARMS if kind == "IN" else ("SELECTOR", "ORACLE_AXIS",
                                                          "ABSTAIN", "NORMAL_BRANCH")
                        rec = {"seed": s, "kind": kind, "axis": axis, "theta": th, "i": i,
                               "true_axis": axis, "arms": {}}
                        for a in arms:
                            h = evaluate(t, a, s)
                            rec["arms"][a] = h
                            for f in ("correct", "false_commit", "abstained", "axis",
                                      "theta", "labels", "ops", "status"):
                                check(f"row {s}:{axis}:{th}:{i} {a} {f}",
                                      h[f], got["arms"][a][f])
                        rows.append(rec)
        for i in range(PER):
            t = build_coincident(s * 100 + i)
            got = by[(s, "COINCIDENT", "none", 0, i)]
            rec = {"seed": s, "kind": "COINCIDENT", "axis": "none", "theta": 0, "i": i,
                   "true_axis": "none", "arms": {}}
            for a in ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"):
                h = evaluate(t, a, s)
                rec["arms"][a] = h
                for f in ("correct", "false_commit", "abstained", "axis", "theta",
                          "labels", "ops", "status"):
                    check(f"row {s}:COINC:{i} {a} {f}", h[f], got["arms"][a][f])
            rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    in_rows = [r for r in rows if r["kind"] == "IN"]
    held_rows = [r for r in rows if r["kind"] == "HELD"]
    coin_rows = [r for r in rows if r["kind"] == "COINCIDENT"]
    agg = {"in_library": summarise(in_rows, ARMS),
           "per_axis": {ax: summarise([r for r in in_rows if r["axis"] == ax], ARMS)
                        for ax in IN_CELLS},
           "heldout": {ax: summarise([r for r in held_rows if r["axis"] == ax],
                                     ("SELECTOR", "ORACLE_AXIS", "ABSTAIN",
                                      "NORMAL_BRANCH")) for ax in HELD_CELLS},
           "coincident": summarise(coin_rows, ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"))}
    for k, v in agg.items():
        if k in ("in_library", "coincident"):
            for lab in v:
                if lab == "n":
                    continue
                for f, w in v[lab].items():
                    check(f"agg {k} {lab} {f}", res[k][lab][f], w)
        else:
            for sub, sv in v.items():
                for lab in sv:
                    if lab == "n":
                        continue
                    for f, w in sv[lab].items():
                        check(f"agg {k}.{sub} {lab} {f}", res[k][sub][lab][f], w)

    il = agg["in_library"]
    sel = il["SELECTOR"]
    best_fixed = max(il[a]["solve"] for a in FIXED)
    h1 = sel["solve"] >= 0.95 and sel["false_rate"] <= 0.01
    h2 = all(agg["per_axis"][ax]["SELECTOR"]["solve"] >= 0.90 for ax in IN_CELLS)
    h3 = sel["solve"] - best_fixed >= 0.50
    ho = agg["heldout"]
    h4 = (all(ho[ax]["SELECTOR"]["solve"] <= 0.05 and ho[ax]["SELECTOR"]["false_rate"] <= 0.02
              for ax in HELD_CELLS)
          and all(ho[ax]["ORACLE_AXIS"]["solve"] >= 0.95 for ax in HELD_CELLS))
    h5 = il["NORMAL_BRANCH"]["false_rate"] >= 0.90
    h6 = agg["coincident"]["SELECTOR"]["false_rate"] >= 0.95
    mean_fixed = st.fmean(il[a]["ops"] for a in FIXED)
    h7 = sel["ops"] <= 1.5 * mean_fixed
    h8 = sel["axis_recovery"] >= 0.95
    verdict = "GRAMMAR_SELECTION_SUPPORTED" if (h1 and h2 and h3 and h4 and h5 and h7) \
        else "NOT_SUPPORTED"
    got_v = res["verdicts"]
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("H8", h8), ("VERDICT", verdict)):
        check(f"verdict {key}", got_v[key], val)

    out = {"verifier": "zero-CAIN independent reimplementation",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(failures), "mismatches": failures[:20],
           "result": "VERIFIED" if not failures else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
