#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-BUDGET-2.

Re-implements the three spaces, the generator, the elimination rule, the expected-depth
estimator and the hybrid budget from scratch; compares per-seed aggregates with
BUDGET2_RESULTS.json. Usage: `--consistency`, `<seed>`, or no argument for all seeds.
Reads only the prereg and results JSON; imports no CAIN code.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}
SPACE_DEFS = {
    "S1": (tuple(range(8, 13, 2)), (2, -2)),
    "S2": (tuple(range(6, 17)), tuple(k for k in range(-5, 6) if k)),
    "S3": (tuple(range(4, 26)), tuple(k for k in range(-8, 9) if k)),
}
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
PER, MAXB, SMALL_C0 = 8, 8, 16


def idp(r):
    return lambda x, _r=RED[r]: _r(list(x))


def lsp(T, k, r):
    def f(x, _T=T, _k=k, _r=RED[r]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


def mk(ts, ks):
    return [(f"id:{r}", idp(r)) for r in RED] + \
           [(f"ls:{T}:{k}:{r}", lsp(T, k, r)) for T, k, r in itertools.product(ts, ks, RED)]


SPACES = {n: mk(ts, ks) for n, (ts, ks) in SPACE_DEFS.items()}


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def build(T, k, r, seed):
    rng = random.Random(f"abstainq|{T}|{k}|{r}|{seed}|1")
    fn = lsp(T, k, r)

    def gen(n, lo, hi):
        return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]

    vis = gen(9, 2, max(2, T - 2)) + gen(3, 2, max(2, T - 2))
    gen(3, 2, max(2, T - 2))
    hid = gen(8, T, T + 6)
    lengths = list(range(1, 2 * T + 7))
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(3)]
    check = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(4)]
    return {"T": T, "k": k, "r": r, "fn": fn, "pool": pool, "check": check,
            "vis": [(x, fn(x)) for x in vis], "hid": [(x, fn(x)) for x in hid]}


def run_task(sp, task, seed):
    rng = random.Random(f"active|{seed}|{task['T']}|{task['k']}|{task['r']}")
    members = []
    ops = 0
    for i, (_n, f) in enumerate(sp):
        ok = True
        for x, y in task["vis"]:
            ops += 1
            if safe(f, x) != y:
                ok = False
                break
        if ok:
            members.append(i)
    sig = {i: tuple(str(safe(sp[i][1], x)) for x in task["check"]) for i in members}

    def nc(ms):
        return len({sig[m] for m in ms})

    c0 = len({sig[m] for m in members})
    maxcls = 0
    if members:
        cls = {}
        for m in members:
            cls.setdefault(sig[m], 0)
            cls[sig[m]] += 1
        maxcls = max(cls.values())
    best = None
    for j in range(len(task["pool"])):
        parts = {}
        for m in members:
            parts.setdefault(str(safe(sp[m][1], task["pool"][j])), []).append(m)
        ps = list(parts.values())
        sing = sum((len(p) / len(members)) * (1.0 if len({sig[m] for m in p}) == 1 else 0.0) for p in ps)
        rem = sum((len(p) / len(members)) * math.log2(max(1, len({sig[m] for m in p}))) for p in ps)
        key = (sing, -rem)
        if best is None or key > best[0]:
            best = (key, 1.0 + rem)
    e_myopic = best[1] if best else 0.0
    scan_ops = len(members) * len(task["pool"])
    # active to MAXB
    hist, nq = [], 0
    while nq < MAXB and members and nc(members) > 1:
        n = len(members); bi, bk = 0, None
        for j in range(len(task["pool"])):
            groups = {}
            for m in members:
                groups.setdefault(str(safe(sp[m][1], task["pool"][j])), []).append(m)
            ps = list(groups.values())
            key = (sum((len(p) / n) * (1.0 if len({sig[m] for m in p}) == 1 else 0.0) for p in ps), -len(ps))
            if bk is None or key > bk:
                bi, bk = j, key
        t = 0
        while str(bi) in hist and t < len(task["pool"]):
            bi = (bi + 1) % len(task["pool"]); t += 1
        hist.append(str(bi))
        y = task["fn"](task["pool"][bi])
        ops += len(members) + 1
        members = [m for m in members if safe(sp[m][1], task["pool"][bi]) == y]
        nq += 1
    ident = bool(members) and nc(members) == 1
    corr = bool(ident and all(safe(sp[members[0]][1], x) == y for x, y in task["hid"]))
    return {"c0": c0, "maxcls": maxcls, "e_log": math.log2(c0) if c0 > 1 else 0.0,
            "e_myopic": e_myopic, "needed": nq, "identified": ident, "correct": corr,
            "ops": ops + scan_ops}


