#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-CERT-1.

Re-implements, without importing any CAIN module, the two program banks, all four task
generators, the declared domain, the greedy separating certificate, the six controller arms and
the independent positional-bank transfer audit.  It then replays every confirmatory task and
compares every aggregate, false-commit set, flag and the verdict against CERT1_RESULTS.json.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import random
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
PER_KIND, BUDGET, REVISION = 32, 4, 4
ARMS = (("PRIOR", "PRIOR", 0, 4), ("RANDOM3", "RANDOM", 3, 4), ("RANDOM3_L8", "RANDOM", 3, 8),
        ("RANDOM6", "RANDOM", 6, 4), ("RANDOM10", "RANDOM", 10, 4),
        ("RANDOM100", "RANDOM", 100, 4), ("CERT", "CERT", 0, 4))
ARM_LABELS = tuple(a[0] for a in ARMS)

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
       [(f"ls:{T}:{k}:{r}", len_scale(T, k, r)) for T, k, r in itertools.product(BASE_TS, BASE_KS, RED)]
INV = [(f"parity:{m}", parity(m)) for m in (2, 3)] + [("first", first)] + \
      [(f"thresh:{c}", thresh_count(c)) for c in (-3, 0, 3)]
UNION = BASE + INV


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def gen(rng, n, lo, hi):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]


def build(kind, seed):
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
        return {"kind": kind, "name": "thresh:3", "fn": fn, "visible": [(x, fn(x)) for x in vis],
                "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": check}
    if kind == "OUT_OF_BASE":
        name, fn = INV[rng.randrange(len(INV))]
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
    return {"kind": kind, "name": name, "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": check}


def fit(space, data):
    return [i for i, (_n, f) in enumerate(space) if all(safe(f, x) == y for x, y in data)]


LI = list(range(1, 33))


def domain():
    out = []
    for n in LI:
        out.extend([
            [i + 1 for i in range(n)],
            [-(i + 1) for i in range(n)],
            [1] * n,
            [(-1) ** i * (i + 1) for i in range(n)],
            [2 * (i + 1) for i in range(n)],
            [0] * (n - 1) + [5],
            [(i % 9) - 4 for i in range(n)],
        ])
    return out


DOM = domain()
_CERT = {}


def cert_indices(space):
    key = tuple(n for n, _ in space)
    if key in _CERT:
        return _CERT[key]
    seen, reps = set(), []
    for i, (_n, f) in enumerate(space):
        sig = tuple(str(safe(f, x)) for x in DOM)
        if sig not in seen:
            seen.add(sig)
            reps.append(i)
    need = {(a, b) for ai, a in enumerate(reps) for b in reps[ai + 1:]}
    chosen = []
    while need:
        best, bj = set(), None
        for j, x in enumerate(DOM):
            cov = {(a, b) for (a, b) in need if safe(space[a][1], x) != safe(space[b][1], x)}
            if len(cov) > len(best):
                best, bj = cov, j
        if bj is None or not best:
            break
        chosen.append(bj)
        need -= best
    _CERT[key] = chosen
    return chosen


def ncls(space, members, check):
    return len({tuple(str(safe(space[m][1], x)) for x in check) for m in members})


def choose(space, members, check, pool):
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


def evaluate(task, probe, k, budget, revision, seed):
    rng = random.Random(f"cert1|{probe}|{k}|{seed}|{task['kind']}|{task['name']}")
    space = list(BASE)
    ops = probe_ops = search_ops = 0
    expanded = False
    cur = budget

    def check_for(sp):
        if probe == "PRIOR":
            return task["check"]
        if probe == "CERT":
            return [DOM[j] for j in cert_indices(sp)]
        rr = random.Random(f"rand|{k}|{seed}|{task['kind']}|{task['name']}|{len(sp)}|"
                           f"{'_'.join(n for n, _ in sp)[:40]}")
        return [DOM[rr.randrange(len(DOM))] for _ in range(k)]

    def nc(sp, members, check):
        nonlocal ops, probe_ops
        c = len(members) * len(check)
        ops += c
        probe_ops += c
        return ncls(sp, members, check)

    def refit(sp):
        nonlocal ops
        m = fit(sp, task["visible"])
        ops += len(sp) * len(task["visible"])
        return m

    members = refit(space)
    check = check_for(space)
    if not members:
        space = list(UNION)
        expanded = True
        members = refit(space)
        check = check_for(space)
        if probe != "PRIOR":
            cur = budget + revision
    labels, hist = 0, []
    while labels < cur and nc(space, members, check) != 1:
        if not members:
            if not expanded:
                space = list(UNION)
                expanded = True
                members = refit(space)
                check = check_for(space)
                if probe != "PRIOR":
                    cur = labels + revision
                continue
            break
        j = choose(space, members, check, task["pool"])
        design = len(members) * len(task["pool"])
        ops += design
        search_ops += design
        t = 0
        while str(j) in hist and t < len(task["pool"]):
            j = (j + 1) % len(task["pool"])
            t += 1
        hist.append(str(j))
        y = task["fn"](task["pool"][j])
        ops += len(members) + 1
        members = [m for m in members if safe(space[m][1], task["pool"][j]) == y]
        labels += 1
    ident = bool(members) and nc(space, members, check) == 1
    correct = bool(ident and all(safe(space[members[0]][1], x) == y for x, y in task["hidden"]))
    return {"identified": ident, "correct": correct, "false_commit": bool(ident and not correct),
            "labels": labels, "ops": ops, "probe_ops": probe_ops, "search_ops": search_ops,
            "expanded": expanded}


