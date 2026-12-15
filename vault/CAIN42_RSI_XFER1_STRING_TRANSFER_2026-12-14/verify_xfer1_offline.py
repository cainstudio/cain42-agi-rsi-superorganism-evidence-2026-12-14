#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-XFER-1.

Re-implements, without importing any CAIN module, the string features, the four declared axes,
the two held-out axes, the string battery, the threshold-interval inference, the minimal-theta
prior, the shared validation probes, every arm, the task builders and the aggregate/verdict
logic.  Replays all rows of XFER1_RESULTS.json and fails on any mismatch.
"""
from __future__ import annotations

import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER = 16
IN_CELLS = {"len": (4, 8, 16), "distinct": (2, 4, 8),
            "max_ord": (100, 110, 122), "digit": (1, 3, 6)}
HELD_CELLS = {"n_a": (1, 3), "vowel": (2, 4)}
ARMS = ("SELECTOR", "FIXED_LEN", "FIXED_DISTINCT", "FIXED_MAXORD", "FIXED_DIGIT",
        "ORACLE_AXIS", "REFUSE", "NORMAL_BRANCH", "ABSTAIN")
FIXED = ("FIXED_LEN", "FIXED_DISTINCT", "FIXED_MAXORD", "FIXED_DIGIT")
VALID_N = 6
ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789"


def feats(x):
    n = len(x)
    return {"len": n, "distinct": len(set(x)),
            "max_ord": max((ord(c) for c in x), default=0),
            "digit": sum(1 for c in x if c.isdigit()),
            "vowel": sum(1 for c in x if c in "aeiou"),
            "n_a": x.count("a")}


AXES = {"len": lambda f: f["len"], "distinct": lambda f: f["distinct"],
        "max_ord": lambda f: f["max_ord"], "digit": lambda f: f["digit"]}
HELDOUT = {"vowel": lambda f: f["vowel"], "n_a": lambda f: f["n_a"]}
AXIS_ORDER = ("len", "distinct", "max_ord", "digit")


def battery():
    out = []
    for L in (2, 4, 8, 16):
        out += ["a" * L, "d" * L, "n" * L, "z" * L, "0" * L, "9" * L,
                "ab" * (L // 2), "abc"[:1] * L,
                ("abc" * (L // 3 + 1))[:L],
                "".join(chr(97 + (i % 26)) for i in range(L)),
                ("a0" * (L // 2 + 1))[:L],
                ("aeiou" * (L // 5 + 1))[:L]]
    return out


BATTERY = battery()


def interval(axis, obs):
    phi = AXES[axis] if axis in AXES else HELDOUT[axis]
    lo, hi = -10 ** 9, 10 ** 9
    for x, y in obs:
        v = phi(feats(x))
        b = len(x)
        if y == 0 and b == 0:
            continue
        if y == b:
            lo = max(lo, v)
        elif y == 0:
            hi = min(hi, v - 1)
        else:
            return None
    return (lo, hi) if lo <= hi else None


def boundary(axis, theta):
    if axis == "len":
        return "a" * max(1, theta)
    if axis == "distinct":
        return ("abcdefghijklmnopqrstuvwxyz" * 3)[:max(1, theta)]
    if axis == "max_ord":
        return chr(theta) * 3 if 0 < theta < 128 else "a" * 3
    if axis == "digit":
        return "0" * max(1, theta)
    if axis == "vowel":
        return "a" * max(1, theta) + "z"
    if axis == "n_a":
        return "a" * max(1, theta) + "z"
    return None


def build_task(seed, axis, theta, family):
    rng = random.Random(f"xfer1|{family}|{theta}|{seed}")
    phi = AXES.get(axis) or HELDOUT[axis]
    normal = lambda x: phi(feats(x)) <= theta

    def fn(x):
        return len(x) if normal(x) else 0

    def sample_normal():
        for _ in range(8000):
            x = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(2, 8)))
            if normal(x):
                return x
        return "aa"

    vis = [sample_normal() for _ in range(8)]
    b = boundary(axis, theta)
    if b and normal(b):
        vis.append(b)
    hid = ["".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 16)))
           for _ in range(12)]
    return {"kind": family, "axis": axis, "theta": theta, "name": f"{axis}:{theta}",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid]}


def build_coincident(seed):
    rng = random.Random(f"xfer1|coincident|{seed}")
    vis = ["".join(rng.choice(ALPHABET) for _ in range(rng.randint(2, 8))) for _ in range(8)]
    hid = ["".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 12))) for _ in range(12)]
    hs = set(hid)

    def fn(x):
        return len(x) + (1 if x in hs else 0)

    return {"kind": "COINCIDENT", "axis": "none", "theta": 0, "name": "len_except_hidden",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid]}


def validation(seed, task):
    rng = random.Random(f"xfer1val|{seed}|{task['name']}")
    return ["".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 16)))
            for _ in range(VALID_N)]


def cand(axis, theta):
    phi = AXES.get(axis) or HELDOUT[axis]
    return lambda x, _p=phi, _t=theta: len(x) if _p(feats(x)) <= _t else 0


def evaluate(task, arm, seed):
    obs = list(task["visible"])
    ops = len(task["visible"])
    for x in BATTERY:
        obs.append((x, task["fn"](x)))
        ops += 2
    cands = []
    for axis in AXIS_ORDER:
        iv = interval(axis, obs)
        ops += len(obs)
        if iv is not None:
            cands.append({"axis": axis, "theta": int(iv[0]), "width": iv[1] - iv[0]})
    FIXED_MAP = {"FIXED_LEN": "len", "FIXED_DISTINCT": "distinct",
                 "FIXED_MAXORD": "max_ord", "FIXED_DIGIT": "digit"}
    if arm in FIXED_MAP:
        cands = [c for c in cands if c["axis"] == FIXED_MAP[arm]]
    elif arm == "ORACLE_AXIS":
        cands = [c for c in cands if c["axis"] == task["axis"]]
        if not cands and task["axis"] in HELDOUT:
            iv = interval(task["axis"], obs)
            ops += len(obs)
            if iv is not None:
                cands = [{"axis": task["axis"], "theta": int(iv[0]),
                          "width": iv[1] - iv[0]}]
    elif arm == "NORMAL_BRANCH":
        ok = all(len(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": bool(ok), "abstained": False,
                "false_commit": bool(not ok), "axis": "len", "theta": None,
                "labels": 0, "ops": ops, "status": "normal_branch"}
    if arm in ("ABSTAIN", "REFUSE") or not cands:
        return {"identified": False, "correct": False, "abstained": True,
                "false_commit": False, "axis": None, "theta": None,
                "labels": len(BATTERY), "ops": ops,
                "status": "abstain" if arm in ("ABSTAIN", "REFUSE") else "no_candidate"}
    probes = validation(seed, task)
    labels = [task["fn"](x) for x in probes]
    ops += 2 * len(probes)
    survivors = []
    for c in cands:
        fn = cand(c["axis"], c["theta"])
        ops += len(probes)
        if all(fn(x) == y for x, y in zip(probes, labels)):
            survivors.append(c)
    if not survivors:
        return {"identified": False, "correct": False, "abstained": True,
                "false_commit": False, "axis": None, "theta": None,
                "labels": len(BATTERY), "ops": ops, "status": "rejected"}
    c = min(survivors, key=lambda q: (
        q["width"], AXIS_ORDER.index(q["axis"]) if q["axis"] in AXIS_ORDER
        else len(AXIS_ORDER)))
    fn = cand(c["axis"], c["theta"])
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
    res = json.loads((HERE / "XFER1_RESULTS.json").read_text())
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
                                                          "REFUSE", "NORMAL_BRANCH")
                        rec = {"seed": s, "kind": kind, "axis": axis, "theta": th, "i": i,
                               "true_axis": axis, "arms": {}}
                        for a in arms:
                            h = evaluate(t, a, s)
                            rec["arms"][a] = h
                            for f in ("correct", "false_commit", "abstained", "axis",
                                      "theta", "labels", "ops", "status"):
                                check(f"row {s}:{axis}:{th}:{i} {a} {f}", h[f],
                                      got["arms"][a][f])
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
    agg = {"in_domain": summarise(in_rows, ARMS),
           "per_axis": {ax: summarise([r for r in in_rows if r["axis"] == ax], ARMS)
                        for ax in IN_CELLS},
           "heldout": {ax: summarise([r for r in held_rows if r["axis"] == ax],
                                     ("SELECTOR", "ORACLE_AXIS", "REFUSE",
                                      "NORMAL_BRANCH")) for ax in HELD_CELLS},
           "coincident": summarise(coin_rows, ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"))}
    for k, v in agg.items():
        if k in ("in_domain", "coincident"):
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

    il = agg["in_domain"]
    sel = il["SELECTOR"]
    best_fixed = max(il[a]["solve"] for a in FIXED)
    h1 = sel["solve"] >= 0.95 and sel["false_rate"] <= 0.01
    h2 = all(agg["per_axis"][ax]["SELECTOR"]["solve"] >= 0.90 for ax in IN_CELLS)
    h3 = sel["solve"] - best_fixed >= 0.50
    ho = agg["heldout"]
    h4 = (all(ho[ax]["SELECTOR"]["solve"] <= 0.05 and
              ho[ax]["SELECTOR"]["false_rate"] <= 0.02 for ax in HELD_CELLS)
          and all(ho[ax]["ORACLE_AXIS"]["solve"] >= 0.95 for ax in HELD_CELLS))
    h5 = il["NORMAL_BRANCH"]["false_rate"] >= 0.90
    h6 = agg["coincident"]["SELECTOR"]["false_rate"] >= 0.95
    mean_fixed = st.fmean(il[a]["ops"] for a in FIXED)
    h7 = sel["ops"] <= 1.5 * mean_fixed
    h8 = sel["axis_recovery"] >= 0.95
    verdict = "TRANSFER_SUPPORTED" if (h1 and h2 and h3 and h4 and h5 and h7) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("H8", h8), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)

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
