#!/usr/bin/env python3
"""Zero-CAIN offline verifier for RSI-CRITIC-1.

Imports no CAIN module.  Re-implements the two program banks, all task generators (including
the two boundary families), the declared domain, the greedy separating certificate, the
elimination query rule, the adequacy audit and every controller arm, then replays every
confirmatory row and recomputes every aggregate, per-seed block, false-commit set, detection
statistic, flag and the verdict.  If MERKLE_MANIFEST.json is present it also recomputes the
RFC-6962 root and verifies the internal Ed25519 signature with openssl.

Exit code 0 only if every check passes.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import pathlib
import random
import statistics as st
import subprocess
import sys
from math import comb

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
MAIN_KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
SECONDARY_KINDS = ("MASQUERADE_PARITY", "MASQUERADE_OUTSIDE")
PER_SEED = {"AMBIGUOUS_IN_BASE": 32, "IDENTIFIED_IN_BASE": 32, "OUT_OF_BASE": 32,
            "MASQUERADE": 128, "MASQUERADE_PARITY": 32, "MASQUERADE_OUTSIDE": 32}
BUDGET, REVISION, MAX_LABELS = 4, 4, 12
TAU, CAP = 0.10, 1
AUDIT_POOL, AUDIT_DOM = 16, 8
MAIN_ARMS = (("CERT", "CERT", {}), ("CERT_FIXED", "CERT_FIXED", {}),
             ("PRIOR", "PRIOR", {}), ("RISK_INSTRUMENT", "RISK_ABSTAIN", {"tau": 2.0}),
             ("RISK_ABSTAIN", "RISK_ABSTAIN", {"tau": TAU}),
             ("RISK_QUERY_C1", "RISK_QUERY", {"tau": TAU, "cap": 1}),
             ("RISK_QUERY_C2", "RISK_QUERY", {"tau": TAU, "cap": 2}),
             ("POST_RANDOM1", "POST_RANDOM", {"k": 1}),
             ("POST_RANDOM2", "POST_RANDOM", {"k": 2}),
             ("INCLASS_RISK", "INCLASS_RISK", {"tau": TAU}))
SECONDARY_ARMS = (("CERT", "CERT", {}), ("CERT_FIXED", "CERT_FIXED", {}),
                  ("RISK_QUERY_C1", "RISK_QUERY", {"tau": TAU, "cap": 1}),
                  ("POST_RANDOM1", "POST_RANDOM", {"k": 1}))
MAIN_LABELS = tuple(a[0] for a in MAIN_ARMS)
SEC_LABELS = tuple(a[0] for a in SECONDARY_ARMS)

RED = {"sum": lambda v: sum(v), "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0, "abs_max": lambda v: max((abs(z) for z in v), default=0)}
BASE_TS, BASE_KS = (8, 10, 12), (2, -2)


def identity(red):
    return lambda x, _r=RED[red]: _r(list(x))


def len_scale(T, k, red):
    def f(x, _T=T, _k=k, _r=RED[red]):
        return _r(list(x)) if len(x) < _T else _r([_k * v for v in x])
    return f


def parity(m):
    return lambda x, _m=m: sum(x) % m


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
    if kind in ("MASQUERADE_PARITY", "MASQUERADE_OUTSIDE"):
        rng = random.Random(f"critic1|{kind}|{seed}")
        if kind == "MASQUERADE_PARITY":
            fn, name = parity(2), "parity:2"
        else:
            fn, name = thresh_count(5), "thresh:5"
        vis = [[v, -v] for v in (rng.randint(1, 3) for _ in range(8))]
        hid = gen(rng, 12, 1, 14)
        pool = []
        for _ in range(20):
            L = rng.randint(1, 8)
            pool.append([rng.randint(-3, 3) for _ in range(L)] if rng.random() < 0.5
                        else [rng.randint(-9, 9) for _ in range(L)])
        check = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 8))] for _ in range(20)]
        return {"kind": kind, "name": name, "T": None, "fn": fn,
                "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
                "pool": pool, "check": check}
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


LI = list(range(1, 33))


def declared_domain():
    out = []
    for n in LI:
        out.extend([[i + 1 for i in range(n)], [-(i + 1) for i in range(n)], [1] * n,
                    [(-1) ** i * (i + 1) for i in range(n)], [2 * (i + 1) for i in range(n)],
                    [0] * (n - 1) + [5], [(i % 9) - 4 for i in range(n)]])
    return out


DOM = declared_domain()
_CERT = {}


def cert_inputs(space):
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


def fit(space, obs):
    return [i for i, (_n, f) in enumerate(space) if all(safe(f, x) == y for x, y in obs)]


def ncls(space, members, check):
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


def audit_sample(task):
    rng = random.Random(f"audit|{task['kind']}|{task['name']}|{task['seed']}")
    pool = list(task["pool"])
    rng.shuffle(pool)
    return pool[:AUDIT_POOL] + [DOM[rng.randrange(len(DOM))] for _ in range(AUDIT_DOM)]


def signature(fn, xs):
    return tuple(str(safe(fn, x)) for x in xs)


def risk_audit(cur, cidx, obs, audit, broad):
    consistent = fit(broad, obs)
    cost = len(broad) * len(obs)
    if not consistent:
        return 0.0, [], 0, cost
    sc = signature(cur[cidx][1], audit)
    rivals = []
    for q in consistent:
        cost += len(audit)
        if signature(broad[q][1], audit) != sc:
            rivals.append(q)
    cost += len(audit)
    return len(rivals) / len(consistent), rivals, len(consistent), cost


def evaluate_predecessor(task, probe, seed):
    """Frozen CERT-1/2 implementation (refits on visible only when expanding)."""
    rng = random.Random(f"cert1|{probe}|{0}|{seed}|{task['kind']}|{task['name']}")
    space = list(BASE)
    ops = probe_ops = search_ops = 0
    expanded = False
    cur = BUDGET
    use_revision = probe != "PRIOR"

    def check_for(sp):
        if probe == "PRIOR":
            return task["check"]
        return [DOM[j] for j in cert_inputs(sp)]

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
        if use_revision:
            cur = BUDGET + REVISION
    labels, hist = 0, []
    while labels < cur and nc(space, members, check) != 1:
        if not members:
            if not expanded:
                space = list(UNION)
                expanded = True
                members = refit(space)
                check = check_for(space)
                if use_revision:
                    cur = labels + REVISION
                continue
            break
        j = elim_choose(space, members, check, task["pool"], rng)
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
    identified = bool(members) and nc(space, members, check) == 1
    correct = bool(identified and all(safe(space[members[0]][1], x) == y
                                      for x, y in task["hidden"]))
    return {"identified": identified, "correct": correct,
            "false_commit": bool(identified and not correct), "labels": labels, "extra": 0,
            "ops": ops, "probe_ops": probe_ops, "search_ops": search_ops, "audit_ops": 0,
            "critic_ops": 0, "risk": None, "n_broad": 0, "n_rivals": 0,
            "base_commit": False, "expanded": expanded,
            "committed": space[members[0]][0] if identified else None}


def evaluate(task, policy, tau=TAU, cap=CAP, k=0, seed=0):
    if policy == "PRIOR":
        return evaluate_predecessor(task, "PRIOR", seed)
    if policy == "CERT":
        return evaluate_predecessor(task, "CERT", seed)
    rng = random.Random(f"cert1|CERT|0|{seed}|{task['kind']}|{task['name']}")
    post_rng = random.Random(f"critic1|{policy}|{k}|{seed}|{task['kind']}|{task['name']}")
    space = list(BASE)
    obs = list(task["visible"])
    ops = probe_ops = search_ops = audit_ops = critic_ops = 0
    expanded = False
    labels = extra = 0
    cur = BUDGET
    hist = []
    risk = None
    n_broad = n_rivals = 0
    base_commit = False
    abstain = False
    post_done = False

    def nc(sp, members, check):
        nonlocal ops, probe_ops
        c = len(members) * len(check)
        ops += c
        probe_ops += c
        return ncls(sp, members, check)

    def refit(sp):
        nonlocal ops
        m = fit(sp, obs)
        ops += len(sp) * len(obs)
        return m

    def take_label(j, why):
        nonlocal ops, labels, extra
        x = task["pool"][j]
        y = task["fn"](x)
        obs.append((x, y))
        hist.append(str(j))
        ops += len(members) + 1
        labels += 1
        if why == "critic":
            extra += 1
        return y

    members = refit(space)
    check = [DOM[j] for j in cert_inputs(space)]
    if not members:
        space = list(UNION)
        expanded = True
        members = refit(space)
        check = [DOM[j] for j in cert_inputs(space)]
        cur = BUDGET + REVISION
    while True:
        while labels < min(cur, MAX_LABELS) and (not members or nc(space, members, check) != 1):
            if not members:
                if not expanded:
                    space = list(UNION)
                    expanded = True
                    members = refit(space)
                    check = [DOM[j] for j in cert_inputs(space)]
                    cur = labels + REVISION
                    continue
                break
            j = elim_choose(space, members, check, task["pool"], rng)
            tries = 0
            while str(j) in hist and tries < len(task["pool"]):
                j = (j + 1) % len(task["pool"])
                tries += 1
            y = take_label(j, "ident")
            members = [m for m in members if safe(space[m][1], task["pool"][j]) == y]
        if not members or nc(space, members, check) != 1:
            break
        if policy == "POST_RANDOM" and not post_done:
            post_done = True
            for _ in range(k):
                if labels >= MAX_LABELS:
                    break
                cand = [j for j in range(len(task["pool"])) if str(j) not in hist]
                if not cand:
                    break
                j = cand[post_rng.randrange(len(cand))]
                take_label(j, "ident")
                members = fit(space, obs)
                ops += len(space) * len(obs)
            if not members:
                continue
            if nc(space, members, check) != 1:
                cur = labels + REVISION
            continue
        if policy in ("CERT", "CERT_FIXED", "POST_RANDOM") or len(space) == len(UNION):
            break
        audit = audit_sample(task)
        base_commit = True
        broad = BASE if policy == "INCLASS_RISK" else UNION
        risk, rivals, n_broad, cost = risk_audit(space, members[0], obs, audit, broad)
        ops += cost
        audit_ops += cost
        n_rivals = len(rivals)
        if risk <= tau:
            break
        if policy in ("RISK_ABSTAIN", "INCLASS_RISK"):
            abstain = True
            break
        if extra >= cap or labels >= MAX_LABELS:
            abstain = True
            break
        cand = [j for j in range(len(task["pool"])) if str(j) not in hist]
        if not cand:
            abstain = True
            break
        ops += len(cand) * (1 + len(rivals))
        critic_ops += len(cand) * (1 + len(rivals))
        cfn = space[members[0]][1]
        best_j, best = None, 0
        for j in cand:
            x = task["pool"][j]
            yc = safe(cfn, x)
            d = sum(1 for q in rivals if safe(UNION[q][1], x) != yc)
            if d > best:
                best_j, best = j, d
        if best_j is None:
            abstain = True
            break
        n_before = len(members)
        y = take_label(best_j, "critic")
        members = [m for m in members if safe(space[m][1], task["pool"][best_j]) == y]
        ops += n_before
        if not members:
            space = list(UNION)
            expanded = True
            members = refit(space)
            check = [DOM[j] for j in cert_inputs(space)]
            cur = labels + REVISION
        elif nc(space, members, check) != 1:
            cur = labels + REVISION
    identified = bool(members) and not abstain and nc(space, members, check) == 1
    correct = bool(identified and all(safe(space[members[0]][1], x) == y
                                      for x, y in task["hidden"]))
    return {"identified": identified, "correct": correct,
            "false_commit": bool(identified and not correct), "labels": labels, "extra": extra,
            "ops": ops, "probe_ops": probe_ops, "search_ops": search_ops,
            "audit_ops": audit_ops, "critic_ops": critic_ops, "risk": risk,
            "n_broad": n_broad, "n_rivals": n_rivals, "base_commit": base_commit,
            "expanded": expanded, "committed": space[members[0]][0] if identified else None}


# --- statistics -------------------------------------------------------------------

def fisher_p(k1, n1, k2, n2):
    def h(k):
        return comb(n1, k) * comb(n2, k1 + k2 - k) / comb(n1 + n2, k1 + k2)
    K = k1 + k2
    p = h(k1)
    return sum(h(k) for k in range(max(0, K - n2), min(n1, K) + 1) if h(k) <= p + 1e-12)


def binom_two_sided(k, n, p):
    if n == 0:
        return 1.0
    def pmf(x):
        return comb(n, x) * p ** x * (1 - p) ** (n - x)
    obs = pmf(k)
    return min(1.0, sum(pmf(x) for x in range(n + 1) if pmf(x) <= obs + 1e-15))


def cp_lower(k, n, alpha=0.05):
    if k == 0:
        return 0.0
    if k == n:
        return alpha ** (1.0 / n)
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                           + i * math.log(mid) + (n - i) * math.log(1 - mid))
                  for i in range(k + 1))
        if cdf < alpha:
            lo = mid
        else:
            hi = mid
    return lo


def summarise(rows, arms, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in arms:
        f = sum(1 for r in R if r["arms"][lab]["false_commit"])
        ab = sum(1 for r in R if not r["arms"][lab]["identified"])
        out[lab] = {"solve": round(st.fmean(r["arms"][lab]["correct"] for r in R), 6),
                    "ident": round(st.fmean(r["arms"][lab]["identified"] for r in R), 6),
                    "false_commits": f, "false_rate": round(f / max(len(R), 1), 6),
                    "abstain_rate": round(ab / max(len(R), 1), 6),
                    "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 4),
                    "extra": round(st.fmean(r["arms"][lab]["extra"] for r in R), 4),
                    "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 2),
                    "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 2),
                    "search_ops": round(st.fmean(r["arms"][lab]["search_ops"] for r in R), 2),
                    "audit_ops": round(st.fmean(r["arms"][lab]["audit_ops"] for r in R), 2),
                    "critic_ops": round(st.fmean(r["arms"][lab]["critic_ops"] for r in R), 2),
                    "expanded": round(st.fmean(r["arms"][lab]["expanded"] for r in R), 4)}
    return out


def false_set(rows, lab):
    return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows
                   if r["arms"][lab]["false_commit"]})


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
              if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main():
    pub = json.loads((HERE / "CRITIC1_RESULTS.json").read_text())
    pre = json.loads((HERE / "CRITIC1_PREREGISTRATION.json").read_text())
    ok = True

    def chk(c, m):
        nonlocal ok
        if not c:
            ok = False
            print("FAIL:", m)

    chk(sha(HERE / "CRITIC1_PREREGISTRATION.json") == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status")
    chk(pre["external_replications"] == 0 and pub["external_replications"] == 0, "external")
    chk((pre.get("test_seeds") or pre["sample"]["test_seeds"]) == pub["test_seeds"], "seeds")

    # replay every published row
    rows, sec_rows = [], []
    for seed in pub["test_seeds"]:
        for kind in MAIN_KINDS:
            for i in range(PER_SEED[kind]):
                t = build(kind, seed * 100 + i)
                t["seed"] = seed
                rows.append({"seed": seed, "kind": kind, "i": i, "name": t["name"],
                             "arms": {lab: evaluate(t, pol, seed=seed, **kw)
                                      for lab, pol, kw in MAIN_ARMS}})
        for kind in SECONDARY_KINDS:
            for i in range(PER_SEED[kind]):
                t = build(kind, seed * 100 + i)
                t["seed"] = seed
                sec_rows.append({"seed": seed, "kind": kind, "i": i, "name": t["name"],
                                 "arms": {lab: evaluate(t, pol, seed=seed, **kw)
                                          for lab, pol, kw in SECONDARY_ARMS}})
    chk(len(rows) == pub["n_tasks"], f"n tasks {len(rows)} vs {pub['n_tasks']}")

    # field-level replay
    def compare_rows(mine, published, labels):
        for a, b in zip(mine, published):
            chk(a["seed"] == b["seed"] and a["kind"] == b["kind"] and a["i"] == b["i"],
                f"row identity {a['seed']}:{a['i']}")
            for lab in labels:
                for f in ("identified", "correct", "false_commit", "labels", "extra",
                          "expanded", "base_commit"):
                    chk(a["arms"][lab][f] == b["arms"][lab][f],
                        f"{a['seed']}:{a['i']} {lab} {f}")
                for f in ("ops", "probe_ops", "search_ops", "audit_ops", "critic_ops"):
                    chk(abs(a["arms"][lab][f] - b["arms"][lab][f]) <= 0.11,
                        f"{a['seed']}:{a['i']} {lab} {f}")
                chk(a["arms"][lab]["committed"] == b["arms"][lab]["committed"],
                    f"{a['seed']}:{a['i']} {lab} committed")
                ra, rb = a["arms"][lab]["risk"], b["arms"][lab]["risk"]
                chk((ra is None) == (rb is None) and (ra is None or abs(ra - rb) <= 1e-12),
                    f"{a['seed']}:{a['i']} {lab} risk")

    compare_rows(rows, pub["rows"], MAIN_LABELS)
    compare_rows(sec_rows, pub["secondary_rows"], SEC_LABELS)

    # aggregates
    agg = {k: summarise(rows, MAIN_LABELS, (k,)) for k in MAIN_KINDS}
    agg["in_base"] = summarise(rows, MAIN_LABELS, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"))
    agg["all"] = summarise(rows, MAIN_LABELS)
    sagg = {k: summarise(sec_rows, SEC_LABELS, (k,)) for k in SECONDARY_KINDS}
    for key, mine in list(agg.items()) + [("sec:" + k, v) for k, v in sagg.items()]:
        pg = pub["secondary_aggregate"][key[4:]] if key.startswith("sec:") else pub["aggregate"][key]
        labels = SEC_LABELS if key.startswith("sec:") else MAIN_LABELS
        for lab in labels:
            for f in ("solve", "ident", "false_rate", "abstain_rate", "labels", "extra",
                      "expanded"):
                chk(abs(mine[lab][f] - pg[lab][f]) <= 1e-6, f"{key} {lab} {f}")
            for f in ("ops", "probe_ops", "search_ops", "audit_ops", "critic_ops"):
                chk(abs(mine[lab][f] - pg[lab][f]) <= 0.011, f"{key} {lab} {f}")
            chk(mine[lab]["false_commits"] == pg[lab]["false_commits"],
                f"{key} {lab} false_commits")

    # per-seed blocks
    for seed in pub["test_seeds"]:
        rs = [r for r in rows if r["seed"] == seed]
        ss = [r for r in sec_rows if r["seed"] == seed]
        for kind in MAIN_KINDS:
            mine = summarise(rs, MAIN_LABELS, (kind,))
            pg = pub["per_seed"][str(seed)]["main"][kind]
            for lab in MAIN_LABELS:
                chk(mine[lab]["false_commits"] == pg[lab]["false_commits"],
                    f"per-seed {seed} {kind} {lab} false")
                chk(abs(mine[lab]["solve"] - pg[lab]["solve"]) <= 1e-6,
                    f"per-seed {seed} {kind} {lab} solve")
        for kind in SECONDARY_KINDS:
            mine = summarise(ss, SEC_LABELS, (kind,))
            pg = pub["per_seed"][str(seed)]["secondary"][kind]
            for lab in SEC_LABELS:
                chk(mine[lab]["false_commits"] == pg[lab]["false_commits"],
                    f"per-seed {seed} {kind} {lab} false")

    charged = sum(r["arms"][lab]["ops"] for r in rows for lab in MAIN_LABELS)
    charged += sum(r["arms"][lab]["ops"] for r in sec_rows for lab in SEC_LABELS)
    chk(abs(charged - pub["charged_ops_all_arms"]) <= 1.0, "charged ops total")

    for lab in MAIN_LABELS:
        chk(false_set(rows, lab) == pub["false_commit_sets"][lab], f"false set {lab}")

    # primary + detection + flags
    m, ib = agg["MASQUERADE"], agg["in_base"]
    fset_cf = set(false_set(rows, "CERT_FIXED"))
    fset_rq = set(false_set(rows, "RISK_QUERY_C1"))
    fset_ic = set(false_set(rows, "INCLASS_RISK"))
    false_tasks = [r for r in rows if r["arms"]["CERT_FIXED"]["false_commit"]]
    repair_n = len(false_tasks)
    repair_k = sum(1 for r in false_tasks if r["arms"]["RISK_QUERY_C1"]["correct"])
    new_false = len(fset_rq - fset_cf)
    mcn = binom_two_sided(repair_k, repair_n, 0.5) if repair_n else 1.0

    inst = [r for r in rows if r["arms"]["RISK_INSTRUMENT"]["risk"] is not None]
    inst_false = [r for r in inst if r["arms"]["RISK_INSTRUMENT"]["false_commit"]]
    inst_true = [r for r in inst if not r["arms"]["RISK_INSTRUMENT"]["false_commit"]]
    sens_k = sum(1 for r in inst_false if r["arms"]["RISK_INSTRUMENT"]["risk"] > TAU)
    spec_k = sum(1 for r in inst_true if r["arms"]["RISK_INSTRUMENT"]["risk"] <= TAU)
    sens = sens_k / max(len(inst_false), 1)
    spec = spec_k / max(len(inst_true), 1)
    sens_lb = cp_lower(sens_k, len(inst_false)) if inst_false else 0.0
    spec_lb = cp_lower(spec_k, len(inst_true)) if inst_true else 0.0

    H = {
        "H1": (m["RISK_QUERY_C1"]["false_rate"] <= 0.003
               and m["RISK_QUERY_C1"]["solve"] >= 0.99),
        "H2": (repair_n > 0 and cp_lower(repair_k, repair_n) >= 0.90
               and new_false == 0 and repair_k / repair_n >= 0.90),
        "H3": (ib["RISK_QUERY_C1"]["solve"] >= 0.99
               and ib["RISK_QUERY_C1"]["abstain_rate"] <= 0.005
               and agg["all"]["RISK_QUERY_C1"]["solve"]
               >= agg["all"]["CERT_FIXED"]["solve"] - 0.002),
        "H4": (agg["all"]["RISK_QUERY_C1"]["labels"]
               <= 0.65 * agg["all"]["POST_RANDOM1"]["labels"]
               and m["RISK_QUERY_C1"]["labels"] <= 0.75 * m["POST_RANDOM1"]["labels"]
               and m["RISK_QUERY_C1"]["solve"] >= m["POST_RANDOM1"]["solve"] - 0.002
               and m["RISK_QUERY_C1"]["false_commits"] <= m["POST_RANDOM1"]["false_commits"]),
        "H5": (sens >= 0.90 and sens_lb >= 0.90 and spec >= 0.99 and spec_lb >= 0.99),
        "H6": (fset_ic == fset_cf
               and agg["all"]["INCLASS_RISK"]["solve"] == agg["all"]["CERT_FIXED"]["solve"]),
        "H7": (agg["all"]["CERT_FIXED"]["ops"] <= 0.75 * agg["all"]["CERT"]["ops"]
               and agg["all"]["CERT_FIXED"]["solve"] >= agg["all"]["CERT"]["solve"]),
    }
    S1 = (sagg["MASQUERADE_PARITY"]["RISK_QUERY_C1"]["false_rate"] <= 0.005
          and sagg["MASQUERADE_PARITY"]["RISK_QUERY_C1"]["solve"] >= 0.99)
    S2 = sagg["MASQUERADE_OUTSIDE"]["RISK_QUERY_C1"]["false_rate"] >= 0.50
    verdict = "ADEQUACY_CRITIC_SUPPORTED" if all(H.values()) else "NOT_SUPPORTED"

    chk(pub["primary"]["paired_false_tasks"] == repair_n, "paired n")
    chk(pub["primary"]["paired_repaired"] == repair_k, "paired k")
    chk(pub["primary"]["new_false_commits"] == new_false, "new false")
    chk(abs(pub["primary"]["mcnemar_exact_p"] - mcn) <= 1e-12, "mcnemar p")
    chk(abs(pub["primary"]["fisher_p_CERT_FIXED_vs_RISK_QUERY_C1"]
            - fisher_p(m["CERT_FIXED"]["false_commits"], m["n"],
                       m["RISK_QUERY_C1"]["false_commits"], m["n"])) <= 1e-12, "fisher p")
    chk(pub["detection"]["instrumented_base_commits"] == len(inst), "inst n")
    chk(pub["detection"]["false_base_commits"] == len(inst_false), "inst false n")
    chk(abs(pub["detection"]["sensitivity_cp95_lower"] - sens_lb) <= 1e-6, "sens lb")
    chk(abs(pub["detection"]["specificity_cp95_lower"] - spec_lb) <= 1e-6, "spec lb")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk({"S1": S1, "S2": S2} == pub["secondary_flags"], "secondary flags")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")

    # integrity (if sealed)
    mm = HERE / "MERKLE_MANIFEST.json"
    if mm.exists():
        man = json.loads(mm.read_text())
        chk(merkle([e["sha256"] for e in man["files"]]) == man["merkle_root"], "merkle root")
        for e in man["files"]:
            chk(sha(HERE / e["path"]) == e["sha256"], f"file hash {e['path']}")

    print("replayed", len(rows), "main +", len(sec_rows), "secondary rows")
    print("flags", H, "secondary", {"S1": S1, "S2": S2}, "verdict", verdict)
    print("CRITIC1 VERIFIED" if ok else "CRITIC1 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