def summary(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in ARM_LABELS:
        out[lab] = {
            "solve": round(st.fmean(r["arms"][lab]["correct"] for r in R), 6),
            "ident": round(st.fmean(r["arms"][lab]["identified"] for r in R), 6),
            "false_commits": sum(1 for r in R if r["arms"][lab]["false_commit"]),
            "false_rate": round(sum(1 for r in R if r["arms"][lab]["false_commit"]) / max(len(R), 1), 6),
            "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 3),
            "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 1),
            "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 1),
            "search_ops": round(st.fmean(r["arms"][lab]["search_ops"] for r in R), 1),
            "expanded": round(st.fmean(r["arms"][lab]["expanded"] for r in R), 4),
        }
    return out


# ---- independent positional bank (family B) ----
def _sum(x): return sum(x)
def _sum_even(x): return sum(x[0::2])
def _sum_odd(x): return sum(x[1::2])
def _alt(x): return sum((1 if i % 2 == 0 else -1) * v for i, v in enumerate(x))
def _maxpre(x):
    b = c = 0
    for v in x:
        c = max(0, c + v); b = max(b, c)
    return b
def _lmf(x): return (x[-1] - x[0]) if x else 0
def _rng(x): return (max(x) - min(x)) if x else 0
def _sq(x): return sum(v * v for v in x)
def _cp(x): return sum(1 for v in x if v > 0)
def _ad(x): return sum(abs(x[i + 1] - x[i]) for i in range(len(x) - 1))
def _fh(x): return sum(x[: len(x) // 2]) if x else 0
def _sh(x): return sum(x[(len(x) + 1) // 2:]) if x else 0
def _psq(x): return sum((1 if i % 2 == 0 else -1) * v * v for i, v in enumerate(x))
def _ma(x): return max((x[i] + x[i + 1] for i in range(len(x) - 1)), default=0)
def _mp(x):
    ps = [v for v in x if v > 0]
    return min(ps) if ps else 0

BASE_B = [("sum_all", _sum), ("sum_even", _sum_even), ("sum_odd", _sum_odd), ("alt_sum", _alt),
          ("max_prefix", _maxpre), ("last_minus_first", _lmf), ("range", _rng), ("sum_sq", _sq),
          ("count_pos", _cp), ("abs_diff", _ad), ("first_half", _fh), ("second_half", _sh),
          ("parity_sq", _psq), ("max_adjacent", _ma), ("min_pos", _mp)]


def big_domain(n=600, seed=424242):
    rng = random.Random(seed)
    out = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 14))] for _ in range(n)]
    for _ in range(n // 6):
        a = rng.randint(1, 4)
        out.append([a, -a])
    return out


def pair_separation(n_draws=2000, seed=2718):
    rng = random.Random(f"pairs|{seed}")
    big = big_domain()
    reps = list({tuple(str(safe(f, x)) for x in big): i
                 for i, (_n, f) in enumerate(BASE_B)}.values())
    pairs = [(a, b) for ai, a in enumerate(reps) for b in reps[ai + 1:]]

    def separates(probes):
        return all(any(safe(BASE_B[a][1], x) != safe(BASE_B[b][1], x) for x in probes)
                   for a, b in pairs)

    # use the same certificate construction as the main bank, on the positional bank
    saved = DOM
    seen, creps = set(), []
    for i, (_n, f) in enumerate(BASE_B):
        sig = tuple(str(safe(f, x)) for x in saved)
        if sig not in seen:
            seen.add(sig); creps.append(i)
    need = {(a, b) for ai, a in enumerate(creps) for b in creps[ai + 1:]}
    cert = []
    while need:
        best, bj = set(), None
        for j, x in enumerate(saved):
            cov = {(a, b) for (a, b) in need if safe(BASE_B[a][1], x) != safe(BASE_B[b][1], x)}
            if len(cov) > len(best):
                best, bj = cov, j
        if bj is None or not best:
            break
        cert.append(saved[bj]); need -= best
    out = {"n_class_pairs": len(pairs), "cert_size": len(cert), "cert_separates": separates(cert)}
    for k in (2, 3, 4, 6, 10):
        fails = 0
        for _ in range(n_draws):
            probes = [DOM[rng.randrange(len(DOM))] for _ in range(k)]
            if not separates(probes):
                fails += 1
        out[f"random{k}_fail_rate"] = round(fails / n_draws, 6)
    return out


def main():
    pub = json.loads((HERE / "CERT1_RESULTS.json").read_text())
    pre = json.loads((HERE / "CERT1_PREREGISTRATION.json").read_text())
    ok = True

    def chk(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("FAIL:", msg)

    chk(hashlib.sha256((HERE / "CERT1_PREREGISTRATION.json").read_bytes()).hexdigest()
        == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status line")
    chk(pre["external_replications"] == 0 and pub["external_replications"] == 0, "external count")
    chk(pre["test_seeds"] == pub["test_seeds"], "test seeds")

    rows = []
    for seed in pub["test_seeds"]:
        for kind in KINDS:
            for i in range(PER_KIND):
                t = build(kind, seed * 100 + i)
                rows.append({"seed": seed, "kind": kind, "i": i,
                             "arms": {lab: evaluate(t, p, k, b, REVISION, seed)
                                      for lab, p, k, b in ARMS}})

    for key in KINDS:
        mine, pg = summary(rows, (key,)), pub["aggregate"][key]
        for lab in ARM_LABELS:
            for f in ("solve", "ident", "false_rate", "expanded"):
                chk(abs(mine[lab][f] - pg[lab][f]) <= 1e-9, f"{key} {lab} {f}")
            chk(mine[lab]["false_commits"] == pg[lab]["false_commits"], f"{key} {lab} false_commits")
            chk(abs(mine[lab]["ops"] - pg[lab]["ops"]) <= 0.11, f"{key} {lab} ops "
                f"{mine[lab]['ops']} vs {pg[lab]['ops']}")
            chk(abs(mine[lab]["probe_ops"] - pg[lab]["probe_ops"]) <= 0.11, f"{key} {lab} probe_ops")
    for key, kinds in (("in_base", ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE")), ("all", None)):
        mine, pg = summary(rows, kinds), pub["aggregate"][key]
        for lab in ARM_LABELS:
            for f in ("solve", "ident", "false_rate"):
                chk(abs(mine[lab][f] - pg[lab][f]) <= 1e-9, f"{key} {lab} {f}")

    def fset(lab):
        return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows
                       if r["arms"][lab]["false_commit"]})

    for lab in ARM_LABELS:
        chk(fset(lab) == pub["false_commit_sets"][lab], f"false set {lab}")

    m = summary(rows, ("MASQUERADE",))
    ib = summary(rows, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"))
    cert_f = m["CERT"]["false_rate"]
    H = {
        "C1": (m["RANDOM3"]["false_rate"] >= 2 * max(cert_f, 1e-9)
               and m["RANDOM3"]["false_rate"] >= 0.02),
        "C2": (cert_f <= 0.01 and m["CERT"]["solve"] >= 0.97),
        "C3": (m["CERT"]["probe_ops"] <= 0.6 * m["RANDOM6"]["probe_ops"]
               and m["CERT"]["solve"] >= m["RANDOM6"]["solve"] - 0.01),
        "C4": (fset("CERT") == fset("RANDOM6") == fset("RANDOM100")),
        "C5": (ib["CERT"]["solve"] >= 0.99),
        "C7": (m["RANDOM3_L8"]["false_rate"] >= 2 * max(cert_f, 1e-9)
               and m["RANDOM3_L8"]["false_rate"] >= 0.02),
        "S2": None,
    }
    sp = pair_separation()
    H["S2"] = (sp["cert_separates"] and sp["cert_size"] <= 4
               and sp["random3_fail_rate"] >= 0.30 and sp["random6_fail_rate"] >= 0.10)
    verdict = ("CERT_IDENTIFICATION_SUPPORTED" if all(H[x] for x in ("C1", "C2", "C3", "C5"))
               else "PARTIAL" if (H["C2"] and H["C3"]) else "NOT_SUPPORTED")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")
    chk(sp == pub["transfer_S2"]["pair_separation"], f"S2 {sp} vs {pub['transfer_S2']['pair_separation']}")

    print("replayed tasks:", len(rows), "arms:", len(ARM_LABELS))
    print("flags:", H, "verdict:", verdict)
    print("CERT1 VERIFIED" if ok else "CERT1 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
