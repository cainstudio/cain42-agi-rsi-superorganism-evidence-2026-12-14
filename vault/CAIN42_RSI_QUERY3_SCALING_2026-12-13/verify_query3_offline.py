#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-QUERY-3.

Re-implements both nested program spaces, the generator, both strategies, the active loop and
the identification/error aggregates from scratch; compares with QUERY3_RESULTS.json. Compute
(ops) is not re-derived; the scientific endpoints (identification, post-identification error)
are. Reads only the prereg and results JSON; imports no CAIN code.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}
SMALL_TS, SMALL_KS = (8, 10, 12), (2, -2)
LARGE_TS = tuple(range(6, 17))
LARGE_KS = (-5, -4, -3, -2, -1, 2, 3, 4, 5)
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
PER_KIND = 12
BUDGETS = (1, 2, 3)


def idp(r):
    return lambda x, _r=RED[r]: _r(list(x))


def lsp(T, k, r):
    def f(x, _T=T, _k=k, _r=RED[r]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


def space(ts, ks):
    return [(f"id:{r}", idp(r)) for r in RED] + \
           [(f"ls:{T}:{k}:{r}", lsp(T, k, r)) for T, k, r in itertools.product(ts, ks, RED)]


SMALL = space(SMALL_TS, SMALL_KS)
LARGE = space(LARGE_TS, LARGE_KS)


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def build_q(T, k, r, seed, amb=True):
    rng = random.Random(f"abstainq|{T}|{k}|{r}|{seed}|{int(amb)}")
    fn = lsp(T, k, r)

    def gen(n, lo, hi):
        return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]

    if amb:
        vis = gen(9, 2, max(2, T - 2)); adv = gen(3, 2, max(2, T - 2))
    else:
        vis = gen(5, 2, max(2, T - 2)) + gen(4, T, T + 5); adv = gen(3, T - 1, T + 3)
    gen(3, 2, max(2, T - 2))
    hid = gen(8, T, T + 6)
    lengths = list(range(1, 2 * T + 7))
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(3)]
    check = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(4)]
    return {"T": T, "k": k, "r": r, "fn": fn, "pool": pool, "check": check,
            "vis": [(x, fn(x)) for x in vis] + [(x, fn(x)) for x in adv],
            "hid": [(x, fn(x)) for x in hid]}


def fit(sp, task):
    return [i for i, (_n, f) in enumerate(sp) if all(safe(f, x) == y for x, y in task["vis"])]


def nc(sp, members, check):
    return len({tuple(str(safe(sp[m][1], x)) for x in check) for m in members})


def choose(strategy, members, pred, sig, pool_n, rng):
    if strategy == "random":
        return rng.randrange(pool_n)
    bi, bk = 0, None
    for j in range(pool_n):
        groups = {}
        for m in members:
            groups.setdefault(str(pred[m][j]), []).append(m)
        parts = list(groups.values())
        if strategy == "pairwise":
            sz = [len(p) for p in parts]
            key = (sum(sz[a] * sz[b] for a in range(len(sz)) for b in range(a + 1, len(sz))), len(parts))
        elif strategy == "elim":
            key = (sum((len(p) / len(members)) * (1.0 if len({sig[m] for m in p}) == 1 else 0.0)
                       for p in parts), -len(parts))
        else:
            key = (0,)
        if bk is None or key > bk:
            bi, bk = j, key
    return bi


def active(sp, task, strategy, budget, seed):
    rng = random.Random(f"active|{strategy}|{seed}|{task['T']}|{task['k']}|{task['r']}")
    members = fit(sp, task)
    pred = {i: [safe(sp[i][1], x) for x in task["pool"]] for i in members}
    sig = {i: tuple(str(safe(sp[i][1], x)) for x in task["check"]) for i in members}
    hist, nq = [], 0
    while nq < budget and members and nc(sp, members, task["check"]) > 1:
        j = choose(strategy, members, pred, sig, len(task["pool"]), rng)
        t = 0
        while str(j) in hist and t < len(task["pool"]):
            j = (j + 1) % len(task["pool"]); t += 1
        hist.append(str(j))
        y = task["fn"](task["pool"][j])
        members = [m for m in members if pred[m][j] == y]
        nq += 1
    ident = bool(members) and nc(sp, members, task["check"]) == 1
    corr = bool(ident and all(safe(sp[members[0]][1], x) == y for x, y in task["hid"]))
    return {"identified": ident, "correct": corr, "queries": nq}


def summarise(rows, budget):
    out = {"n": len(rows)}
    for name, sp in (("SMALL", SMALL), ("LARGE", LARGE)):
        for stg in ("elim", "pairwise"):
            a = f"{name}:{stg}"
            ident = [r[a]["identified"] and r[a]["queries"] <= budget for r in rows]
            ok = [r[a]["correct"] if r[a]["queries"] <= budget else False for r in rows]
            ni = sum(1 for x in ident if x)
            out[a] = {"ident_rate": round(ni / len(rows), 6),
                      "post_ident_error": round(sum(1 for x, y in zip(ident, ok) if x and not y) / max(1, ni), 6),
                      "solved_rate": round(sum(1 for x, y in zip(ident, ok) if x and y) / len(rows), 6)}
    return out


def main():
    pub = json.loads((HERE / "QUERY3_RESULTS.json").read_text())
    assert hashlib.sha256((HERE / "QUERY3_PREREGISTRATION.json").read_bytes()).hexdigest() == pub["prereg_sha256"]
    rows = []
    for seed in pub["test_seeds"]:
        for T, k, r in GRID:
            for i in range(PER_KIND):
                task = build_q(T, k, r, seed * 100 + i, True)
                rec = {}
                for name, sp in (("SMALL", SMALL), ("LARGE", LARGE)):
                    for stg in ("elim", "pairwise"):
                        rec[f"{name}:{stg}"] = active(sp, task, stg, max(BUDGETS), seed)
                rows.append(rec)
        print("seed", seed, "done", flush=True)
    ok = True
    for b in BUDGETS:
        mine = summarise(rows, b); pg = pub["aggregate"][f"b{b}"]
        for a in ("SMALL:elim", "SMALL:pairwise", "LARGE:elim", "LARGE:pairwise"):
            for f in ("ident_rate", "solved_rate", "post_ident_error"):
                same = abs(mine[a][f] - pg[a][f]) <= 1e-9
                ok &= same
                if not same:
                    print(f"MISMATCH b{b} {a} {f} {mine[a][f]} vs {pg[a][f]}")
    print("QUERY3 VERIFIED" if ok else "QUERY3 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
