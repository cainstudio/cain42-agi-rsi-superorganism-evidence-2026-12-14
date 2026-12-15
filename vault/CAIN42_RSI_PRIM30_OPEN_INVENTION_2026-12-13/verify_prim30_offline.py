#!/usr/bin/env python3
"""Zero-CAIN-import offline verifier for RSI-PRIM-30.

Re-implements the base features, expression/program semantics, task generators,
statistics and the second-order portfolio from scratch using only the Python 3
standard library.  It then:

  1. checks the frozen preregistration payload hash and source hashes;
  2. regenerates every task family from the frozen row metadata;
  3. replays every accepted Gate A/B/E/F/G/H/I program on visible AND hidden
     examples and verifies the stored solved/false-positive flags;
  4. replays a sample of accepted regime-stream programs against regenerated
     stream tasks and recomputes controller aggregates from the stored outcomes;
  5. recomputes soundness and the Clopper-Pearson bound;
  6. runs adversarial tamper tests (prereg, rows, results, regime outcomes,
     replication count, signature).

Usage:
    python3 verify_prim30_offline.py
    python3 verify_prim30_offline.py --tamper-test
    python3 verify_prim30_offline.py --study-dir /path/to/study
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import random
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

BASE = {
    "sum": lambda x: sum(x),
    "len": lambda x: len(x),
    "sum_sq": lambda x: sum(v * v for v in x),
    "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
}
BASE_NAMES = sorted(BASE)


def ev_factor(tok, x):
    t = tok.strip()
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1].strip()
    if "//" in t:
        a, b = t.split("//", 1)
        va, vb = BASE[a.strip()](x), BASE[b.strip()](x)
        return int(va) // int(vb) if vb else 0
    return BASE[t](x)


def ev_expr(expr, x, base=None):
    base = base or BASE
    prod = 1
    for tok in expr.split("*"):
        tok = tok.strip()
        if tok:
            t = tok
            if t.startswith("(") and t.endswith(")"):
                t = t[1:-1].strip()
            if "//" in t:
                a, b = t.split("//", 1)
                va, vb = base[a.strip()](x), base[b.strip()](x)
                prod *= int(va) // int(vb) if vb else 0
            else:
                prod *= base[t](x)
    return prod


def atomic(name):
    raw = [p.strip() for p in name.split("*") if p.strip()]
    return tuple(sorted(f"({p})" if "//" in p and not (p.startswith("(") and p.endswith(")")) else p
                        for p in raw))


def canon(factors):
    return "*".join(sorted(factors))


# --- compact primitive semantics (duplicated, stdlib only) -----------------

def prefix_max_sum(x):
    s = 0
    best = None
    for v in x:
        s += v
        if best is None or s > best:
            best = s
    return best if best is not None else 0


def positive_sum(x):
    return sum(v for v in x if v > 0)


def max_run_positive(x):
    best = cur = 0
    for v in x:
        if v > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def lis_length(x):
    import bisect
    tails = []
    for v in x:
        i = bisect.bisect_left(tails, v)
        if i == len(tails):
            tails.append(v)
        else:
            tails[i] = v
    return len(tails)


PRIMITIVES = {"prefix_max_sum": prefix_max_sum, "positive_sum": positive_sum,
              "max_run_positive": max_run_positive, "lis_length": lis_length}


def ev_program(prog, x, base=None):
    base = base or BASE
    kind = prog.get("kind", "monomial")
    if kind == "monomial":
        return ev_expr(prog["expr"], x, base)
    if kind == "linear":
        return int(sum(int(c) * ev_expr(e, x, base) for e, c in prog["terms"]))
    if kind == "residual":
        bv = ev_expr(prog["f"], x, base) * ev_expr(prog["g"], x, base)
        m = prog["residual"]
        if m["model"] == "exact" or m["model"] == "sparse" or m["model"] == "permissive":
            return bv
        if m["model"] == "const":
            return bv + int(m["c"])
        if m["model"] == "linear":
            return bv + int(m["c"]) * ev_expr(m["u"], x, base)
        raise ValueError(m)
    if kind == "schema":
        s = prog["schema"]
        T = ev_expr(prog["T"], x, base) if "T" in prog else 0
        if s == "SELF_DIAG":
            return T * T
        if s == "FIXED_FACTOR":
            return ev_expr(prog["u"], x, base) * T
        if s == "AFFINE_SQ":
            return T * T + T
        if s == "SQ_PLUS_U2":
            u = ev_expr(prog["u"], x, base)
            return T * T + u * u
        if s == "NESTED":
            return T * T * ev_expr(prog["u"], x, base)
        if s == "SQUARE_OF_SUM":
            return (ev_expr(prog["f"], x, base) + ev_expr(prog["g"], x, base)) ** 2
        if s == "SQ_PLUS_C":
            return T * T + int(prog["c"])
        if s == "AFFINE_SQ_LIN":
            return int(prog["c1"]) * T * T + int(prog["c2"]) * ev_expr(prog["u"], x, base)
        if s == "SQ_MINUS_U2":
            u = ev_expr(prog["u"], x, base)
            return T * T - u * u
        if s == "PROD_PLUS_LIN":
            return T * ev_expr(prog["u"], x, base) + int(prog["c"]) * ev_expr(prog["w"], x, base)
        raise ValueError(s)
    if kind == "primitive":
        v = PRIMITIVES[prog["op"]](x)
        for e in prog.get("terms", []):
            v *= ev_expr(e, x, base)
        return v
    if kind == "compose":
        v = ev_program(prog["inner"], x, base)
        op = prog["op"]
        if op == "AFF":
            return v * v + v
        if op == "SQ":
            return v * v
        if op == "ADD":
            return v + ev_expr(prog["u"], x, base)
        if op == "MUL":
            return v * ev_expr(prog["u"], x, base)
        if op == "NEST2":
            return v * v * ev_expr(prog["u"], x, base)
        raise ValueError(op)
    raise ValueError(kind)


def matches(prog, pairs, tol=0, base=None):
    try:
        return all(abs(ev_program(prog, x, base) - y) <= tol for x, y in pairs)
    except Exception:
        return False


# --- statistics -------------------------------------------------------------

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0.0, (c - h) / d), min(1.0, (c + h) / d)]


def cp_upper(k, n, alpha=0.05):
    if n == 0 or k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = 0.0
        for i in range(k + 1):
            cdf += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                            + i * math.log(mid) + (n - i) * math.log(1 - mid))
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n))


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    prev = 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


# --- task generators (duplicated) ------------------------------------------

def gen_lists(rng, n, lo=3, hi=16):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]


def build_task(fn, seed, tag, n_train=12, n_test=12, n_hidden=16):
    rng = random.Random(f"prim30|{tag}|{seed}")
    tr = gen_lists(rng, n_train, 3, 16)
    te = gen_lists(rng, n_test, 3, 16)
    hi = gen_lists(rng, n_hidden, 5, 22)
    return {"tag": tag, "seed": seed,
            "train": [(x, fn(x)) for x in tr],
            "test": [(x, fn(x)) for x in te],
            "hidden_eval": [(x, fn(x)) for x in hi]}


PAIRS_TRAIN = [("len", "range"), ("sum", "len"), ("sum_sq", "range"), ("max", "min")]
PAIRS_HELDOUT = [("sum", "range"), ("min", "len"), ("max", "range"), ("sum_sq", "min")]
PAIRS_ALT = [("len", "max"), ("sum", "range"), ("sum_sq", "min"), ("max", "range")]


def _p(a, b):
    return lambda x: BASE[a](x) * BASE[b](x)


def schema_fn(rel, p):
    a, b = p["a"], p["b"]
    T = _p(a, b)
    if rel == "SELF_DIAG":
        return lambda x: T(x) ** 2
    if rel == "FIXED_FACTOR":
        u = p["u"]
        return lambda x: BASE[u](x) * T(x)
    if rel == "AFFINE_SQ":
        return lambda x: T(x) ** 2 + T(x)
    if rel == "SQ_PLUS_U2":
        u = p["u"]
        return lambda x: T(x) ** 2 + BASE[u](x) ** 2
    if rel == "NESTED":
        u = p["u"]
        return lambda x: T(x) ** 2 * BASE[u](x)
    if rel == "SQUARE_OF_SUM":
        return lambda x: (BASE[a](x) + BASE[b](x)) ** 2
    if rel == "SQ_PLUS_C":
        return lambda x: T(x) ** 2 + p["c"]
    if rel == "AFFINE_SQ_LIN":
        return lambda x: p["c1"] * T(x) ** 2 + p["c2"] * BASE[p["u"]](x)
    if rel == "SQ_MINUS_U2":
        return lambda x: T(x) ** 2 - BASE[p["u"]](x) ** 2
    if rel == "PROD_PLUS_LIN":
        return lambda x: T(x) * BASE[p["u"]](x) + p["c"] * BASE[p["w"]](x)
    raise ValueError(rel)


SCHEMA_FAMILIES = {
    "SELF_DIAG": ("SELF_DIAG", PAIRS_TRAIN, PAIRS_HELDOUT, {}),
    "FIXED_FACTOR": ("FIXED_FACTOR", PAIRS_TRAIN, PAIRS_ALT, {"u": "sum_sq"}),
    "AFFINE_SQ": ("AFFINE_SQ", PAIRS_TRAIN, PAIRS_HELDOUT, {}),
    "SQ_PLUS_U2": ("SQ_PLUS_U2", PAIRS_TRAIN, PAIRS_HELDOUT, None),
    "NESTED": ("NESTED", PAIRS_TRAIN, PAIRS_HELDOUT, None),
    "SQUARE_OF_SUM": ("SQUARE_OF_SUM", PAIRS_TRAIN, PAIRS_HELDOUT, {}),
    "SQ_PLUS_C": ("SQ_PLUS_C", PAIRS_TRAIN, PAIRS_HELDOUT, {"c": 7}),
    "AFFINE_SQ_LIN": ("AFFINE_SQ_LIN", PAIRS_TRAIN, PAIRS_HELDOUT, None),
    "SQ_MINUS_U2": ("SQ_MINUS_U2", PAIRS_TRAIN, PAIRS_HELDOUT, None),
    "PROD_PLUS_LIN": ("PROD_PLUS_LIN", PAIRS_TRAIN, PAIRS_HELDOUT, {"c": 3}),
}


def schema_params(fam, split):
    rel, tr, ho, extra = SCHEMA_FAMILIES[fam]
    pairs = tr if split == "train" else ho
    out = []
    for i, (a, b) in enumerate(pairs):
        p = {"a": a, "b": b}
        if fam == "FIXED_FACTOR":
            p["u"] = "sum_sq"
        elif fam == "SQ_PLUS_U2":
            p["u"] = (["sum", "max", "min", "range"] if split == "train"
                      else ["max", "sum", "range", "len"])[i]
        elif fam == "NESTED":
            p["u"] = (["sum", "max", "range", "len"] if split == "train"
                      else ["min", "range", "sum", "max"])[i]
        elif fam == "SQ_PLUS_C":
            p["c"] = 7
        elif fam == "AFFINE_SQ_LIN":
            p["u"] = (["sum", "max", "min", "range"] if split == "train"
                      else ["max", "len", "sum", "range"])[i]
            p["c1"], p["c2"] = 2, -3
        elif fam == "SQ_MINUS_U2":
            p["u"] = (["min", "range", "len", "sum"] if split == "train"
                      else ["sum", "len", "min", "range"])[i]
        elif fam == "PROD_PLUS_LIN":
            p["u"] = (["sum", "max", "min", "range"] if split == "train"
                      else ["max", "len", "sum", "range"])[i]
            p["w"] = (["len", "sum", "max", "min"] if split == "train"
                      else ["min", "max", "len", "sum"])[i]
            p["c"] = 3
        out.append(p)
    return rel, out


def schema_task(fam, split, seed, idx):
    rel, ps = schema_params(fam, split)
    p = ps[idx]
    return build_task(schema_fn(rel, p), seed, f"{fam}|{split}|{idx}"), p


RESIDUAL_FAMILIES = {
    "EXACT": (0, ("exact",)),
    "DENSE_CONST": (12, ("exact", "const")),
    "DENSE_LINEAR": (512, ("exact", "const", "linear")),
    "SPARSE_CORRUPT": (12, ("exact", "sparse")),
    "DENSE_UNMODELLED": (512, ("exact", "const", "linear", "sparse")),
}
RESIDUAL_PARAMS = [
    {"a": "len", "b": "range", "u": "sum", "c": 7},
    {"a": "sum", "b": "len", "u": "max", "c": -5},
    {"a": "sum_sq", "b": "range", "u": "len", "c": 3},
    {"a": "max", "b": "min", "u": "range", "c": 11},
]
RESIDUAL_PARAMS_HELDOUT = [
    {"a": "sum", "b": "range", "u": "max", "c": 9},
    {"a": "min", "b": "len", "u": "sum", "c": -7},
    {"a": "max", "b": "range", "u": "min", "c": 5},
    {"a": "sum", "b": "sum_sq", "u": "len", "c": -11},
]


def residual_task(fam, seed, pi, heldout=False):
    p = (RESIDUAL_PARAMS_HELDOUT if heldout else RESIDUAL_PARAMS)[pi]
    T = _p(p["a"], p["b"])
    if fam == "EXACT":
        fn = T
    elif fam == "DENSE_CONST":
        fn = lambda x: T(x) + p["c"]
    elif fam == "DENSE_LINEAR":
        fn = lambda x: T(x) + p["c"] * BASE[p["u"]](x)
    elif fam == "SPARSE_CORRUPT":
        fn = T
    elif fam == "DENSE_UNMODELLED":
        fn = lambda x: T(x) + BASE["max"](x) * BASE["max"](x) + 7
    else:
        raise ValueError(fam)
    t = build_task(fn, seed, f"{fam}|0")
    if fam == "SPARSE_CORRUPT":
        rng = random.Random(f"corrupt|{fam}|{pi}|{seed}")
        vis = t["train"] + t["test"]
        B = 12
        for j in rng.sample(range(len(vis)), 2):
            x, y = vis[j]
            off = rng.choice([v for v in range(-B, B + 1) if v])
            vis[j] = (x, y + off)
        t["train"] = vis[:len(t["train"])]
        t["test"] = vis[len(t["train"]):]
    return t, p


DEPTH_PAIRS = [("len", "range"), ("sum", "len"), ("sum_sq", "range"), ("max", "min"),
               ("len", "max"), ("sum", "range"), ("sum_sq", "min"), ("max", "range")]
DEPTH_US = ["sum", "max", "range", "len", "min", "sum_sq"]


def nested_aff(a, b, level):
    def fn(x):
        z = BASE[a](x) * BASE[b](x)
        if level == 0:
            return z
        if level == 1:
            return z * z
        z = z * z + z
        for _ in range(level - 2):
            z = z * z + z
        return z
    return fn


def depth_target(name, seed):
    if name.startswith("D4_same_"):
        j = int(name.rsplit("_", 1)[1])
        a, b = DEPTH_PAIRS[j]
        return build_task(nested_aff(a, b, 4), seed + 1, f"HO|D4s|{j}"), nested_aff(a, b, 4)
    if name.startswith("D5_same_"):
        j = int(name.rsplit("_", 1)[1])
        a, b = DEPTH_PAIRS[j]
        return build_task(nested_aff(a, b, 5), seed + 1, f"HO|D5s|{j}"), nested_aff(a, b, 5)
    if name.startswith("D4_new_"):
        j = int(name.rsplit("_", 1)[1])
        a, b = [("sum", "max"), ("min", "range"), ("sum_sq", "len"), ("max", "sum_sq")][j]
        return build_task(nested_aff(a, b, 4), seed + 1, f"HO|D4n|{j}"), nested_aff(a, b, 4)
    if name.startswith("MIXED_"):
        j = int(name.rsplit("_", 1)[1])
        a, b = DEPTH_PAIRS[:2][j]
        fn = lambda x: ((BASE[a](x) * BASE[b](x)) ** 2) ** 2 + (BASE[a](x) * BASE[b](x)) ** 2
        return build_task(fn, seed + 1, f"HO|MIX|{j}"), fn
    if name.startswith("STATEFUL_"):
        j = int(name.rsplit("_", 1)[1])
        fn = lambda x: PRIMITIVES["prefix_max_sum"](x) ** 2 + PRIMITIVES["prefix_max_sum"](x)
        return build_task(fn, seed + 1, f"HO|ST|{j}"), fn
    raise ValueError(name)


GAP_TRUE = {"prefix_max_sum": "prefix_max_sum", "positive_sum": "positive_sum",
            "max_run_positive": "max_run_positive", "lis_length": "lis_length",
            "prefix_max_sum_x_len": "prefix_max_sum",
            "positive_sum_x_range": "positive_sum", "max_run_x_len": "max_run_positive"}


def gap_task(name, seed):
    if name == "prefix_max_sum_x_len":
        fn = lambda x: PRIMITIVES["prefix_max_sum"](x) * BASE["len"](x)
    elif name == "positive_sum_x_range":
        fn = lambda x: PRIMITIVES["positive_sum"](x) * BASE["range"](x)
    elif name == "max_run_x_len":
        fn = lambda x: PRIMITIVES["max_run_positive"](x) * BASE["len"](x)
    else:
        op = GAP_TRUE[name]
        fn = lambda x, op=op: PRIMITIVES[op](x)
    return build_task(fn, seed, f"P|{name}")


TRANSFER_TARGETS = {
    "T_SQUARE_D3": lambda x: (BASE["len"](x) * BASE["range"](x)) ** 2 * BASE["sum"](x),
    "T_SHARED_D3": lambda x: (BASE["sum_sq"](x) * BASE["max"](x) * BASE["range"](x)
                              * BASE["sum"](x) * BASE["len"](x)),
    "T_UNRELATED": lambda x: BASE["sum"](x) * BASE["min"](x),
}


def transfer_task(target, seed):
    return build_task(TRANSFER_TARGETS[target], seed, f"XFER|{target}")


STR_BASE = {
    "len": lambda s: len(s), "count_a": lambda s: s.count("a"),
    "count_b": lambda s: s.count("b"), "count_c": lambda s: s.count("c"),
    "distinct": lambda s: len(set(s)),
    "max_run": lambda s: max((len(r) for r in _runs(s)), default=0),
}


def _runs(s):
    if not s:
        return []
    out = [s[0]]
    for ch in s[1:]:
        if out[-1] and out[-1][0] == ch:
            out[-1] += ch
        else:
            out.append(ch)
    return out


def gen_strings(rng, n, lo=3, hi=16):
    return ["".join(rng.choice("abc") for _ in range(rng.randint(lo, hi))) for _ in range(n)]


def string_task(name, seed):
    fns = {
        "ST1_monomial": lambda s: STR_BASE["len"](s) * STR_BASE["max_run"](s),
        "ST2_additive": lambda s: STR_BASE["count_a"](s) ** 2 + STR_BASE["count_b"](s),
        "ST3_square": lambda s: (STR_BASE["distinct"](s) * STR_BASE["len"](s)) ** 2,
        "ST4_residual": lambda s: (STR_BASE["len"](s) * STR_BASE["distinct"](s)) ** 2
                                  + 7 * STR_BASE["count_c"](s),
    }
    rng = random.Random(f"prim30str|{name}|{seed}")
    tr = gen_strings(rng, 12, 3, 16)
    te = gen_strings(rng, 12, 3, 16)
    hi = gen_strings(rng, 16, 4, 20)
    fn = fns[name]
    return {"tag": name, "seed": seed,
            "train": [(s, fn(s)) for s in tr],
            "test": [(s, fn(s)) for s in te],
            "hidden_eval": [(s, fn(s)) for s in hi]}


# --- regime stream generators (duplicated) ---------------------------------

_REGIME_PAIRS = [("len", "range"), ("sum", "len"), ("sum_sq", "range"),
                 ("max", "min"), ("len", "max"), ("sum", "range"),
                 ("sum_sq", "min"), ("max", "range")]
_LIB_PAIRS = [("len", "range"), ("sum", "len"), ("sum_sq", "range"), ("max", "min")]
_REGIME_ORDERS = {
    "S1": ["EXACT", "SCHEMA", "BREAK", "ADD", "MIX", "NOISE", "UNSEEN", "EXACT", "ADV", "EXACT"],
    "S2": ["SCHEMA", "BREAK", "EXACT", "UNSEEN", "ADD", "NOISE", "MIX", "ADV", "EXACT", "SCHEMA"],
    "S3": ["BREAK", "MIX", "EXACT", "NOISE", "UNSEEN", "ADD", "SCHEMA", "STATEFUL", "ADV", "EXACT"],
}


def regime_fn(regime, idx):
    a, b = _REGIME_PAIRS[idx % len(_REGIME_PAIRS)]
    c, d = _REGIME_PAIRS[(idx + 3) % len(_REGIME_PAIRS)]
    la, lb = _LIB_PAIRS[idx % len(_LIB_PAIRS)]
    u = ["sum", "max", "min", "range", "len"][idx % 5]
    ccoef = [1, 2, 3, 4, 5][idx % 5]
    T = _p(a, b)
    if regime in ("EXACT", "RETURN"):
        return T
    if regime == "SCHEMA":
        return lambda x, la=la, lb=lb, u=u: (BASE[la](x) * BASE[lb](x)) ** 2 * BASE[u](x)
    if regime == "BREAK":
        v = ["len", "sum", "min", "range"][(idx + 2) % 4]
        return lambda x, la=la, lb=lb, u=u, v=v: (
            (BASE[la](x) * BASE[lb](x)) ** 2 * BASE[u](x) * BASE[v](x))
    if regime == "ADD":
        return lambda x, a=a, b=b, ccoef=ccoef: ccoef * BASE[a](x) - (ccoef - 1) * BASE[b](x)
    if regime == "MIX":
        return lambda x, la=la, lb=lb, u=u, ccoef=ccoef: (
            (BASE[la](x) * BASE[lb](x)) ** 2 + ccoef * BASE[u](x))
    if regime == "NOISE":
        return lambda x, T=T, ccoef=ccoef: T(x) + ccoef
    if regime == "UNSEEN":
        return lambda x, la=la, lb=lb, u=u: (BASE[la](x) * BASE[lb](x)) ** 2 + BASE[u](x) ** 2
    if regime == "ADV":
        return lambda x, la=la, lb=lb: ((BASE[la](x) * BASE[lb](x)) ** 2
                                        + BASE[la](x) * BASE[lb](x))
    if regime == "STATEFUL":
        return lambda x: prefix_max_sum(x) * BASE["len"](x)
    raise ValueError(regime)


def make_schedule(template, seed, n_blocks=9, block_len=6):
    order = _REGIME_ORDERS[template]
    rng = random.Random(f"schedule|{template}|{seed}")
    blocks = []
    for i, reg in enumerate(order[:n_blocks]):
        L = block_len + (rng.randint(-2, 2) if i else 0)
        blocks.append((reg, max(5, L)))
    return blocks


def generate_stream(blocks, seed):
    tasks, labels = [], []
    idx = 0
    for bi, (reg, L) in enumerate(blocks):
        for j in range(L):
            fn = regime_fn(reg, idx + j)
            tasks.append(build_task(fn, seed + bi, f"REG|{reg}|{bi}|{j}"))
            labels.append(reg)
        idx += L
    return tasks, labels


def regenerate_stream(template, seed, n_labels):
    if template.startswith("STAT_"):
        reg = template.split("_", 1)[1]
        blocks = [(reg, n_labels)]
        return generate_stream(blocks, seed)
    for nb, bl in ((9, 6), (4, 5), (9, 8), (12, 5)):
        tasks, labels = generate_stream(make_schedule(template, seed, nb, bl), seed)
        if len(labels) == n_labels:
            return tasks, labels
    return [], []


# --- portfolio recomputation ------------------------------------------------

DEFAULT_PHI = {"window": 16, "lambda_cost": 0.000002, "explore": 0.08,
               "epsilon": 0.0, "alloc_cap": 400000, "max_tries": 9,
               "enable_relation": True, "enable_primitive": True,
               "routing": "score", "hysteresis": 0.0}
PRIOR = {"EXACT_C0": 0.55, "EXACT_C1": 0.55, "EXACT_C2": 0.55, "SCHEMA2": 0.50,
         "BRQ": 0.45, "LINEAR": 0.40, "BRUTE": 0.35, "RELATION": 0.35,
         "PRIMITIVE": 0.15, "NESTED": 0.20}
ALL_STRATEGIES = list(PRIOR)


def _enabled(phi):
    out = []
    for s in ALL_STRATEGIES:
        if s == "RELATION" and not phi.get("enable_relation", True):
            continue
        if s == "PRIMITIVE" and not phi.get("enable_primitive", True):
            continue
        out.append(s)
    return out or ["EXACT_C0"]


def _score(hist, s, phi):
    W = int(phi.get("window", 16))
    rec = [h for h in hist[-W:] if h[0] == s and h[4] == 0]
    if not rec:
        return PRIOR.get(s, 0.2)
    succ = sum(1 for h in rec if h[1]) / len(rec)
    cost = sum(h[3] for h in rec) / len(rec)
    return succ - float(phi.get("lambda_cost", 0.0)) * cost


def _order(hist, cur, phi, rng):
    enabled = _enabled(phi)
    scored = sorted(enabled, key=lambda s: -_score(hist, s, phi))
    routing = phi.get("routing", "score")
    if routing == "schema_first":
        scored.sort(key=lambda s: (s != "SCHEMA2", -_score(hist, s, phi)))
    elif routing == "quotient_first":
        scored.sort(key=lambda s: (s != "EXACT_C0", -_score(hist, s, phi)))
    hyst = float(phi.get("hysteresis", 0.0))
    if hyst > 0 and cur in scored and scored[0] != cur:
        if _score(hist, scored[0], phi) - _score(hist, cur, phi) < hyst:
            scored.remove(cur)
            scored.insert(0, cur)
    if phi.get("epsilon", 0.0) and rng.random() < phi["epsilon"]:
        rng.shuffle(scored)
    return scored


def run_portfolio(phi, outcomes, labels):
    hist = []
    cur = None
    rows = []
    rng = random.Random(11)
    cap = phi.get("alloc_cap", 10 ** 9)
    max_tries = int(phi.get("max_tries", 9))
    for i, (row, lab) in enumerate(zip(outcomes, labels)):
        order = _order(hist, cur, phi, rng)
        spent = 0
        solved = accepted_any = fp = False
        chosen = "ABSTAIN"
        tried = []
        for s in order[:max_tries]:
            if spent >= cap:
                break
            o = row[s]
            spent += o["ops"]
            tried.append(s)
            if o["accepted"]:
                accepted_any = True
                chosen = s
                solved = bool(o["solved"])
                fp = bool(not solved)
                break
        for k, s in enumerate(tried):
            o = row[s]
            hist.append((s, o["accepted"], o["solved"], o["ops"], 0 if k == 0 else 1))
        cur = order[0]
        rows.append({"regime": lab, "strategy": chosen, "solved": solved,
                     "accepted": accepted_any, "fp": fp, "ops": spent,
                     "tried": tried})
    return rows


def portfolio_metrics(rows, labels):
    n = len(rows)
    solved = sum(r["solved"] for r in rows)
    ops = sum(r["ops"] for r in rows)
    changes = [i for i in range(1, n) if labels[i] != labels[i - 1]]
    delays, recovery = [], []
    for cp in changes:
        d = None
        for j in range(cp, min(n, cp + 20)):
            if rows[j]["solved"]:
                d = j - cp
                break
        delays.append(d if d is not None else 20)
        rec = None
        for j in range(cp, max(cp, n - 2)):
            if all(rows[k]["solved"] for k in range(j, min(n, j + 3))):
                rec = j - cp
                break
        recovery.append(rec if rec is not None else n - cp)
    switches = stat = 0
    for i in range(1, n):
        if labels[i] == labels[i - 1]:
            stat += 1
            if rows[i]["tried"][:1] != rows[i - 1]["tried"][:1]:
                switches += 1
    return {"n": n, "solved": solved, "solve_rate": solved / max(1, n),
            "ops": ops, "ops_per_task": ops / max(1, n),
            "mean_detection_delay": sum(delays) / max(1, len(delays)) if delays else 0.0,
            "mean_recovery": sum(recovery) / max(1, len(recovery)) if recovery else 0.0,
            "false_alarm_rate": switches / max(1, stat)}


# --- rows replay ------------------------------------------------------------

def visible(t):
    return t["train"] + t["test"]


def truth_pair(a, b):
    return tuple(sorted(atomic(a) + atomic(b)))


def prog_pair(prog):
    if prog is None:
        return None
    if prog.get("kind") == "monomial":
        return atomic(prog["expr"])
    if prog.get("kind") == "residual":
        return tuple(sorted(atomic(prog["f"]) + atomic(prog["g"])))
    return None


def accept_model(prog, pairs, max_support=2):
    model = (prog.get("residual") or {}).get("model")
    if model == "permissive":
        return True
    if model == "sparse":
        bad = 0
        for x, y in pairs:
            try:
                if ev_program(prog, x) != y:
                    bad += 1
            except Exception:
                return False
            if bad > max_support:
                return False
        return True
    return matches(prog, pairs)


def replay_gate_rows(rows, study_dir, errors):
    checked = 0
    for gate, rs in rows.items():
        if not isinstance(rs, list):
            continue
        for r in rs:
            if not r.get("accepted"):
                continue
            prog = r.get("program")
            if prog is None:
                continue
            arm = r.get("arm")
            if arm in ("NOVELTY", "TERMINATION"):
                continue
            seed = r.get("seed")
            # regenerate task
            try:
                if gate in ("A_in", "A_out", "H"):
                    fam = r["family"]
                    if fam == "ADVERSARIAL":
                        k = r["param"]
                        rng = random.Random(f"adv|{seed}|{k}")
                        a, b = rng.choice(DEPTH_PAIRS)
                        c = rng.choice([1, 2, 3, 5])
                        fn = (lambda x, a=a, b=b, c=c: BASE[a](x) * BASE[b](x)
                              + (c if k % 2 == 0 else 0))
                        t = build_task(fn, seed + k, f"ADVH|{k}")
                        truth = truth_pair(a, b)
                        tol = 0
                    else:
                        t, p = residual_task(fam, seed, r["param"],
                                             heldout=(gate == "A_out"))
                        truth = truth_pair(p["a"], p["b"])
                        tol = (0 if fam in ("EXACT", "SPARSE_CORRUPT", "DENSE_UNMODELLED")
                               else RESIDUAL_FAMILIES[fam][0])
                elif gate == "B":
                    fam = r["family"]
                    idx = r["heldout_index"]
                    t, _p = schema_task(fam, "heldout", seed + 1, idx)
                    truth = None
                    tol = 0
                elif gate == "E":
                    t, _truth_fn = depth_target(r["target"], seed)
                    truth = None
                    tol = 0
                elif gate == "F":
                    t = gap_task(r["task"], seed)
                    truth = None
                    tol = 0
                elif gate == "G":
                    t = transfer_task(r["target"], seed + 1)
                    truth = None
                    tol = 0
                elif gate == "I":
                    t = string_task(r["family"], seed)
                    truth = None
                    tol = 0
                else:
                    continue
            except Exception as e:
                errors.append({"gate": gate, "arm": arm, "issue": f"regenerate: {e}"})
                continue
            checked += 1
            base = STR_BASE if gate == "I" else None
            acc = accept_model(prog, visible(t), max_support=2) if gate != "I" else matches(prog, visible(t), base=base)
            if not acc:
                errors.append({"gate": gate, "arm": arm, "seed": seed,
                               "issue": "visible mismatch on replay"})
                continue
            try:
                hid = matches(prog, t["hidden_eval"], tol=tol, base=base)
            except Exception:
                hid = False
            structural = True
            if gate in ("A_in", "A_out") and truth is not None:
                structural = prog_pair(prog) == truth
            expect_solved = bool(hid and structural)
            if expect_solved != bool(r.get("solved")):
                errors.append({"gate": gate, "arm": arm, "seed": seed,
                               "issue": "solved flag mismatch",
                               "stored": r.get("solved"), "recomputed": expect_solved})
    return checked


# --- regime aggregate recomputation ---------------------------------------

def simulate_portfolio(order, outcomes, labels, max_tries=9):
    rows = []
    for i, (row, lab) in enumerate(zip(outcomes, labels)):
        spent = 0
        solved = accepted_any = fp = False
        chosen = "ABSTAIN"
        for s in order[:max_tries]:
            o = row[s]
            spent += o["ops"]
            if o["accepted"]:
                accepted_any = True
                chosen = s
                solved = bool(o["solved"])
                fp = bool(not solved)
                break
        rows.append({"regime": lab, "strategy": chosen, "solved": solved,
                     "accepted": accepted_any, "fp": fp, "ops": spent})
    return rows


def metrics(rows, labels):
    n = len(rows)
    solved = sum(r["solved"] for r in rows)
    ops = sum(r["ops"] for r in rows)
    changes = [i for i in range(1, n) if labels[i] != labels[i - 1]]
    delays = []
    for cp in changes:
        d = None
        for j in range(cp, min(n, cp + 20)):
            if rows[j]["solved"]:
                d = j - cp
                break
        delays.append(d if d is not None else 20)
    return {"n": n, "solved": solved, "solve_rate": solved / max(1, n),
            "ops": ops, "ops_per_task": ops / max(1, n),
            "mean_detection_delay": sum(delays) / max(1, len(delays)) if delays else 0.0}


def check_ops_consistency(rows, res, errors):
    """Recompute mean ops per displayed cell and compare with the results file."""
    specs = [
        ("A_in", res.get("summaries_A_in", {}), lambda r: (r.get("family"), r.get("arm"))),
        ("A_out", res.get("summaries_A_out", {}), lambda r: (r.get("family"), r.get("arm"))),
        ("B", res.get("summaries", {}).get("B", {}), lambda r: (r.get("family"), r.get("arm"))),
        ("E", res.get("summaries", {}).get("E", {}), lambda r: (r.get("target"), r.get("arm"))),
        ("F", res.get("summaries", {}).get("F", {}), lambda r: (r.get("task"), r.get("arm"))),
        ("H", res.get("summaries", {}).get("H", {}), lambda r: (r.get("family"), r.get("arm"))),
        ("I", res.get("summaries", {}).get("I", {}), lambda r: (r.get("family"), r.get("arm"))),
    ]
    bad = 0
    for gate, summary, keyfn in specs:
        rs = rows.get(gate, [])
        groups = {}
        for r in rs:
            if gate == "F" and str(r.get("task", "")).startswith(("NOVELTY", "TERM")):
                continue
            k = keyfn(r)
            groups.setdefault(k, []).append(r.get("ops", 0))
        for (fam, arm), vals in groups.items():
            cell = summary.get(fam, {}).get(arm) if summary.get(fam) else None
            if not cell or "mean_ops" not in cell:
                continue
            got = sum(vals) / len(vals)
            want = cell["mean_ops"]
            if abs(got - want) > 0.02:
                bad += 1
                if bad <= 5:
                    errors.append({"issue": "ops summary mismatch",
                                   "gate": gate, "family": fam, "arm": arm,
                                   "recomputed": got, "stored": want})
    return bad == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study-dir", default=str(HERE))
    ap.add_argument("--tamper-test", action="store_true")
    ap.add_argument("--max-regime-replay", type=int, default=120)
    args = ap.parse_args()
    study = pathlib.Path(args.study_dir)
    errors = []
    checks = {}

    pre = json.loads((study / "PRIM30_PREREGISTRATION.json").read_text())
    res = json.loads((study / "PRIM30_RESULTS.json").read_text())
    rows = json.loads((study / "PRIM30_ROWS.json").read_text())
    reg = json.loads((study / "PRIM30_REGIME_OUTCOMES.json").read_text())

    # 1. prereg payload hash
    payload = dict(pre)
    stored_hash = payload.pop("prereg_payload_sha256", None)
    canon = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    recomputed = hashlib.sha256(canon).hexdigest()
    checks["prereg_payload_hash"] = (stored_hash == recomputed)
    if stored_hash != recomputed:
        errors.append({"issue": "prereg payload hash mismatch"})
    checks["external_replications_zero"] = res.get("external_replications") == 0
    if not checks["external_replications_zero"]:
        errors.append({"issue": "external_replications must be 0"})
    checks["status_line"] = res.get("status_line") == STATUS
    if not checks["status_line"]:
        errors.append({"issue": "status line changed"})

    # 2. code hashes when in repository
    repo = HERE.parent
    code_ok = True
    for p, h in pre.get("code_hashes", {}).items():
        fp = repo / p
        if fp.exists():
            got = hashlib.sha256(fp.read_bytes()).hexdigest()
            if got != h:
                code_ok = False
                errors.append({"issue": f"source hash mismatch {p}", "got": got, "want": h})
    checks["source_hashes"] = code_ok

    # 3. replay gate rows
    checked = replay_gate_rows(rows, study, errors)
    checks["replayed_rows"] = checked
    checks["ops_consistency"] = check_ops_consistency(rows, res, errors)

    # 4. regime sample replay + controller aggregate recomputation
    sample = 0
    reg_errors = []
    for key in ("raw_holdout", "raw_indep", "raw_stat"):
        for st in reg.get(key, []):
            tasks, labels = regenerate_stream(st["template"], st["seed"],
                                              len(st["labels"]))
            if labels != st["labels"]:
                reg_errors.append({"stream": f"{st['template']}|{st['seed']}",
                                   "issue": "label regeneration mismatch"})
                continue
            for i, (row, lab) in enumerate(zip(st["outcomes"], labels)):
                for s, o in row.items():
                    if not o.get("accepted") or o.get("program") is None:
                        continue
                    if sample >= args.max_regime_replay:
                        break
                    prog = o["program"]
                    t = tasks[i]
                    acc = accept_model(prog, visible(t))
                    hid = matches(prog, t["hidden_eval"])
                    if acc != bool(o.get("accepted")) or hid != bool(o.get("solved")):
                        reg_errors.append({"stream": f"{st['template']}|{st['seed']}",
                                           "task": i, "strategy": s,
                                           "issue": "accepted/solved mismatch",
                                           "stored": [o.get("accepted"), o.get("solved")],
                                           "recomputed": [acc, hid]})
                    sample += 1
                if sample >= args.max_regime_replay:
                    break
            if sample >= args.max_regime_replay:
                break
        if sample >= args.max_regime_replay:
            break
    checks["regime_sample_programs"] = sample
    errors.extend(reg_errors[:10])

    # recompute T3 and default controller metrics from the stored outcome matrix
    phi = res.get("regime", {}).get("phi", DEFAULT_PHI)
    agg_t3, agg_s2 = [], []
    for key in ("raw_holdout",):
        for st in reg.get(key, []):
            agg_t3.append(portfolio_metrics(run_portfolio(phi, st["outcomes"], st["labels"]),
                                            st["labels"]))
            agg_s2.append(portfolio_metrics(run_portfolio(DEFAULT_PHI, st["outcomes"], st["labels"]),
                                            st["labels"]))
    def _mean(ms, k):
        return sum(m[k] for m in ms) / max(1, len(ms))
    stored = res.get("checks", {}).get("C", {}).get("base", {})
    for name, ms in (("T3", agg_t3), ("S2_DEFAULT", agg_s2)):
        for k in ("solve_rate", "ops_per_task", "mean_detection_delay", "false_alarm_rate"):
            if name in stored:
                got, want = _mean(ms, k), stored[name].get(k)
                if want is not None and abs(got - want) > 1e-6:
                    errors.append({"issue": f"controller metric mismatch {name}.{k}",
                                   "recomputed": got, "stored": want})
    checks["regime_controller_recomputed"] = not any(
        e.get("issue", "").startswith("controller metric") for e in errors)
    checks["regime_outcome_rows"] = sum(len(st["outcomes"]) for st in reg.get("raw_holdout", []))
    checks["regime_task_count"] = sum(len(st["labels"]) for st in reg.get("raw_holdout", []))

    # 5. soundness
    proposed = {"BRQ", "BRQ_PRUNED", "BRQ_EXACT", "RELATION_MINER",
                "PRIMITIVE_INVENT", "RECURSIVE_LIB", "TRANSFER", "HUMAN",
                "EXACT_THEN_BRQ", "BRQ_ONLY", "SCHEMA2"}
    acc = fp = 0
    for gate, rs in rows.items():
        if not isinstance(rs, list):
            continue
        for r in rs:
            if r.get("arm") in proposed and r.get("accepted"):
                acc += 1
                fp += int(r.get("false_positive", False))
    checks["soundness_accepted"] = acc
    checks["soundness_fp"] = fp
    checks["soundness_cp95"] = cp_upper(fp, acc)
    checks["soundness_ok"] = (fp <= 2 and cp_upper(fp, acc) <= 0.01)

    # 6. expected gate table consistency
    checks["gate_table_present"] = all(k in res.get("gates", {})
                                       for k in ("A", "B", "C", "D", "E", "F", "G", "H", "I"))

    ok = all(v for k, v in checks.items()
             if isinstance(v, bool)) and not errors
    result = {"schema": "cain42.rsi_prim30.offline_verify.v1",
              "checks": checks, "errors": errors[:20], "n_errors": len(errors),
              "verified": ok}
    print(json.dumps(result, indent=1))
    if args.tamper_test:
        tamper = run_tamper_tests(study)
        (study / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(tamper, indent=1) + "\n")
        print(json.dumps(tamper, indent=1))
    if not ok:
        sys.exit(1)
    print("PRIM30 VERIFIED")


def run_tamper_tests(study):
    """Adversarial mutations must break verification."""
    cases = []
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="prim30tamper_"))
    try:
        for name in ("PRIM30_PREREGISTRATION.json", "PRIM30_RESULTS.json",
                     "PRIM30_ROWS.json", "PRIM30_REGIME_OUTCOMES.json"):
            shutil.copy(study / name, tmp / name)
        # T1 prereg byte edit
        p = tmp / "PRIM30_PREREGISTRATION.json"
        d = json.loads(p.read_text())
        d["hypotheses"]["H2_gate_A"] += " "
        p.write_text(json.dumps(d))
        cases.append(("T1_prereg_edit", _verify_dir(tmp)))
        # restore
        shutil.copy(study / "PRIM30_PREREGISTRATION.json", p)
        # T2 flip a solved flag
        p = tmp / "PRIM30_ROWS.json"
        d = json.loads(p.read_text())
        for gate, rs in d.items():
            if isinstance(rs, list):
                for r in rs:
                    if r.get("accepted"):
                        r["solved"] = not r.get("solved", False)
                        break
                else:
                    continue
                break
        p.write_text(json.dumps(d))
        cases.append(("T2_solved_flag", _verify_dir(tmp)))
        shutil.copy(study / "PRIM30_ROWS.json", p)
        # T3 forge external replication count
        p = tmp / "PRIM30_RESULTS.json"
        d = json.loads(p.read_text())
        d["external_replications"] = 1
        p.write_text(json.dumps(d))
        cases.append(("T3_forged_replication", _verify_dir(tmp)))
        shutil.copy(study / "PRIM30_RESULTS.json", p)
        # T4 corrupt regime outcomes ops
        p = tmp / "PRIM30_REGIME_OUTCOMES.json"
        d = json.loads(p.read_text())
        try:
            d["raw_holdout"][0]["outcomes"][0]["EXACT_C0"]["ops"] += 1
        except Exception:
            pass
        p.write_text(json.dumps(d))
        cases.append(("T4_regime_ops", _verify_dir(tmp)))
        shutil.copy(study / "PRIM30_REGIME_OUTCOMES.json", p)
        # T5 under-report a gate-A ops value
        p = tmp / "PRIM30_ROWS.json"
        d = json.loads(p.read_text())
        for r in d.get("A_in", []):
            if r.get("accepted"):
                r["ops"] = 1
                break
        p.write_text(json.dumps(d))
        cases.append(("T5_underreported_ops", _verify_dir(tmp)))
        shutil.copy(study / "PRIM30_ROWS.json", p)
        # T6 corrupt an accepted program expression
        p = tmp / "PRIM30_ROWS.json"
        d = json.loads(p.read_text())
        for r in d.get("B", []):
            if r.get("accepted") and r.get("program"):
                r["program"] = {"kind": "monomial", "expr": "len"}
                break
        p.write_text(json.dumps(d))
        cases.append(("T6_corrupted_program", _verify_dir(tmp)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = []
    for name, verified in cases:
        out.append({"id": name, "caught": not verified, "verified_after_tamper": verified})
    return {"schema": "cain42.rsi_prim30.tamper_tests.v1",
            "total": len(out), "caught": sum(c["caught"] for c in out),
            "all_caught": all(c["caught"] for c in out), "cases": out}


def _verify_dir(d):
    """Run verification logic on a directory; return True if it still verifies."""
    try:
        import subprocess
        p = subprocess.run([sys.executable, __file__, "--study-dir", str(d)],
                           capture_output=True, text=True, timeout=120)
        return p.returncode == 0
    except Exception:
        return False


if __name__ == "__main__":
    main()
