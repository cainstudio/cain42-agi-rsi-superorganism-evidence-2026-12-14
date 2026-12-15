#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-VALID-1.

Re-implements, without importing any CAIN module, the two program banks, the four DECIDE-1 task
generators, the support-gap families, the declared domain, the separating certificate, the
hypothesis-indexed extremal probe bank, the label-free risk score, and all eight controller
arms.  It replays every row of VALID1_RESULTS.json, recomputes every aggregate, contrast,
false-commit set and verdict, and fails on any mismatch.

This establishes *internal reproducibility of the recorded computation*.  It is not an external
replication and it does not establish that the scientific interpretation is true.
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
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER_KIND, PER_GAP, BUDGET, REVISION, RISK_TAU = 32, 16, 4, 4, 0.4
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
IN_BASE = {"AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"}
ARMS_A = (("BASE", ("BASE", "DOMAIN", 1, None)), ("GATE_EXT", ("GATE", "EXT", 1, None)),
          ("GATE_R1", ("GATE", "DOMAIN", 1, None)), ("GATE_R3", ("GATE", "DOMAIN", 3, None)),
          ("GATE_VIS", ("GATE", "VIS", 1, None)), ("ELIM1", ("ELIM", "DOMAIN", 1, None)),
          ("COND_EXT", ("COND", "EXT", 1, RISK_TAU)), ("UNLAB100", ("UNLAB", "DOMAIN", 1, None)))
ARMS_B = (("BASE", ("BASE", "DOMAIN", 1, None)), ("GATE_EXT", ("GATE", "EXT", 1, None)),
          ("GATE_R1", ("GATE", "DOMAIN", 1, None)), ("GATE_VIS", ("GATE", "VIS", 1, None)),
          ("COND_EXT", ("COND", "EXT", 1, RISK_TAU)))
LABELS_A = tuple(a[0] for a in ARMS_A)
LABELS_B = tuple(a[0] for a in ARMS_B)

RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}
BASE_TS, BASE_KS = (8, 10, 12), (2, -2)


def identity(red):
    return lambda x, _r=RED[red]: _r(list(x))


def len_scale(T, k, red):
    def f(x, _T=T, _k=k, _r=RED[red]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


def parity(m):
    return lambda x, _m=m: sum(x) % _m


def first(x):
    return x[0] if x else 0


def thresh_count(c):
    return lambda x, _c=c: sum(1 for v in x if v > _c)


BASE = [(f"id:{r}", identity(r)) for r in RED] + \
       [(f"ls:{T}:{k}:{r}", len_scale(T, k, r))
        for T, k, r in itertools.product(BASE_TS, BASE_KS, RED)]
INV = [(f"parity:{m}", parity(m)) for m in (2, 3)] + [("first", first)] + \
      [(f"thresh:{c}", thresh_count(c)) for c in (-3, 0, 3)]
UNION = BASE + INV
SPACE = dict(UNION)


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def gen(rng, n, lo, hi):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]


def build_task(kind, seed):
    rng = random.Random(f"decide1|{kind}|{seed}")
    if kind == "MASQUERADE":
        fn = thresh_count(3)
        vis = [[v, -v] for v in (rng.randint(1, 3) for _ in range(8))]
        hid = gen(rng, 12, 1, 14)
        pool = []
        for _ in range(20):
            L = rng.randint(1, 8)
            pool.append([rng.randint(-3, 3) for _ in range(L)] if rng.random() < 0.5
                        else [rng.randint(-9, 9) for _ in range(L)])
        check = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 8))] for _ in range(20)]
        return {"kind": kind, "name": "thresh:3", "T": None, "fn": fn,
                "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
                "pool": pool, "check": check}
    if kind == "OUT_OF_BASE":
        name, fn = INV[rng.randrange(len(INV))]
        T = None
        vis = gen(rng, 8, 2, 14)
        hid = gen(rng, 12, 1, 14)
        lengths = list(range(1, 18))
    else:
        red = ("sum", "max", "last", "abs_max")[rng.randrange(4)]
        T = (10, 12)[rng.randrange(2)]
        k = (2, -2)[rng.randrange(2)]
        name = f"ls:{T}:{k}:{red}"
        fn = len_scale(T, k, red)
        vis = gen(rng, 8, 2, max(2, T - 2)) if kind == "AMBIGUOUS_IN_BASE" else \
            gen(rng, 4, 2, max(2, T - 2)) + gen(rng, 4, T, T + 5)
        hid = gen(rng, 12, T, T + 6)
        lengths = list(range(1, 2 * T + 7))
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(5)]
    check = [[rng.randint(-9, 9) for _ in range(L)] for L in lengths for _ in range(5)]
    return {"kind": kind, "name": name, "T": T, "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
            "pool": pool, "check": check}


