#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-BUDGET-1.

Re-implements the three nested spaces, the generator, the elimination rule, the adaptive
budget and every aggregate from scratch; compares with BUDGET1_RESULTS.json. Reads only the
prereg and results JSON; imports no CAIN code.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import pathlib
import random
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}
DEFS = {"S1": (tuple(range(8, 13, 2)), (2, -2)),
        "S2": (tuple(range(6, 17)), tuple(k for k in range(-5, 6) if k)),
        "S3": (tuple(range(4, 26)), tuple(k for k in range(-8, 9) if k))}
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2) for r in ("sum", "max", "last", "abs_max")]
PER, MAXB = 12, 8


def idp(r):
    return lambda x, _r=RED[r]: _r(list(x))


def lsp(T, k, r):
    def f(x, _T=T, _k=k, _r=RED[r]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


def mk(ts, ks):
    return [(f"id:{r}", idp(r)) for r in RED] + \
           [(f"ls:{T}:{k}:{r}", lsp(T, k, r)) for T, k, r in itertools.product(ts, ks, RED)]


SPACES = {n: mk(ts, ks) for n, (ts, ks) in DEFS.items()}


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


def active(sp, task, seed):
    rng = random.Random(f"active|{seed}|{task['T']}|{task['k']}|{task['r']}")
    members = [i for i, (_n, f) in enumerate(sp) if all(safe(f, x) == y for x, y in task["vis"])]
    pred = {i: [safe(sp[i][1], x) for x in task["pool"]] for i in members}
    sig = {i: tuple(str(safe(sp[i][1], x)) for x in task["check"]) for i in members}

    def nc(ms):
        return len({sig[m] for m in ms})

    c0 = nc(members)
    planned = math.ceil(math.log2(c0)) if c0 > 1 else 0
    hist, nq = [], 0
    while nq < MAXB and members and nc(members) > 1:
        n = len(members); bi, bk = 0, None
        for j in range(len(task["pool"])):
            groups = {}
            for m in members:
                groups.setdefault(str(pred[m][j]), []).append(m)
            parts = list(groups.values())
            key = (sum((len(p) / n) * (1.0 if len({sig[m] for m in p}) == 1 else 0.0) for p in parts), -len(parts))
            if bk is None or key > bk:
                bi, bk = j, key
        t = 0
        while str(bi) in hist and t < len(task["pool"]):
            bi = (bi + 1) % len(task["pool"]); t += 1
        hist.append(str(bi))
        y = task["fn"](task["pool"][bi])
        members = [m for m in members if pred[m][bi] == y]
        nq += 1
    ident = bool(members) and nc(members) == 1
    corr = bool(ident and all(safe(sp[members[0]][1], x) == y for x, y in task["hid"]))
    return {"identified": ident, "correct": corr, "needed": nq, "c0": c0, "planned": planned}


def summarise(rows):
    out = {"n": len(rows)}
    for name in ("S1", "S2", "S3"):
        R = [r for r in rows if r["space"] == name]
        ni = sum(1 for r in R if r["identified"])
        out[name] = {
            "adaptive_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= r["planned"]) else 0 for r in R), 6),
            "fixed1_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= 1) else 0 for r in R), 6),
            "fixed2_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= 2) else 0 for r in R), 6),
            "fixed3_ident": round(st.fmean(1 if (r["identified"] and r["needed"] <= 3) else 0 for r in R), 6),
            "planned_covers": round(st.fmean(1 if r["planned"] >= r["needed"] else 0 for r in R), 6),
            "post_ident_error": round(sum(1 for r in R if r["identified"] and not r["correct"]) / max(1, ni), 6),
        }
    return out


def verify_one(seed, pub):
    rows = []
    for name in ("S1", "S2", "S3"):
        sp = SPACES[name]
        for T, k, r in GRID:
            for i in range(PER):
                a = active(sp, build(T, k, r, seed * 100 + i), seed)
                rows.append({"space": name, **a})
    mine = summarise(rows)
    ref = pub["per_seed"][str(seed)]
    ok = True
    for name in ("S1", "S2", "S3"):
        for f in ("adaptive_ident", "fixed1_ident", "fixed2_ident", "fixed3_ident",
                  "planned_covers", "post_ident_error"):
            same = abs(mine[name][f] - ref[name][f]) <= 1e-9
            ok &= same
            if not same:
                print(f"MISMATCH seed {seed} {name} {f} {mine[name][f]} vs {ref[name][f]}")
    print(f"SEED {seed} {'OK' if ok else 'FAIL'}", flush=True)
    return ok


def main():
    pub = json.loads((HERE / "BUDGET1_RESULTS.json").read_text())
    assert hashlib.sha256((HERE / "BUDGET1_PREREGISTRATION.json").read_bytes()).hexdigest() == pub["prereg_sha256"]
    if len(__import__("sys").argv) > 1:
        arg = __import__("sys").argv[1]
        if arg == "--consistency":
            ok = True
            for name in ("S1", "S2", "S3"):
                for f in ("adaptive_ident", "fixed1_ident", "fixed2_ident", "fixed3_ident",
                          "planned_covers", "post_ident_error"):
                    vals = [pub["per_seed"][str(s)][name][f] for s in pub["test_seeds"]]
                    mean = st.fmean(vals)
                    same = abs(mean - pub["aggregate"][name][f]) <= 1e-6
                    ok &= same
                    if not same:
                        print(f"AGGREGATE MISMATCH {name} {f} {mean} vs {pub['aggregate'][name][f]}")
            print("BUDGET1 CONSISTENCY OK" if ok else "BUDGET1 CONSISTENCY FAILED")
            return 0 if ok else 1
        ok = verify_one(int(arg), pub)
        return 0 if ok else 1
    rows = []
    for seed in pub["test_seeds"]:
        for name in ("S1", "S2", "S3"):
            sp = SPACES[name]
            for T, k, r in GRID:
                for i in range(PER):
                    a = active(sp, build(T, k, r, seed * 100 + i), seed)
                    rows.append({"space": name, **a})
        print("seed", seed, "done", flush=True)
    mine = summarise(rows)
    ok = True
    for name in ("S1", "S2", "S3"):
        for f in ("adaptive_ident", "fixed1_ident", "fixed2_ident", "fixed3_ident",
                  "planned_covers", "post_ident_error"):
            same = abs(mine[name][f] - pub["aggregate"][name][f]) <= 1e-9
            ok &= same
            if not same:
                print(f"MISMATCH {name} {f} {mine[name][f]} vs {pub['aggregate'][name][f]}")
    print("BUDGET1 VERIFIED" if ok else "BUDGET1 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
