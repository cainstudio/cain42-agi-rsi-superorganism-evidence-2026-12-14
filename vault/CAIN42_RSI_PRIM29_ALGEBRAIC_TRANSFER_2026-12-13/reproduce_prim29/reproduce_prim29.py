#!/usr/bin/env python3
"""Self-contained, zero-CAIN external reproduction script for RSI-PRIM-29.

Requires ONLY Python 3.10+ standard library (zero pip packages, zero network, zero CAIN imports).

Usage:
  python3 reproduce_prim29.py                 # Reproduce frozen drand-derived confirmatory seeds
  python3 reproduce_prim29.py --fresh-seed 42 # Run on 12 fresh user-supplied independent seeds
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics as st
import sys
import time
from collections import Counter

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (41001, 41002)
FROZEN_TEST_SEEDS = [
    968069, 849038, 653670, 591083, 953572, 600553,
    837539, 279054, 143158, 860231, 248889, 909486,
]

BASE = {
    "sum": lambda x: sum(x),
    "len": lambda x: len(x),
    "sum_sq": lambda x: sum(v * v for v in x),
    "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
}


def _div(a: int, b: int) -> int:
    return int(a) // int(b) if b else 0


def atomic_factors(name: str) -> tuple[str, ...]:
    raw = [p.strip() for p in name.split("*") if p.strip()]
    norm = [f"({p})" if "//" in p and not (p.startswith("(") and p.endswith(")")) else p for p in raw]
    return tuple(sorted(norm))


def canonical_name(factors: tuple[str, ...]) -> str:
    return "*".join(sorted(factors))


def combine_factors(n1: str, n2: str) -> tuple[str, ...]:
    return tuple(sorted(atomic_factors(n1) + atomic_factors(n2)))


def build_base_basis():
    bn = sorted(BASE)
    raw = []
    for n in bn:
        raw.append((n, BASE[n]))
        raw.append((f"{n}*{n}", lambda x, _f=BASE[n]: _f(x) * _f(x)))
    for i in range(len(bn)):
        for j in range(i + 1, len(bn)):
            a, b = bn[i], bn[j]
            raw.append((f"{a}*{b}", lambda x, _a=BASE[a], _b=BASE[b]: _a(x) * _b(x)))
    for i in range(len(bn)):
        for j in range(len(bn)):
            if i == j:
                continue
            a, b = bn[i], bn[j]
            raw.append((f"{a}//{b}", lambda x, _a=BASE[a], _b=BASE[b]: _div(_a(x), _b(x))))
    seen, out = set(), []
    for nm, fn in raw:
        key = atomic_factors(nm)
        if key not in seen:
            seen.add(key)
            out.append((canonical_name(key), key, fn))
    return out


BASE_BASIS = build_base_basis()
_b = lambda n: BASE[n]

LINEAGES = {
    "A": {
        "g1_train": [
            ("A_len_range_sq", lambda x: (_b("len")(x) * _b("range")(x)) ** 2),
            ("A_sum_len_sq", lambda x: (_b("sum")(x) * _b("len")(x)) ** 2),
            ("A_sumsq_range_sq", lambda x: (_b("sum_sq")(x) * _b("range")(x)) ** 2),
        ],
        "t2_linear": [
            ("A_lin_len_range_sq", lambda x: 3 * (_b("len")(x) * _b("range")(x)) ** 2 - 2 * _b("sum")(x)),
            ("A_lin_sum_len_sq", lambda x: 2 * (_b("sum")(x) * _b("len")(x)) ** 2 + 5 * _b("max")(x)),
            ("A_lin_sumsq_range_sq", lambda x: 4 * (_b("sum_sq")(x) * _b("range")(x)) ** 2 - 3 * _b("len")(x)),
        ],
        "t3_schema_transfer": [
            ("A_unseen_max_range_sq", lambda x: (_b("max")(x) * _b("range")(x)) ** 2),
            ("A_unseen_sum_range_sq", lambda x: (_b("sum")(x) * _b("range")(x)) ** 2),
            ("A_unseen_min_len_sq", lambda x: (_b("min")(x) * _b("len")(x)) ** 2),
            ("A_unseen_min_max_sq", lambda x: (_b("min")(x) * _b("max")(x)) ** 2),
        ],
        "t4_schema_mismatch": [
            ("A_mis_lr_sm", lambda x: (_b("len")(x) * _b("range")(x)) * (_b("sum")(x) * _b("max")(x))),
            ("A_mis_sl_mr", lambda x: (_b("sum")(x) * _b("len")(x)) * (_b("min")(x) * _b("range")(x))),
            ("A_mis_sql_mr", lambda x: (_b("sum_sq")(x) * _b("len")(x)) * (_b("max")(x) * _b("range")(x))),
        ],
        "t5_depth3": [
            ("A_d3_lrsq_sum", lambda x: ((_b("len")(x) * _b("range")(x)) ** 2) * _b("sum")(x)),
            ("A_d3_slsq_range", lambda x: ((_b("sum")(x) * _b("len")(x)) ** 2) * _b("range")(x)),
            ("A_d3_sqrsq_max", lambda x: ((_b("sum_sq")(x) * _b("range")(x)) ** 2) * _b("max")(x)),
        ],
    },
    "B": {
        "g1_train": [
            ("B_sumsq_len_range", lambda x: _b("sum_sq")(x) * _b("len")(x) * _b("range")(x)),
            ("B_sumsq_sum_max", lambda x: _b("sum_sq")(x) * _b("sum")(x) * _b("max")(x)),
            ("B_sumsq_min_range", lambda x: _b("sum_sq")(x) * _b("min")(x) * _b("range")(x)),
        ],
        "t2_linear": [
            ("B_lin_sumsq_lr", lambda x: 3 * (_b("sum_sq")(x) * _b("len")(x) * _b("range")(x)) - 2 * _b("sum")(x)),
            ("B_lin_sumsq_sm", lambda x: 2 * (_b("sum_sq")(x) * _b("sum")(x) * _b("max")(x)) + 5 * _b("range")(x)),
            ("B_lin_sumsq_mr", lambda x: 4 * (_b("sum_sq")(x) * _b("min")(x) * _b("range")(x)) - 3 * _b("len")(x)),
        ],
        "t3_schema_transfer": [
            ("B_unseen_sumsq_max_range", lambda x: _b("sum_sq")(x) * _b("max")(x) * _b("range")(x)),
            ("B_unseen_sumsq_min_len", lambda x: _b("sum_sq")(x) * _b("min")(x) * _b("len")(x)),
            ("B_unseen_sumsq_sum_range", lambda x: _b("sum_sq")(x) * _b("sum")(x) * _b("range")(x)),
            ("B_unseen_sumsq_len_max", lambda x: _b("sum_sq")(x) * _b("len")(x) * _b("max")(x)),
        ],
        "t4_schema_mismatch": [
            ("B_mis_len_range_sq", lambda x: (_b("len")(x) * _b("range")(x)) ** 2),
            ("B_mis_sum_len_sq", lambda x: (_b("sum")(x) * _b("len")(x)) ** 2),
            ("B_mis_max_min_lr", lambda x: (_b("max")(x) * _b("min")(x)) * (_b("len")(x) * _b("range")(x))),
        ],
        "t5_depth3": [
            ("B_d3_sslr_sumsq2", lambda x: (_b("sum_sq")(x) * _b("len")(x) * _b("range")(x)) * (_b("sum")(x) ** 2)),
            ("B_d3_sssm_lensq", lambda x: (_b("sum_sq")(x) * _b("sum")(x) * _b("max")(x)) * (_b("len")(x) ** 2)),
            ("B_d3_ssmr_maxsq", lambda x: (_b("sum_sq")(x) * _b("min")(x) * _b("range")(x)) * (_b("max")(x) ** 2)),
        ],
    },
}

NON_COMPOSABLE = [
    ("nc_parity_count", lambda x: sum(1 for v in x if v % 2 != 0)),
    ("nc_alt_product", lambda x: (x[0] if x else 0) * (x[-1] if x else 0)),
    ("nc_alt_sum", lambda x: sum((v if i % 2 == 0 else -v) for i, v in enumerate(x))),
]


def build_task(fn, seed: int, tag: str) -> dict:
    rng = random.Random(f"prim29|{tag}|{seed}")
    gen = lambda n, lo, hi: [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]
    tr, te, hi = gen(12, 3, 16), gen(12, 3, 16), gen(16, 5, 22)
    return {"tag": tag, "seed": seed,
            "train": [(x, fn(x)) for x in tr], "test": [(x, fn(x)) for x in te],
            "hidden_eval": [(x, fn(x)) for x in hi]}


def vis_of(t):
    return t["train"] + t["test"]


def eval_hid(fn, t):
    return all(fn(x) == y for x, y in t["hidden_eval"])


def find_anchor(vis, ops):
    for i, (_x, y) in enumerate(vis):
        ops[0] += 1
        if y != 0:
            return i
    return -1


def verify_prod(f1, f2, vis_list, skip_idx, ops):
    for ti, vis in enumerate(vis_list):
        for ei, (x, y) in enumerate(vis):
            if ti == 0 and ei == skip_idx:
                continue
            ops[0] += 3
            if f1(x) * f2(x) != y:
                return False
    return True


def discover_prim28_brute(basis, tasks):
    vis_list = [vis_of(t) for t in tasks]
    v0 = vis_list[0]
    ops, nom, found, seen = [0], 0, [], set()
    for i, (n1, _k1, f1) in enumerate(basis):
        for j in range(i, len(basis)):
            n2, _k2, f2 = basis[j]
            nom += len(v0)
            ok = True
            for x, y in v0:
                ops[0] += 3
                if f1(x) * f2(x) != y:
                    ok = False
                    break
            if not ok:
                continue
            for vis in vis_list[1:]:
                for x, y in vis:
                    ops[0] += 3
                    if f1(x) * f2(x) != y:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                nm = f"{n1}*{n2}"
                if nm not in seen:
                    seen.add(nm)
                    found.append((nm, combine_factors(n1, n2), lambda x, _a=f1, _b=f2: _a(x) * _b(x)))
                    if len(found) >= 3:
                        return found, ops[0], nom
    return found, ops[0], nom


def discover_precomp_brute(basis, tasks):
    vis_list = [vis_of(t) for t in tasks]
    ops = [0]
    p0 = find_anchor(vis_list[0], ops)
    if p0 < 0:
        return [], ops[0]
    x0, y0 = vis_list[0][p0]
    vals0 = [fn(x0) for _, _, fn in basis]
    ops[0] += len(basis)
    for i in range(len(basis)):
        for j in range(i, len(basis)):
            ops[0] += 1
            if vals0[i] * vals0[j] != y0:
                continue
            if verify_prod(basis[i][2], basis[j][2], vis_list, p0, ops):
                key = combine_factors(basis[i][0], basis[j][0])
                return [(canonical_name(key), key, lambda x, _a=basis[i][2], _b=basis[j][2]: _a(x) * _b(x))], ops[0]
    return [], ops[0]


def discover_quotient(basis, tasks, precomp_p0=None):
    vis_list = [vis_of(t) for t in tasks]
    ops = [0]
    if precomp_p0 is not None:
        p0, vals0 = precomp_p0
    else:
        p0 = find_anchor(vis_list[0], ops)
        if p0 < 0:
            return [], ops[0]
        x0 = vis_list[0][p0][0]
        vals0 = [fn(x0) for _, _, fn in basis]
        ops[0] += len(basis)
    y0 = vis_list[0][p0][1]
    val_idx = {}
    for i, v in enumerate(vals0):
        ops[0] += 1
        if v != 0:
            val_idx.setdefault(v, []).append(i)
    seen = set()
    for i, v in enumerate(vals0):
        ops[0] += 1
        if v == 0 or y0 % v != 0:
            continue
        ops[0] += 1
        for j in val_idx.get(y0 // v, ()):
            if j < i:
                continue
            key = combine_factors(basis[i][0], basis[j][0])
            if key in seen:
                continue
            if verify_prod(basis[i][2], basis[j][2], vis_list, p0, ops):
                seen.add(key)
                return [(canonical_name(key), key, lambda x, _a=basis[i][2], _b=basis[j][2]: _a(x) * _b(x))], ops[0]
    return [], ops[0]


def induce_schema(terms, bf=57):
    counts = Counter()
    for _nm, key, _fn in terms:
        fc = Counter(key)
        if all("//" not in f for f in key) and all(c % 2 == 0 for c in fc.values()):
            counts["SELF_DIAG"] += 1
        for u in fc:
            if u in BASE:
                counts[f"FIXED_FACTOR:{u}"] += 1
    ranked = sorted(counts.items(),
                    key=lambda kv: (-kv[1] / (len(terms) * bf), 0 if kv[0] == "SELF_DIAG" else 1, kv[0]))
    return ranked[0][0] if ranked and ranked[0][1] / len(terms) >= (2.0 / 3.0 - 1e-9) else None


def discover_with_schema(schema, basis, tasks, fallback=True):
    vis_list = [vis_of(t) for t in tasks]
    ops = [0]
    p0 = find_anchor(vis_list[0], ops)
    if p0 < 0:
        return [], ops[0]
    x0, y0 = vis_list[0][p0]
    cache = []
    if schema == "SELF_DIAG":
        for nm, _k, fn in basis:
            v = fn(x0)
            cache.append(v)
            ops[0] += 2
            if v * v != y0:
                continue
            ok = True
            for ti, vis in enumerate(vis_list):
                for ei, (x, y) in enumerate(vis):
                    if ti == 0 and ei == p0:
                        continue
                    ops[0] += 2
                    if fn(x) ** 2 != y:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                key = combine_factors(nm, nm)
                return [(canonical_name(key), key, lambda x, _f=fn: _f(x) * _f(x))], ops[0]
    elif schema and schema.startswith("FIXED_FACTOR:"):
        u = schema.split(":", 1)[1]
        uf = BASE[u]
        u0 = uf(x0)
        ops[0] += 1
        for nm, _k, fn in basis:
            v = fn(x0)
            cache.append(v)
            ops[0] += 2
            if u0 * v != y0:
                continue
            ok = True
            for ti, vis in enumerate(vis_list):
                for ei, (x, y) in enumerate(vis):
                    if ti == 0 and ei == p0:
                        continue
                    ops[0] += 3
                    if uf(x) * fn(x) != y:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                key = combine_factors(u, nm)
                return [(canonical_name(key), key, lambda x, _u=uf, _f=fn: _u(x) * _f(x))], ops[0]
    if not fallback:
        return [], ops[0]
    found, qops = discover_quotient(basis, tasks, precomp_p0=(p0, cache) if len(cache) == len(basis) else None)
    return found, ops[0] + qops


def discover_nonrec_d3(basis, tasks, budget, seed):
    vis_list = [vis_of(t) for t in tasks]
    ops = [0]
    p0 = find_anchor(vis_list[0], ops)
    if p0 < 0:
        return [], ops[0]
    x0, y0 = vis_list[0][p0]
    vals0 = [fn(x0) for _, _, fn in basis]
    ops[0] += len(basis)
    rng = random.Random(f"nonrec_d3|{seed}|{tasks[0]['tag']}")
    tried, n = set(), len(basis)
    max_t = n * (n + 1) * (n + 2) // 6
    while ops[0] < budget and len(tried) < max_t:
        tri = tuple(sorted((rng.randrange(n), rng.randrange(n), rng.randrange(n))))
        if tri in tried:
            continue
        tried.add(tri)
        i, j, k = tri
        ops[0] += 2
        if vals0[i] * vals0[j] * vals0[k] != y0:
            continue
        f1, f2, f3 = basis[i][2], basis[j][2], basis[k][2]
        ok = True
        for ti, vis in enumerate(vis_list):
            for ei, (x, y) in enumerate(vis):
                if ti == 0 and ei == p0:
                    continue
                ops[0] += 5
                if f1(x) * f2(x) * f3(x) != y:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return [("d3", (), lambda x, _a=f1, _b=f2, _c=f3: _a(x) * _b(x) * _c(x))], ops[0]
    return [], ops[0]


def discover_random_compose(basis, tasks, budget, seed):
    vis_list = [vis_of(t) for t in tasks]
    ops = [0]
    p0 = find_anchor(vis_list[0], ops)
    if p0 < 0:
        return [], ops[0]
    x0, y0 = vis_list[0][p0]
    vals0 = [fn(x0) for _, _, fn in basis]
    ops[0] += len(basis)
    rng = random.Random(f"rand_compose|{seed}|{tasks[0]['tag']}")
    pairs = [(i, j) for i in range(len(basis)) for j in range(i, len(basis))]
    rng.shuffle(pairs)
    for i, j in pairs:
        if ops[0] >= budget:
            return [], ops[0]
        ops[0] += 1
        if vals0[i] * vals0[j] != y0:
            continue
        if verify_prod(basis[i][2], basis[j][2], vis_list, p0, ops):
            return [("rc", (), lambda x, _a=basis[i][2], _b=basis[j][2]: _a(x) * _b(x))], ops[0]
    return [], ops[0]


def solve_single(basis, ft):
    vis, ops = vis_of(ft), 0
    for nm, _k, fn in basis:
        ok = True
        for x, y in vis:
            ops += 1
            if fn(x) != y:
                ok = False
                break
        if ok:
            h = eval_hid(fn, ft)
            return h, True, not h, ops
    return False, False, False, ops


def solve_linear_2term(basis, ft, prom_idx=None):
    vis = vis_of(ft)
    xs, ys, m, n = [x for x, _ in vis], [y for _, y in vis], len(vis), len(basis)
    ops = m * n
    vals = [[fn(x) for x in xs] for _, _, fn in basis]
    prom = set(prom_idx or [])
    order = ([(i, j) for i in sorted(prom) for j in range(n) if i != j and (j not in prom or i < j)]
             + [(i, j) for i in range(n) if i not in prom for j in range(i + 1, n) if j not in prom])
    for i, j in order:
        vi, vj = vals[i], vals[j]
        r0 = r1 = -1
        det = 0
        for a in range(min(6, m)):
            if vi[a] == 0 and vj[a] == 0:
                continue
            for b in range(a + 1, min(10, m)):
                ops += 1
                d = vi[a] * vj[b] - vi[b] * vj[a]
                if d != 0:
                    r0, r1, det = a, b, d
                    break
            if det != 0:
                break
        if det == 0:
            continue
        n1, n2 = ys[r0] * vj[r1] - ys[r1] * vj[r0], vi[r0] * ys[r1] - vi[r1] * ys[r0]
        ops += 2
        if n1 % det != 0 or n2 % det != 0:
            continue
        c1, c2 = n1 // det, n2 // det
        if c1 == 0 and c2 == 0:
            continue
        ok = True
        for p in range(m):
            ops += 1
            if c1 * vi[p] + c2 * vj[p] != ys[p]:
                ok = False
                break
        if ok:
            h = eval_hid(lambda x, _c1=c1, _f1=basis[i][2], _c2=c2, _f2=basis[j][2]: _c1 * _f1(x) + _c2 * _f2(x), ft)
            return h, True, not h, ops
    return False, False, False, ops


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh-seed", type=int, default=None,
                    help="Derive 12 fresh independent seeds from this integer instead of frozen drand seeds")
    args = ap.parse_args()
    if args.fresh_seed is not None:
        rng = random.Random(f"external_fresh|{args.fresh_seed}")
        seeds = [rng.randint(100000, 999999) for _ in range(12)]
        mode = f"FRESH_EXTERNAL_SEED={args.fresh_seed}"
    else:
        seeds = list(FROZEN_TEST_SEEDS)
        mode = "FROZEN_CONFIRMATORY_REPRODUCTION"

    t0 = time.time()
    disc = {}
    for L in ("A", "B"):
        grps = [[build_task(fn, s, nm) for s in DEV_SEEDS] for nm, fn in LINEAGES[L]["g1_train"]]
        p28_o = p28_n = pb_o = q_o = 0
        q_terms = []
        for g in grps:
            _, o, no = discover_prim28_brute(BASE_BASIS, g)
            p28_o += o; p28_n += no
            _, o = discover_precomp_brute(BASE_BASIS, g)
            pb_o += o
            ts, o = discover_quotient(BASE_BASIS, g)
            q_o += o; q_terms.extend(ts)
        disc[L] = {"terms": q_terms, "schema": induce_schema(q_terms),
                   "q_ops": q_o, "pb_ops": pb_o, "p28_ops": p28_o, "p28_nom": p28_n}

    c1 = {L: list(BASE_BASIS) + disc[L]["terms"] for L in ("A", "B")}
    other = {"A": "B", "B": "A"}
    stats = {}
    total_acc = total_fp = 0

    def rec(fam, arm, solved, acc, fp, ops):
        nonlocal total_acc, total_fp
        total_acc += int(acc); total_fp += int(fp)
        stats.setdefault(fam, {}).setdefault(arm, []).append((int(solved), ops))

    for L in ("A", "B"):
        sp = LINEAGES[L]
        pidx = list(range(len(BASE_BASIS), len(c1[L])))
        pidx_o = list(range(len(BASE_BASIS), len(c1[other[L]])))
        sch, sch_o = disc[L]["schema"], disc[other[L]]["schema"]

        for g, fn in sp["g1_train"]:
            for s in seeds:
                ft = build_task(fn, s, g)
                rec("T1", "BASELINE", *solve_single(BASE_BASIS, ft))
                rec("T1", "QUOTIENT_G1", *solve_single(c1[L], ft))
        for g, fn in sp["t2_linear"]:
            for s in seeds:
                ft = build_task(fn, s, g)
                rec("T2", "BASELINE_LIN", *solve_linear_2term(BASE_BASIS, ft))
                rec("T2", "SINGLE_TERM_G1", *solve_single(c1[L], ft))
                rec("T2", "WRONG_LINEAGE_PRIM", *solve_linear_2term(c1[other[L]], ft, pidx_o))
                rec("T2", "G1_LINEAR_TRANSFER", *solve_linear_2term(c1[L], ft, pidx))
        for g, fn in sp["t3_schema_transfer"]:
            for s in seeds:
                ft = build_task(fn, s, g)
                rec("T3", "G1_TERMS_ONLY", *solve_single(c1[L], ft))
                for arm, (ts, o) in (
                    ("PRECOMP_BRUTE", discover_precomp_brute(BASE_BASIS, [ft])),
                    ("QUOTIENT_COLD", discover_quotient(BASE_BASIS, [ft])),
                    ("SCHEMA_ONLY", discover_with_schema(sch, BASE_BASIS, [ft], False)),
                    ("CROSS_LINEAGE_SCHEMA_ONLY", discover_with_schema(sch_o, BASE_BASIS, [ft], False)),
                    ("SCHEMA_GUIDED", discover_with_schema(sch, BASE_BASIS, [ft], True)),
                ):
                    h = eval_hid(ts[0][2], ft) if ts else False
                    rec("T3", arm, h, bool(ts), bool(ts) and not h, o)
        for g, fn in sp["t4_schema_mismatch"]:
            for s in seeds:
                ft = build_task(fn, s, g)
                for arm, (ts, o) in (
                    ("PRECOMP_BRUTE", discover_precomp_brute(BASE_BASIS, [ft])),
                    ("QUOTIENT_COLD", discover_quotient(BASE_BASIS, [ft])),
                    ("SCHEMA_ONLY", discover_with_schema(sch, BASE_BASIS, [ft], False)),
                    ("SCHEMA_GUIDED", discover_with_schema(sch, BASE_BASIS, [ft], True)),
                ):
                    h = eval_hid(ts[0][2], ft) if ts else False
                    rec("T4", arm, h, bool(ts), bool(ts) and not h, o)
        for g, fn in sp["t5_depth3"]:
            for s in seeds:
                ft = build_task(fn, s, g)
                ts_r, ro = discover_quotient(c1[L], [ft])
                hr = eval_hid(ts_r[0][2], ft) if ts_r else False
                rec("T5", "RECURSIVE_G2_QUOTIENT", hr, bool(ts_r), bool(ts_r) and not hr, ro)
                for arm, (ts, o) in (
                    ("NONREC_G1_QUOTIENT", discover_quotient(BASE_BASIS, [ft])),
                    ("WRONG_LINEAGE_G2", discover_quotient(c1[other[L]], [ft])),
                    ("NONREC_D3_1X_MATCHED", discover_nonrec_d3(BASE_BASIS, [ft], ro, s)),
                    ("NONREC_D3_5X_COMPUTE", discover_nonrec_d3(BASE_BASIS, [ft], 5 * ro, s + 777777)),
                    ("RANDOM_COMPOSE_C1_1X", discover_random_compose(c1[L], [ft], ro, s)),
                ):
                    h = eval_hid(ts[0][2], ft) if ts else False
                    rec("T5", arm, h, bool(ts), bool(ts) and not h, o)

    for g, fn in NON_COMPOSABLE:
        for s in seeds:
            ft = build_task(fn, s, g)
            rec("T6", "BASELINE_SINGLE", *solve_single(BASE_BASIS, ft))
            rec("T6", "G1A_LINEAR", *solve_linear_2term(c1["A"], ft))
            rec("T6", "G1B_LINEAR", *solve_linear_2term(c1["B"], ft))
            for arm, L in (("SCHEMA_GUIDED_A", "A"), ("SCHEMA_GUIDED_B", "B")):
                ts, o = discover_with_schema(disc[L]["schema"], c1[L], [ft], True)
                h = eval_hid(ts[0][2], ft) if ts else False
                rec("T6", arm, h, bool(ts), bool(ts) and not h, o)

    print(f"=== RSI-PRIM-29 STANDALONE REPRODUCTION ({mode}, {time.time()-t0:.2f}s) ===")
    print(f"Status: {STATUS}")
    print(f"Lineage A schema={disc['A']['schema']} | Lineage B schema={disc['B']['schema']}")
    qt = disc["A"]["q_ops"] + disc["B"]["q_ops"]
    pt = disc["A"]["pb_ops"] + disc["B"]["pb_ops"]
    p28 = disc["A"]["p28_ops"] + disc["B"]["p28_ops"]
    print(f"G1 discovery ops: quotient={qt} vs precomp_brute={pt} ({qt/pt:.4f}x) vs prim28={p28} ({qt/p28:.4f}x)")
    for fam in ("T1", "T2", "T3", "T4", "T5", "T6"):
        print(f"\n[{fam}]")
        for arm in sorted(stats[fam]):
            rr = stats[fam][arm]
            sr = sum(x[0] for x in rr) / len(rr)
            mo = st.fmean(x[1] for x in rr)
            print(f"  {arm:26s} solve={sr:.4f} ({sum(x[0] for x in rr):3d}/{len(rr):3d}) mean_ops={mo:8.1f}")
    print(f"\nTotal accepted={total_acc} | False positives={total_fp}")
    if total_fp != 0:
        sys.exit(1)
    print("REPRODUCTION PASS")


if __name__ == "__main__":
    main()