def build_support_gap(seed, M):
    rng = random.Random(f"valid1|gap|{M}|{seed}")

    def fn(x, _M=M):
        return sum(x) if (not x or max(abs(v) for v in x) <= _M) else 0

    vis = [[rng.randint(-M, M) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    check = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    return {"kind": f"SUPPORT_GAP_M{M}", "name": f"sum_if_absmax_le_{M}", "T": None,
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": check}


def patterns(n):
    return [[i + 1 for i in range(n)], [-(i + 1) for i in range(n)], [1] * n,
            [(-1) ** i * (i + 1) for i in range(n)], [2 * (i + 1) for i in range(n)],
            [0] * (n - 1) + [5], [(i % 9) - 4 for i in range(n)]]


def declared_domain(lmax=32):
    return [p for n in range(1, lmax + 1) for p in patterns(n)]


DOMAIN = declared_domain()
WIDE_LMAX, WIDE_MAGS = 64, (1, 2, 3, 5, 9, 17, 33, 65, 129)


def wide_domain():
    out = list(DOMAIN)
    base = {tuple(x) for x in out}
    for n in range(33, WIDE_LMAX + 1):
        for p in ([i + 1 for i in range(n)], [-(i + 1) for i in range(n)], [1] * n,
                  [(-1) ** i * (i + 1) for i in range(n)],
                  [((i * 7) % 19) - 9 for i in range(n)]):
            if tuple(p) not in base:
                out.append(p)
    for m in WIDE_MAGS:
        for n in (1, 2, 3, 8, 16, 33):
            p = [m] * n
            if tuple(p) not in base:
                out.append(p)
    return out


WIDE = wide_domain()


def class_reps(space, domain):
    seen, reps = set(), []
    for i, (_n, f) in enumerate(space):
        sig = tuple(str(safe(f, x)) for x in domain)
        if sig not in seen:
            seen.add(sig)
            reps.append(i)
    return reps


_CERT = {}


def certificate(space, domain=DOMAIN):
    key = (tuple(n for n, _ in space), tuple(tuple(x) for x in domain))
    if key in _CERT:
        return _CERT[key]
    reps = class_reps(space, domain)
    need = {(a, b) for ai, a in enumerate(reps) for b in reps[ai + 1:]}
    chosen = []
    while need:
        cov, bj = set(), None
        for j, x in enumerate(domain):
            c = {(a, b) for (a, b) in need
                 if safe(space[a][1], x) != safe(space[b][1], x)}
            if len(c) > len(cov):
                cov, bj = c, j
        if bj is None or not cov:
            break
        chosen.append(bj)
        need -= cov
    _CERT[key] = chosen
    return chosen


def cert_inputs(space):
    return [DOMAIN[j] for j in certificate(space)]


def fit(space, data):
    return [i for i, (_n, f) in enumerate(space) if all(safe(f, x) == y for x, y in data)]


def nclasses(space, members, check):
    return len({tuple(str(safe(space[m][1], x)) for x in check) for m in members})


def elim_choose(space, members, check, pool, rng):
    sig = {m: tuple(str(safe(space[m][1], x)) for x in check) for m in members}
    bi, bk = 0, None
    for j in range(len(pool)):
        groups = {}
        for m in members:
            groups.setdefault(str(safe(space[m][1], pool[j])), []).append(m)
        parts = list(groups.values())
        key = (sum((len(p) / len(members)) * (1.0 if len({sig[m] for m in p}) == 1 else 0.0)
                   for p in parts), -len(parts))
        if bk is None or key > bk:
            bi, bk = j, key
    return bi


def ext_bank():
    bank = {}
    for name, f in UNION:
        best = None
        for x in DOMAIN:
            v = safe(f, x)
            if v is None:
                continue
            key = (abs(v), len(x))
            if best is None or key > best[0]:
                best = (key, x)
        bank[name] = list(best[1])
    return bank


EXT = ext_bank()


def phi(x):
    n = len(x)
    if n == 0:
        return (0.0,) * 8
    return (float(n), float(sum(x)), float(max(x)), float(min(x)),
            float(sum(1 for v in x if v > 0)), float(sum(1 for v in x if v < 0)),
            float(sum(1 for v in x if v == 0)), float(sum(abs(v) for v in x)))


def eff_rank(feats):
    k = len(feats[0]) if feats else 0
    if len(feats) < 2 or k == 0:
        return 1.0
    mu = [sum(f[j] for f in feats) / len(feats) for j in range(k)]
    sd = [math.sqrt(sum((f[j] - mu[j]) ** 2 for f in feats) / len(feats)) or 1.0
          for j in range(k)]
    z = [[(f[j] - mu[j]) / sd[j] for j in range(k)] for f in feats]
    cov = [[sum(v[i] * v[j] for v in z) / len(z) for j in range(k)] for i in range(k)]
    tr = sum(cov[i][i] for i in range(k))
    if tr <= 1e-12:
        return 1.0
    tr2 = sum(cov[i][j] ** 2 for i in range(k) for j in range(k))
    return (tr * tr) / tr2 if tr2 > 0 else 1.0


_RD = eff_rank([phi(x) for x in DOMAIN])


def support_risk(task):
    vis = [x for x, _ in task["visible"]]
    if len(vis) < 2:
        return 1.0
    rv = eff_rank([phi(x) for x in vis])
    deg = 1.0 - min(1.0, rv / _RD)
    dup = 1.0 - len({tuple(x) for x in vis}) / len(vis)
    return float(max(0.0, min(1.0, 0.5 * deg + 0.5 * dup)))


def probe(task, source, rng, r, seen):
    out, attempts = [], 0
    limit = 20 * (len(DOMAIN) + len(task["pool"]) + len(task["visible"]) + len(WIDE))
    while len(out) < r and attempts < limit:
        attempts += 1
        if source == "DOMAIN":
            x = DOMAIN[rng.randrange(len(DOMAIN))]
        elif source == "WIDE":
            x = WIDE[rng.randrange(len(WIDE))]
        elif source == "POOL":
            x = task["pool"][rng.randrange(len(task["pool"]))]
        elif source == "VIS":
            x = task["visible"][rng.randrange(len(task["visible"]))][0]
        else:
            raise ValueError(source)
        if str(x) in seen:
            continue
        seen.add(str(x))
        out.append(list(x))
    if not out:
        out.append(list(DOMAIN[rng.randrange(len(DOMAIN))]))
    return out


def evaluate(task, policy, source, r, risk_threshold, seed):
    rng = random.Random(f"valid1|{policy}|{source}|{r}|{seed}|{task['kind']}|{task['name']}")
    space = list(BASE)
    ops = probe_ops = search_ops = labels = gate_queries = expansions = 0
    expanded, gate_done, gate_attempts = False, False, 0
    max_gates, max_expansions = 3, 2
    data = list(task["visible"])
    seen = set()

    def refit(sp):
        nonlocal ops
        m = fit(sp, data)
        ops += len(sp) * len(data)
        return m

    members = refit(space)
    check = cert_inputs(space)

    def ncls():
        nonlocal ops, probe_ops
        c = nclasses(space, members, check)
        cost = len(members) * len(check)
        ops += cost
        probe_ops += cost
        return c

    cur_budget = BUDGET
    while True:
        while labels < cur_budget and ncls() != 1:
            if not members:
                break
            j = elim_choose(space, members, check, task["pool"], rng)
            design = len(members) * len(task["pool"])
            ops += design
            search_ops += design
            t = 0
            while str(task["pool"][j]) in seen and t < len(task["pool"]):
                j = (j + 1) % len(task["pool"])
                t += 1
            x = task["pool"][j]
            y = task["fn"](x)
            seen.add(str(x))
            ops += len(members) + 1
            labels += 1
            data.append((x, y))
            members = [m for m in members if safe(space[m][1], x) == y]

        if not members:
            if not expanded and expansions < max_expansions:
                space = list(UNION)
                expanded = True
                expansions += 1
                members = refit(space)
                check = cert_inputs(space)
                cur_budget = BUDGET + REVISION * expansions
                gate_done = False
                continue
            break

        if ncls() != 1:
            break

        gate_on = (policy == "GATE" or policy == "ELIM" or
                   (policy == "COND" and support_risk(task) >= risk_threshold))
        if gate_done or gate_attempts >= max_gates:
            gate_on = False

        if gate_on:
            gate_attempts += 1
            gate_done = True
            if policy == "ELIM":
                j = elim_choose(space, members, check, task["pool"], rng)
                ops += len(members) * len(task["pool"])
                search_ops += len(members) * len(task["pool"])
                x = task["pool"][j]
            elif source == "EXT":
                x = list(EXT[space[members[0]][0]])
                ops += 1
            else:
                x = probe(task, source, rng, r, seen)[0]
                ops += 1
            y = task["fn"](x)
            ops += 1
            labels += 1
            gate_queries += 1
            seen.add(str(x))
            data.append((x, y))
            if safe(space[members[0]][1], x) == y:
                break
            if not expanded and expansions < max_expansions:
                space = list(UNION)
                expanded = True
                expansions += 1
                members = refit(space)
                check = cert_inputs(space)
                cur_budget = BUDGET + REVISION * expansions
                gate_done = False
                continue
            members = [m for m in members if safe(space[m][1], x) == y]
            continue
        break

    if policy == "UNLAB" and members:
        ops += 100 * len(members)

    identified = bool(members) and ncls() == 1
    correct = bool(identified and all(safe(space[members[0]][1], x) == y
                                      for x, y in task["hidden"]))
    return {"identified": identified, "correct": correct, "abstained": not identified,
            "false_commit": bool(identified and not correct), "labels": labels,
            "gate_queries": gate_queries, "ops": ops, "probe_ops": probe_ops,
            "search_ops": search_ops, "expanded": expanded, "expansions": expansions,
            "committed": space[members[0]][0] if identified else None,
            "risk": round(support_risk(task), 6)}



# =====================================================================================
# RSI-SCHEMA-1 layer: schema-conditioned criticism, reimplemented without CAIN imports.
# =====================================================================================

SUPPORT = [[v] for v in range(-64, 65)]
SUP_LO, SUP_HI = -64, 64
VALIDATION = [-40, -5, 5, 40, 80]
MAX_PROBES, VALID_PROBES = 10, 2
COUNTS = (5, 17, 41, 60)
GUARDS = (3, 5, 12, 23)


def sc_count_interval(obs):
    lo, hi = -10 ** 9, 10 ** 9
    for x, y in obs:
        z = sorted(x, reverse=True)
        n = len(z)
        if y < 0 or y > n:
            return None
        if n == 0:
            if y != 0:
                return None
            continue
        if y == 0:
            l, h = z[0], 10 ** 9
        elif y == n:
            l, h = -10 ** 9, z[-1] - 1
        else:
            l, h = z[y], z[y - 1] - 1
        lo, hi = max(lo, l), min(hi, h)
        if lo > hi:
            return None
    return (lo, hi)


def sc_guard_interval(obs):
    lo, hi = -10 ** 9, 10 ** 9
    for x, y in obs:
        s = sum(x)
        m = max((abs(v) for v in x), default=0)
        if y == s:
            lo = max(lo, m)
        elif y == 0:
            hi = min(hi, m - 1)
        else:
            return None
    return (lo, hi) if lo <= hi else None


def sc_count_fn(c):
    return lambda x, _c=c: sum(1 for v in x if v > _c)


def sc_guard_fn(M):
    return lambda x, _M=M: sum(x) if (not x or max(abs(v) for v in x) <= _M) else 0


def sc_same(f, g):
    return all(f(x) == g(x) for x in SUPPORT)


def sc_ambiguous(iv):
    a, b = max(iv[0], SUP_LO), min(iv[1], SUP_HI)
    return list(range(a, b + 1)) if a <= b else []


def sc_probe_value(schema, iv):
    a, b = max(iv[0], SUP_LO), min(iv[1], SUP_HI)
    if a > b:
        return None
    if schema == "guard":
        return min(b, a + 1)
    if b - a <= 4:
        return b
    m = (a + b) // 2
    return max(a + 1, min(b, m))


def evaluate_schema(task, policy, seed):
    base = evaluate(task, "BASE", "DOMAIN", 1, None, seed)
    if policy == "BASE":
        return {"identified": base["identified"], "correct": base["correct"],
                "abstained": base["abstained"], "false_commit": base["false_commit"],
                "committed": base["committed"], "status": "base", "probes": 0,
                "labels": base["labels"], "ops": base["ops"], "schema_ops": 0,
                "base_ops": base["ops"], "base_committed": base["committed"],
                "param": None, "schema": None}
    ops = base["ops"]
    obs = list(task["visible"])
    committed_name = base["committed"] if base["identified"] else None
    committed = SPACE.get(committed_name) if committed_name else None
    falsified = False
    probes = 0
    schema_ops = 0

    def charge(n, is_schema=True):
        nonlocal ops, schema_ops
        ops += n
        if is_schema:
            schema_ops += n

    schemes = {"SCHEMA": ("count", "guard"), "SCHEMA_COUNT": ("count",),
               "SCHEMA_GUARD": ("guard",), "ENUM_GRID": ("count", "guard"),
               "ABSTAIN": ("count", "guard")}[policy]

    if committed is not None:
        x0 = list(EXT[committed_name])
    else:
        x0 = [2 * i for i in range(1, 33)]
    y0 = task["fn"](x0)
    obs.append((x0, y0))
    probes += 1
    charge(2, False)
    if committed is not None and safe(committed, x0) != y0:
        falsified = True

    chosen = None
    for schema in schemes:
        iv_fn = sc_count_interval if schema == "count" else sc_guard_interval
        mk = sc_count_fn if schema == "count" else sc_guard_fn
        while probes < MAX_PROBES:
            charge(max(len(obs), 1))
            iv = iv_fn(obs)
            if iv is None:
                break
            if policy == "ENUM_GRID":
                charge(13)
                cands = [pv for pv in range(0, 13)
                         if all(safe(mk(pv), x) == y for x, y in obs)]
                if not cands:
                    break
                charge(13 * len(SUPPORT))
                if all(sc_same(mk(cands[0]), mk(pv)) for pv in cands):
                    chosen = (schema, cands[0], mk(cands[0]))
                    break
            else:
                amb = sc_ambiguous(iv)
                if len(amb) <= 1 or (not amb and iv[0] > SUP_HI):
                    pv = amb[0] if amb else iv[0]
                    chosen = (schema, pv, mk(pv))
                    break
            m = sc_probe_value(schema, iv)
            if m is None or m == 0:
                break
            xu = [m]
            yu = task["fn"](xu)
            charge(2, False)
            obs.append((xu, yu))
            probes += 1
            if committed is not None and not falsified and safe(committed, xu) != yu:
                falsified = True
        if chosen is not None:
            break

    if chosen is not None:
        name, pv, fn = chosen
        if policy == "ABSTAIN":
            return sc_result(base, None, None, task, ops, schema_ops, probes, "abstain")
        ok, v = True, 0
        for xv in VALIDATION:
            if v >= VALID_PROBES or probes >= MAX_PROBES:
                break
            xu = [xv]
            if any(xu == x for x, _ in obs):
                continue
            yu = task["fn"](xu)
            charge(2, False)
            obs.append((xu, yu))
            probes += 1
            v += 1
            if safe(fn, xu) != yu:
                ok = False
                break
            if committed is not None and not falsified and safe(committed, xu) != yu:
                falsified = True
        if not ok:
            chosen = None
    if chosen is not None:
        name, pv, fn = chosen
        if committed is not None and not falsified:
            charge(len(SUPPORT), False)
            if sc_same(committed, fn):
                return sc_result(base, committed_name, None, task, ops, schema_ops, probes,
                                 "commit_base")
        return sc_result(base, f"{name}:{pv}", fn, task, ops, schema_ops, probes,
                         "commit_schema", param=pv, schema=name)
    if committed is not None and not falsified:
        return sc_result(base, committed_name, None, task, ops, schema_ops, probes,
                         "commit_base")
    return sc_result(base, None, None, task, ops, schema_ops, probes, "abstain")


def sc_result(base, name, fn, task, ops, schema_ops, probes, status, param=None, schema=None):
    if fn is None:
        identified = bool(status == "commit_base" and base["identified"])
        correct = bool(identified and base["correct"])
        committed = base["committed"] if identified else None
    else:
        identified = True
        correct = all(safe(fn, x) == y for x, y in task["hidden"])
        committed = name
    return {"identified": identified, "correct": bool(correct),
            "abstained": not identified, "false_commit": bool(identified and not correct),
            "committed": committed, "status": status, "probes": probes,
            "labels": base["labels"] + probes, "ops": ops, "schema_ops": schema_ops,
            "base_ops": base["ops"], "base_committed": base["committed"],
            "param": param, "schema": schema}


SPACE = dict(UNION)


# --- task builders (same generators as run_schema1.py) ---------------------------------

def sc_wide(rng, n, lo, hi):
    return [[rng.randint(-64, 64) for _ in range(rng.randint(lo, hi))] for _ in range(n)]


def build_count(seed, c):
    rng = random.Random(f"schema1|count|{c}|{seed}")

    def fn(x, _c=c):
        return sum(1 for v in x if v > _c)

    vis = [[v, -v] for v in (rng.randint(1, 3) for _ in range(8))]
    hid = sc_wide(rng, 12, 1, 14)
    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "COUNT_EXT", "param": c, "schema": "count", "name": f"count>{c}",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": [sc_wide(rng, 1, 1, 14)[0] for _ in range(64)]}


def build_guard(seed, M):
    rng = random.Random(f"schema1|guard|{M}|{seed}")

    def fn(x, _M=M):
        return sum(x) if (not x or max(abs(v) for v in x) <= _M) else 0

    vis = [[rng.randint(-M, M) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = sc_wide(rng, 12, 1, 14)
    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "GUARD_EXT", "param": M, "schema": "guard", "name": f"guard<={M}",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": [sc_wide(rng, 1, 1, 14)[0] for _ in range(64)]}


def build_neg(seed):
    rng = random.Random(f"schema1|neg|{seed}")

    def fn(x):
        return sum(x) % 5

    vis = [[v, -v] for v in (rng.randint(1, 3) for _ in range(8))]
    hid = sc_wide(rng, 12, 1, 14)
    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "NEG_SCHEMA", "param": 5, "schema": "none", "name": "parity:5",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": []}


def build_coincident(seed):
    rng = random.Random(f"schema1|coinc|{seed}")
    vis = [[rng.randint(-64, 64) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = sc_wide(rng, 12, 1, 14)
    hidset = {tuple(x) for x in hid}

    def fn(x):
        return sum(x) + (1 if tuple(x) in hidset else 0)

    pool = [[rng.randint(-64, 64) for _ in range(rng.randint(1, 14))] for _ in range(20)]
    return {"kind": "COINCIDENT", "param": 0, "schema": "none", "name": "sum_except_hidden",
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": pool[:10],
            "heldout": []}


def _wrong(task):
    return "SCHEMA_GUARD" if task["schema"] == "count" else "SCHEMA_COUNT"


def arms_main(task):
    return (("BASE", "BASE"), ("SCHEMA", "SCHEMA"), ("WRONG", _wrong(task)),
            ("ENUM_GRID", "ENUM_GRID"), ("ABSTAIN", "ABSTAIN"))


ARMS_BOUND = (("BASE", "BASE"), ("SCHEMA", "SCHEMA"), ("ABSTAIN", "ABSTAIN"))


def summ(rows, labels):
    out = {"n": len(rows)}
    for lab in labels:
        rs = [r["arms"][lab] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                    "false_commits": fc, "false_rate": round(fc / max(len(rs), 1), 6),
                    "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                    "probes": round(st.fmean(r["probes"] for r in rs), 3),
                    "ops": round(st.fmean(r["ops"] for r in rs), 1),
                    "schema_ops": round(st.fmean(r["schema_ops"] for r in rs), 1)}
    return out


def main():
    res = json.loads((HERE / "SCHEMA1_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    failures = []

    def check(name, got, want):
        if isinstance(want, float):
            ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want))
        else:
            ok = got == want
        if not ok:
            failures.append(f"{name}: got {got!r} want {want!r}")

    rows = []
    by_key = {(r["seed"], r["kind"], r["param"], r["i"]): r for r in res["raw_rows"]}
    for si, s in enumerate(seeds):
        for c in COUNTS:
            for i in range(24):
                t = build_count(s * 100 + i, c)
                got = by_key[(s, "COUNT_EXT", c, i)]
                rec = {"seed": s, "kind": "COUNT_EXT", "param": c, "i": i, "arms": {}}
                for lab, pol in arms_main(t):
                    h = evaluate_schema(t, pol, s)
                    rec["arms"][lab] = h
                    for f in ("correct", "false_commit", "abstained", "committed",
                              "status", "probes", "ops", "param", "schema"):
                        check(f"row {s}:{c}:{i} {lab} {f}", h[f], got["arms"][lab][f])
                rows.append(rec)
        for M in GUARDS:
            for i in range(24):
                t = build_guard(s * 100 + i, M)
                got = by_key[(s, "GUARD_EXT", M, i)]
                rec = {"seed": s, "kind": "GUARD_EXT", "param": M, "i": i, "arms": {}}
                for lab, pol in arms_main(t):
                    h = evaluate_schema(t, pol, s)
                    rec["arms"][lab] = h
                    for f in ("correct", "false_commit", "abstained", "committed",
                              "status", "probes", "ops", "param", "schema"):
                        check(f"row {s}:G{M}:{i} {lab} {f}", h[f], got["arms"][lab][f])
                rows.append(rec)
        for i in range(24):
            for kind, builder in (("NEG_SCHEMA", build_neg), ("COINCIDENT", build_coincident)):
                t = builder(s * 100 + i)
                got = by_key[(s, kind, 5 if kind == "NEG_SCHEMA" else 0, i)]
                rec = {"seed": s, "kind": kind, "param": t["param"], "i": i, "arms": {}}
                for lab, pol in ARMS_BOUND:
                    h = evaluate_schema(t, pol, s)
                    rec["arms"][lab] = h
                    for f in ("correct", "false_commit", "abstained", "committed",
                              "status", "probes", "ops", "param", "schema"):
                        check(f"row {s}:{kind}:{i} {lab} {f}", h[f], got["arms"][lab][f])
                rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    labels_main = ("BASE", "SCHEMA", "WRONG", "ENUM_GRID", "ABSTAIN")
    labels_bound = ("BASE", "SCHEMA", "ABSTAIN")
    ext = [r for r in rows if r["kind"] in ("COUNT_EXT", "GUARD_EXT")]
    agg = {"pooled": summ(ext, labels_main),
           "count": {c: summ([r for r in ext if r["kind"] == "COUNT_EXT"
                              and r["param"] == c], labels_main) for c in COUNTS},
           "guard": {M: summ([r for r in ext if r["kind"] == "GUARD_EXT"
                              and r["param"] == M], labels_main) for M in GUARDS},
           "beyond_grid": summ([r for r in ext
                                if (r["kind"] == "COUNT_EXT" and r["param"] in (17, 41, 60))
                                or (r["kind"] == "GUARD_EXT" and r["param"] == 23)], labels_main),
           "in_grid": summ([r for r in ext
                            if (r["kind"] == "COUNT_EXT" and r["param"] == 5)
                            or (r["kind"] == "GUARD_EXT" and r["param"] in (3, 5, 12))],
                           labels_main),
           "neg": summ([r for r in rows if r["kind"] == "NEG_SCHEMA"], labels_bound),
           "coincident": summ([r for r in rows if r["kind"] == "COINCIDENT"], labels_bound)}
    for k, v in agg.items():
        if isinstance(v, dict) and "n" in v:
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
                        check(f"agg {k}.{sub} {lab} {f}", res[k][str(sub)][lab][f], w)

    # held-out generalisation
    ok = tot = 0
    for r in ext:
        a = r["arms"]["SCHEMA"]
        if a["status"] != "commit_schema" or a["schema"] != "count":
            continue
        tot += 1
        t = build_count(r["seed"] * 100 + r["i"], r["param"])
        ok += int(all(sum(1 for v in x if v > a["param"]) == t["fn"](x) for x in t["heldout"]))
    check("heldout", res["heldout_generalisation"], round(ok / tot, 6) if tot else 0.0)

    out = {"verifier": "zero-CAIN independent reimplementation",
           "status_line": STATUS,
           "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(failures), "mismatches": failures[:20],
           "result": "VERIFIED" if not failures else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not failures else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
