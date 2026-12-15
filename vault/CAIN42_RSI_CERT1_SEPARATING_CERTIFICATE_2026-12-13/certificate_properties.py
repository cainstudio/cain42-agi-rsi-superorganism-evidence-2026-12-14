#!/usr/bin/env python3
"""Certificate properties for the RSI-CERT-1 banks — zero-CAIN, standalone.

For BASE (28 programs) and UNION (34 programs) it computes the greedy certificate size and
checks by exhaustive search whether any 1- or 2-probe subset of the declared domain separates
every pair of behaviourally-distinct programs.  Output is descriptive; it is recomputed from the
bank definitions and does not read the results JSON.
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}
BASE_TS, BASE_KS = (8, 10, 12), (2, -2)


def identity(r): return lambda x, _r=RED[r]: _r(list(x))


def len_scale(T, k, r):
    def f(x, _T=T, _k=k, _r=RED[r]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


def parity(m): return lambda x, _m=m: sum(x) % _m
def first(x): return x[0] if x else 0
def thresh(c): return lambda x, _c=c: sum(1 for v in x if v > _c)


BASE = [(f"id:{r}", identity(r)) for r in RED] + \
       [(f"ls:{T}:{k}:{r}", len_scale(T, k, r)) for T, k, r in itertools.product(BASE_TS, BASE_KS, RED)]
INV = [(f"parity:{m}", parity(m)) for m in (2, 3)] + [("first", first)] + \
      [(f"thresh:{c}", thresh(c)) for c in (-3, 0, 3)]
UNION = BASE + INV


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def domain(lmax=32):
    out = []
    for n in range(1, lmax + 1):
        out.extend([[i + 1 for i in range(n)], [-(i + 1) for i in range(n)], [1] * n,
                    [(-1) ** i * (i + 1) for i in range(n)], [2 * (i + 1) for i in range(n)],
                    [0] * (n - 1) + [5], [(i % 9) - 4 for i in range(n)]])
    return out


DOM = domain()


def properties(space):
    seen, reps = set(), []
    for i, (_n, f) in enumerate(space):
        sig = tuple(str(safe(f, x)) for x in DOM)
        if sig not in seen:
            seen.add(sig); reps.append(i)
    pairs = list(itertools.combinations(range(len(reps)), 2))
    sig = [[safe(space[r][1], x) for x in DOM] for r in reps]
    sep = [frozenset(k for k, (a, b) in enumerate(pairs) if sig[a][j] != sig[b][j])
           for j in range(len(DOM))]
    allp = frozenset(range(len(pairs)))
    # greedy certificate
    need, chosen = set(pairs), []
    while need:
        best, bj = set(), None
        for j in range(len(DOM)):
            cov = {(a, b) for (a, b) in need if safe(space[a][1], DOM[j]) != safe(space[b][1], DOM[j])}
            if len(cov) > len(best):
                best, bj = cov, j
        if bj is None or not best:
            break
        chosen.append(bj); need -= best
    one = any(sep[j] == allp for j in range(len(DOM)))
    two = any((sep[i] | sep[j]) == allp for i, j in itertools.combinations(range(len(DOM)), 2))
    return {"programs": len(space), "behaviour_classes": len(reps), "class_pairs": len(pairs),
            "certificate_size": len(chosen), "two_probe_separator_exists": bool(two),
            "one_probe_separator_exists": bool(one)}


if __name__ == "__main__":
    out = {"BASE": properties(BASE), "UNION": properties(UNION)}
    print(json.dumps(out, indent=1))
