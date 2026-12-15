#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-QUERY-1.

Re-implements the 104-program space, the query-task generator, the four information
strategies, the active identification loop and every aggregate from scratch, and compares
with QUERY1_RESULTS.json. No CAIN imports; reads only the prereg and results JSON.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import random
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}
TS, KS = (6, 8, 10, 12, 16), (-3, -2, -1, 2, 3)
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
STRATS = ("random", "max_distinct", "split_entropy", "pairwise")
BUDGETS = (1, 2, 3, 5)


def idp(r):
    return lambda x, _r=RED[r]: _r(list(x))


def lsp(T, k, r):
    def f(x, _T=T, _k=k, _r=RED[r]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


SPACE = [(f"id:{r}", idp(r), 1) for r in RED] + \
        [(f"ls:{T}:{k}:{r}", lsp(T, k, r), 3) for T, k, r in itertools.product(TS, KS, RED)]


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def build_q(T, k, r, seed, amb):
    rng = random.Random(f"abstainq|{T}|{k}|{r}|{seed}|{int(amb)}")
    fn = lsp(T, k, r)

    def gen(n, lo, hi):
        return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]

    if amb:
        vis = gen(9, 2, max(2, T - 2)); adv = gen(3, 2, max(2, T - 2))
    else:
        vis = gen(5, 2, max(2, T - 2)) + gen(4, T, T + 5); adv = gen(3, T - 1, T + 3)
    val = gen(3, 2, max(2, T - 2)); hid = gen(8, T, T + 6)
    lengths = list(range(1, 2 * T + 7))
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(3)]
    check = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(4)]
    return {"T": T, "k": k, "r": r, "amb": amb, "fn": fn,
            "vis": [(x, fn(x)) for x in vis] + [(x, fn(x)) for x in adv],
            "hid": [(x, fn(x)) for x in hid], "pool": pool, "check": check}


def fit(task):
    return [p for p in SPACE if all(safe(p[1], x) == y for x, y in task["vis"])]


def pick(progs, pool, strategy, rng):
    if strategy == "random":
        return rng.randrange(len(pool))
    bi, bk = 0, None
    for i, x in enumerate(pool):
        vals = {}
        for p in progs:
            vals.setdefault(str(safe(p[1], x)), []).append(p)
        if strategy == "max_distinct":
            kk = (len(vals), -max(len(v) for v in vals.values()))
        elif strategy == "split_entropy":
            kk = (-max(len(v) for v in vals.values()), len(vals))
        elif strategy == "pairwise":
            sz = [len(v) for v in vals.values()]
            seps = sum(sz[a] * sz[b] for a in range(len(sz)) for b in range(a + 1, len(sz)))
            kk = (seps, len(vals))
        else:
            kk = (len(vals),)
        if bk is None or kk > bk:
            bi, bk = i, kk
    return bi


def active(task, strategy, budget, seed):
    rng = random.Random(f"active|{strategy}|{seed}|{task['T']}|{task['k']}|{task['r']}")
    cons = fit(task)
    ops = 0
    for p in SPACE:
        for x, y in task["vis"]:
            ops += 1
            if safe(p[1], x) != y:
                break
    check = task["check"]

    def nc(ps):
        return len({tuple(str(safe(p[1], x)) for x in check) for p in ps})

    nq = 0
    hist = []
    while nq < budget and nc(cons) > 1:
        i = pick(cons, task["pool"], strategy, rng)
        tries = 0
        while str(i) in hist and tries < len(task["pool"]):
            i = (i + 1) % len(task["pool"]); tries += 1
        hist.append(str(i))
        x = task["pool"][i]
        y = task["fn"](x)
        ops += len(cons) + 1
        cons = [p for p in cons if safe(p[1], x) == y]
        nq += 1
        if not cons:
            break
    ident = bool(cons) and nc(cons) == 1
    corr = bool(cons and all(safe(cons[0][1], x) == y for x, y in task["hid"]))
    return {"identified": ident, "queries": nq, "correct": corr, "ops": ops}


def summary(rows, budget, amb=None):
    R = [r for r in rows if amb is None or r["amb"] == amb]
    out = {"n": len(R)}
    for a in ("NONE",) + STRATS:
        if a == "NONE":
            ident = [r["none"]["identified"] for r in R]; q = [0] * len(R)
            ok = [r["none"]["correct"] for r in R]; ops = [r["none"]["ops"] for r in R]
        else:
            ident = [r[a]["identified"] and r[a]["queries"] <= budget for r in R]
            q = [min(r[a]["queries"], budget) for r in R]
            ok = [r[a]["correct"] if r[a]["queries"] <= budget else False for r in R]
            ops = [r[a]["ops"] for r in R]
        ni = sum(1 for x in ident if x)
        out[a] = {"ident_rate": round(ni / len(R), 6), "mean_queries": round(st.fmean(q), 3),
                  "post_ident_error": round(sum(1 for x, y in zip(ident, ok) if x and not y) / max(1, ni), 6),
                  "solved_rate": round(sum(1 for x, y in zip(ident, ok) if x and y) / len(R), 6),
                  "mean_ops": round(st.fmean(ops), 1)}
    return out


def main():
    pub = json.loads((HERE / "QUERY1_RESULTS.json").read_text())
    pre = json.loads((HERE / "QUERY1_PREREGISTRATION.json").read_text())
    assert hashlib.sha256((HERE / "QUERY1_PREREGISTRATION.json").read_bytes()).hexdigest() == pub["prereg_sha256"]
    rows = []
    for seed in pub["test_seeds"]:
        for T, k, r in GRID:
            for amb in (True, False):
                task = build_q(T, k, r, seed, amb)
                cons = fit(task)
                check = task["check"]
                uniq = len({tuple(str(safe(p[1], x)) for x in check) for p in cons}) == 1
                ops = 0
                for p in SPACE:
                    for x, y in task["vis"]:
                        ops += 1
                        if safe(p[1], x) != y:
                            break
                none = {"identified": bool(cons and uniq), "queries": 0,
                        "correct": bool(cons and uniq and all(safe(cons[0][1], x) == y for x, y in task["hid"])),
                        "ops": ops}
                rec = {"amb": amb, "none": none,
                       **{s: active(task, s, max(BUDGETS), seed) for s in STRATS}}
                rows.append(rec)
    ok = True
    for b in BUDGETS:
        for grp, amb in (("all", None), ("ambiguous", True), ("identifiable", False)):
            mine = summary(rows, b, amb); pubg = pub["aggregate"][f"b{b}"][grp]
            for a in ("NONE",) + STRATS:
                for f in ("ident_rate", "post_ident_error", "solved_rate"):
                    same = abs(mine[a][f] - pubg[a][f]) <= 1e-9
                    ok &= same
                    if not same:
                        print(f"MISMATCH b{b} {grp} {a} {f} mine={mine[a][f]} pub={pubg[a][f]}")
                same = abs(mine[a]["mean_ops"] - pubg[a]["mean_ops"]) <= 0.11
                ok &= same
                if not same:
                    print(f"MISMATCH ops b{b} {grp} {a} mine={mine[a]['mean_ops']} pub={pubg[a]['mean_ops']}")
    print("QUERY1 VERIFIED" if ok else "QUERY1 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