def summarise(rows):
    out = {"n": len(rows)}
    for name in ("S1", "S2", "S3"):
        R = [r for r in rows if r["space"] == name]
        ok = [r for r in R if r["identified"]]
        need = [r["needed"] for r in ok]
        out[name] = {
            "c0_median": st.median([r["c0"] for r in R]),
            "needed_mean": round(st.fmean(need), 3) if need else None,
            "mae_myopic": round(st.fmean(abs(r["e_myopic"] - r["needed"]) for r in ok), 4) if ok else None,
            "mae_log": round(st.fmean(abs(r["e_log"] - r["needed"]) for r in ok), 4) if ok else None,
            "coverage_log_margin": round(st.fmean(1 if (math.ceil(math.log2(r["c0"])) if r["c0"] > 1 else 0) + 1 >= r["needed"] else 0 for r in R), 6),
            "coverage_hybrid": round(st.fmean(1 if hybrid(r["c0"], r["e_myopic"]) >= r["needed"] else 0 for r in R), 6),
            "ident_hybrid": round(st.fmean(1 if (r["identified"] and r["needed"] <= hybrid(r["c0"], r["e_myopic"])) else 0 for r in R), 6),
            "planned_log": round(st.fmean((math.ceil(math.log2(r["c0"])) if r["c0"] > 1 else 0) + 1 for r in R), 3),
            "planned_hybrid": round(st.fmean(hybrid(r["c0"], r["e_myopic"]) for r in R), 3),
            "post_ident_error": round(sum(1 for r in ok if not r["correct"]) / max(1, len(ok)), 6),
        }
    return out


def hybrid(c0, e):
    if c0 <= 1:
        return 0
    if c0 <= SMALL_C0:
        return (math.ceil(math.log2(c0)) if c0 > 1 else 0) + 1
    return math.ceil(max(0.0, e)) + 1


def verify_one(seed, pub):
    rows = []
    for name in ("S1", "S2", "S3"):
        sp = SPACES[name]
        for T, k, r in GRID:
            for i in range(PER):
                rows.append({"space": name, **run_task(sp, build(T, k, r, seed * 100 + i), seed)})
    mine = summarise(rows); ref = pub["per_seed"][str(seed)]
    ok = True
    for name in ("S1", "S2", "S3"):
        for f in ref[name]:
            if f in ("programs",):
                continue
            mv, rv = mine[name].get(f), ref[name].get(f)
            if mv is None or rv is None:
                continue
            same = abs(mv - rv) <= 1e-4
            ok &= same
            if not same:
                print(f"MISMATCH seed {seed} {name} {f} {mv} vs {rv}")
    print(f"SEED {seed} {'OK' if ok else 'FAIL'}", flush=True)
    return ok


def main():
    pub = json.loads((HERE / "BUDGET2_RESULTS.json").read_text())
    assert hashlib.sha256((HERE / "BUDGET2_PREREGISTRATION.json").read_bytes()).hexdigest() == pub["prereg_sha256"]
    if len(sys.argv) > 1 and sys.argv[1] == "--consistency":
        ok = True
        for name in ("S1", "S2", "S3"):
            for f in ("coverage_log_margin", "coverage_hybrid", "ident_hybrid", "planned_log",
                      "planned_hybrid", "post_ident_error", "needed_mean",
                      "mae_myopic", "mae_log"):
                vals = [pub["per_seed"][str(s)][name][f] for s in pub["test_seeds"]]
                mean = st.fmean(vals)
                same = abs(mean - pub["aggregate"][name][f]) <= 1e-3
                ok &= same
                if not same:
                    print(f"AGGREGATE MISMATCH {name} {f} {mean} vs {pub['aggregate'][name][f]}")
        print("BUDGET2 CONSISTENCY OK" if ok else "BUDGET2 CONSISTENCY FAILED")
        return 0 if ok else 1
    if len(sys.argv) > 1:
        return 0 if verify_one(int(sys.argv[1]), pub) else 1
    return 0 if all(verify_one(s, pub) for s in pub["test_seeds"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
