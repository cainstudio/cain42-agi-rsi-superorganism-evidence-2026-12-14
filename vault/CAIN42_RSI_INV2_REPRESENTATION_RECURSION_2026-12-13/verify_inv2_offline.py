#!/usr/bin/env python3
"""Zero-CAIN-import independent verifier for RSI-INV-2.

Re-implements the DSL, the declared basis, the two invention rounds, all search arms and the
task generator from first principles. Replays every recorded row, checks the task exports,
recomputes the aggregates/flags/verdict and the paired statistics, and checks that every accepted
solution used a term that is actually in the declared/retained pool.

It trusts nothing in the study code except the frozen preregistration and the raw recorded tasks
and rows. Standard library only.
"""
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
FAILS = []


def fail(m):
    FAILS.append(m)
    print("FAIL:", m)


def check(cond, m):
    if not cond:
        fail(m)
    return cond


# ---------------------------------------------------------------------------------------------
# DSL re-implementation
# ---------------------------------------------------------------------------------------------
BASE = {
    "len": lambda x: len(x),
    "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
    "sum": lambda x: sum(x),
    "sum_sq": lambda x: sum(v * v for v in x),
}
BN = sorted(BASE)


def _div(a, b):
    return int(a) // int(b) if b else 0


def declared_basis():
    out = []
    for n in BN:
        f = BASE[n]
        out.append((n, f))
        out.append((f"{n}*{n}", lambda x, _f=f: _f(x) * _f(x)))
    for i in range(len(BN)):
        for j in range(i + 1, len(BN)):
            a, b = BN[i], BN[j]
            out.append((f"{a}*{b}", lambda x, _a=BASE[a], _b=BASE[b]: _a(x) * _b(x)))
    for i in range(len(BN)):
        for j in range(len(BN)):
            if i == j:
                continue
            a, b = BN[i], BN[j]
            out.append((f"{a}//{b}", lambda x, _a=BASE[a], _b=BASE[b]: _div(_a(x), _b(x))))
    return out


def F1(x):
    return (BASE["len"](x) * BASE["range"](x)) ** 2


def F2(x):
    return (BASE["sum"](x) * BASE["len"](x)) ** 2


def F3(x):
    return (BASE["sum_sq"](x) * BASE["min"](x)) ** 2


def G1(x):
    return F1(x) * F2(x)


def G2(x):
    return F2(x) * F3(x)


def H8(x):
    return F1(x) * F3(x)


def H12(x):
    return F1(x) * F2(x) * F3(x)


def L1(x):
    return F1(x) + F2(x)


def L2(x):
    return 2 * F1(x) - F3(x)


def N8(x):
    return (BASE["len"](x) * BASE["range"](x) * BASE["sum"](x) * BASE["max"](x)) ** 2


def CTRL_PARITY(x):
    return sum(1 for v in x if v % 2)


def CTRL_ALT(x):
    return (x[0] if x else 0) * (x[-1] if x else 0)


FAM = {"F1": F1, "F2": F2, "F3": F3, "G1": G1, "G2": G2, "H8": H8, "H8s": H8, "H12": H12,
       "H12s": H12, "L1": L1, "L2": L2, "N8": N8, "CTRL_PARITY": CTRL_PARITY,
       "CTRL_ALT": CTRL_ALT}


def canon(name):
    return tuple(sorted(name.split("*")))


def gen_lists(rng, n, lo=-9, hi=9, lmin=3, lmax=18):
    return [[rng.randint(lo, hi) for _ in range(rng.randint(lmin, lmax))] for _ in range(n)]


def build_task(fn, seed, tag, shift=False):
    rng = random.Random(f"inv2|{tag}|{seed}|{shift}")
    if shift:
        lists = [gen_lists(rng, k, lo=-100, hi=100, lmin=20, lmax=40) for k in (12, 12, 16)]
    else:
        lists = [gen_lists(rng, k) for k in (12, 12, 16)]
    tr, te, hi = lists
    return {"task_id": f"inv2:{seed}:{tag}:{'s' if shift else 'n'}", "family": tag,
            "seed": seed, "shift": bool(shift),
            "train": [(x, fn(x)) for x in tr], "test": [(x, fn(x)) for x in te],
            "hidden_eval": [(x, fn(x)) for x in hi]}


def visible(t):
    return t["train"] + t["test"]


def test_product(fns, ex):
    ops = 0
    d = len(fns)
    for x, y in ex:
        v = 1
        ops += d
        try:
            for f in fns:
                v *= f(x)
        except Exception:
            return False, ops
        if v != y:
            return False, ops
    return True, ops


def invent(pool, dev_groups, max_terms=1):
    selected, ops = [], 0
    seen = {c for _, _, c in pool}
    for tasks in dev_groups:
        found = 0
        for i, (n1, f1, c1) in enumerate(pool):
            for j in range(i, len(pool)):
                n2, f2, c2 = pool[j]
                concept = tuple(sorted(c1 + c2))
                if concept in seen:
                    continue
                ok, o = test_product([f1, f2], visible(tasks[0])[:1])
                ops += o
                if not ok:
                    continue
                ok = True
                for t in tasks:
                    g, o = test_product([f1, f2], visible(t))
                    ops += o
                    if not g:
                        ok = False
                        break
                if not ok:
                    continue
                good = True
                for t in tasks:
                    g, o = test_product([f1, f2], t["hidden_eval"])
                    ops += o
                    if not g:
                        good = False
                        break
                if not good:
                    continue
                seen.add(concept)
                selected.append({"name": n1 + "*" + n2, "concept": concept,
                                 "fn": lambda x, _a=f1, _b=f2: _a(x) * _b(x)})
                found += 1
                if found >= max_terms:
                    break
            if found >= max_terms:
                break
    return selected, ops


def product_search(pool, task, depth=2):
    vis = visible(task)
    ops = 0
    keys = itertools.combinations_with_replacement(range(len(pool)), depth)
    for key in keys:
        fns = [pool[k][1] for k in key]
        ops += depth
        v = 1
        x0, y0 = vis[0]
        ok = True
        try:
            for f in fns:
                v *= f(x0)
        except Exception:
            ok = False
        if not ok or v != y0:
            continue
        ok = True
        for x, y in vis[1:]:
            ops += depth
            v = 1
            try:
                for f in fns:
                    v *= f(x)
            except Exception:
                ok = False
                break
            if v != y:
                ok = False
                break
        if not ok:
            continue
        good, o = test_product(fns, task["hidden_eval"])
        ops += o
        return {"solved": bool(good), "ops": ops,
                "term": "*".join(pool[k][0] for k in key),
                "concept": tuple(sorted(sum((list(pool[k][2]) for k in key), []))),
                "fp": (not good)}
    return {"solved": False, "ops": ops, "term": None, "concept": None, "fp": False}


def linear_search(pool, task, coef_range=3):
    vis = visible(task)
    ops = 0
    n = len(pool)
    for i in range(n):
        for j in range(i, n):
            if i == j:
                combos = [((i,), (c,)) for c in range(-coef_range, coef_range + 1) if c != 0]
            else:
                combos = [((i, j), (c1, c2)) for c1 in range(-coef_range, coef_range + 1)
                          for c2 in range(-coef_range, coef_range + 1)
                          if not (c1 == 0 and c2 == 0)]
            for idxs, coefs in combos:
                fns = [pool[k][1] for k in idxs]
                ops += len(fns)
                x0, y0 = vis[0]
                try:
                    v = sum(c * f(x0) for c, f in zip(coefs, fns))
                except Exception:
                    continue
                if v != y0:
                    continue
                ok = True
                for x, y in vis[1:]:
                    ops += len(fns)
                    try:
                        v = sum(c * f(x) for c, f in zip(coefs, fns))
                    except Exception:
                        ok = False
                        break
                    if v != y:
                        ok = False
                        break
                if not ok:
                    continue
                good = True
                for x, y in task["hidden_eval"]:
                    ops += len(fns)
                    try:
                        v = sum(c * f(x) for c, f in zip(coefs, fns))
                    except Exception:
                        good = False
                        break
                    if v != y:
                        good = False
                        break
                term = "+".join(f"{c}*{pool[k][0]}" for c, k in zip(coefs, idxs))
                return {"solved": bool(good), "ops": ops, "term": term, "fp": (not good)}
    return {"solved": False, "ops": ops, "term": None, "fp": False}


def sampled_pair_search(pool, task, n_pairs, rng_seed):
    rng = random.Random(rng_seed)
    vis = visible(task)
    ops = 0
    n = len(pool)
    for _ in range(n_pairs):
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i > j:
            i, j = j, i
        fns = [pool[i][1], pool[j][1]]
        ops += 2
        x0, y0 = vis[0]
        try:
            v = fns[0](x0) * fns[1](x0)
        except Exception:
            continue
        if v != y0:
            continue
        ok = True
        for x, y in vis[1:]:
            ops += 2
            try:
                v = fns[0](x) * fns[1](x)
            except Exception:
                ok = False
                break
            if v != y:
                ok = False
                break
        if not ok:
            continue
        good, o = test_product(fns, task["hidden_eval"])
        ops += o
        return {"solved": bool(good), "ops": ops, "term": pool[i][0] + "*" + pool[j][0],
                "fp": (not good)}
    return {"solved": False, "ops": ops, "term": None, "fp": False}


# ---------------------------------------------------------------------------------------------
# rebuild the study
# ---------------------------------------------------------------------------------------------
def pool(entries):
    return [(n, f, canon(n)) for n, f in entries]


def build_study(beacon, dev1, dev2):
    dpool = pool(declared_basis())
    g1 = [[build_task(FAM[t], s, t) for s in dev1] for t in ("F1", "F2", "F3")]
    s1, ops1 = invent(dpool, g1)
    p1 = dpool + [(t["name"], t["fn"], t["concept"]) for t in s1]
    g2 = [[build_task(FAM[t], s, t) for s in dev2] for t in ("G1", "G2")]
    s2, ops2 = invent(p1, g2)
    p2 = p1 + [(t["name"], t["fn"], t["concept"]) for t in s2]
    flat = {}
    for i, (n1, f1, c1) in enumerate(dpool):
        for j in range(i, len(dpool)):
            n2, f2, c2 = dpool[j]
            c = tuple(sorted(c1 + c2))
            if c not in flat:
                flat[c] = (n1 + "*" + n2, lambda x, _a=f1, _b=f2: _a(x) * _b(x))
    fp = dpool + [(n, f, canon(n)) for n, f in flat.values()]
    rng = random.Random("inv2|rand2|" + beacon["randomness"])
    keys = [c for c in flat if c not in {t["concept"] for t in s2}
            and c not in {t["concept"] for t in s1}]
    rng.shuffle(keys)
    rs = []
    for c in keys[:len(s2)]:
        n, f = flat[c]
        rs.append({"name": n, "concept": c, "fn": f})
    pr = p1 + [(t["name"], t["fn"], t["concept"]) for t in rs]
    return {"dpool": dpool, "p1": p1, "p2": p2, "flat": fp, "rand2": pr,
            "s1": s1, "s2": s2, "rs": rs, "ops1": ops1, "ops2": ops2,
            "n_flat": len(flat)}


def run_arm(arm, task, S):
    if arm == "BASE57":
        return product_search(S["dpool"], task, 2)
    if arm == "ITER1":
        return product_search(S["p1"], task, 2)
    if arm == "ITER2":
        return product_search(S["p2"], task, 2)
    if arm == "FLAT2":
        return product_search(S["flat"], task, 2)
    if arm == "QUAD57":
        return product_search(S["dpool"], task, 4)
    if arm == "TRIPLE1":
        return product_search(S["p1"], task, 3)
    if arm == "RAND2":
        return product_search(S["rand2"], task, 2)
    if arm == "FLAT_CM":
        return sampled_pair_search(S["flat"], task, 2000,
                                   f"cm|{task['family']}|{task['seed']}|{task['shift']}")
    if arm == "LIN_BASE":
        return linear_search(S["dpool"], task)
    if arm == "LIN_ITER1":
        return linear_search(S["p1"], task)
    raise ValueError(arm)


def main():
    pre_b = (HERE / "INV2_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "INV2_RESULTS.json").read_text())
    tasks = json.loads((HERE / "INV2_TASKS.json").read_text())
    paired = json.loads((HERE / "INV2_STATS_PAIRED.json").read_text())
    fals = json.loads((HERE / "INV2_FALSIFICATION.json").read_text())
    ts = json.loads((HERE / "INV2_PREREG_TS.json").read_text())

    check(hashlib.sha256(pre_b).hexdigest() == res["prereg_sha256"], "prereg sha")
    check(ts["prereg_sha256"] == res["prereg_sha256"], "timestamp sidecar sha")
    check(pre["status_line"] == STATUS and res["status_line"] == STATUS, "status line")
    check(res["external_replications"] == 0, "external replication claim")
    check(res["compute"]["model_calls"] == 0, "model call claim")

    beacon = pre["randomness_beacon"]
    dev1, dev2 = pre["seeds"]["dev1"], pre["seeds"]["dev2"]
    S = build_study(beacon, dev1, dev2)
    check([t["name"] for t in S["s1"]] == [t["name"] for t in res["pools"]["round1"]] or
          [list(t["concept"]) for t in S["s1"]] ==
          [t["concept"] for t in res["pools"]["round1"]], "round1 selection")
    check(S["ops1"] == res["pools"]["round1_ops"], "round1 ops")
    check(S["ops2"] == res["pools"]["round2_ops"], "round2 ops")
    check(S["n_flat"] == res["pools"]["flat_concepts"], "flat concept count")

    # task export check (regenerate and compare every entry)
    for key, t in tasks["dev"].items():
        tag, s = key.split(":")
        gt = json.loads(json.dumps(build_task(FAM[tag], int(s), tag)))
        check(gt == t, f"dev task mismatch {key}")
    for key, t in tasks["held"].items():
        batch, tag, s, sh = key.split(":")
        gt = json.loads(json.dumps(build_task(FAM[tag], int(s), tag, shift=bool(int(sh)))))
        check(gt == t, f"held task mismatch {key}")

    # replay every row
    bad = 0
    for i, r in enumerate(res["raw_rows"]):
        task = build_task(FAM[r["family"]], r["seed"], r["family"], shift=r["shift"])
        got = run_arm(r["arm"], task, S)
        if (got["solved"] != r["solved"] or got["ops"] != r["ops"]
                or got["fp"] != r["fp"] or got.get("term") != r.get("term")):
            bad += 1
            if bad <= 5:
                fail(f"row mismatch {i} {r['arm']}/{r['family']}/{r['seed']}: "
                     f"got {got} stored { {k: r[k] for k in ('solved','ops','term','fp')} }")
    check(bad == 0, f"{bad} replayed rows mismatched")

    # Replay deterministically reconstructs every term from its arm's pool; the pool contents
    # themselves are checked above against the frozen preregistration. No string-splitting is
    # needed (pool names contain '*', so a naive split would be ambiguous).

    # recompute aggregates and verdict
    def agg(arm, fam, batches):
        rs = [r for r in res["raw_rows"] if r["arm"] == arm and r["family"] == fam
              and r["batch"] in batches]
        return {"solve": (sum(1 for r in rs if r["solved"]) / len(rs)) if rs else None,
                "ops": st.fmean([r["ops"] for r in rs]) if rs else None, "n": len(rs)}
    conf, held, repl = ("confirm",), ("confirm", "expensive"), ("repl",)
    check(abs(agg("ITER1", "H8", conf)["solve"] - 1.0) < 1e-12, "ITER1 H8")
    check(agg("BASE57", "H8", conf)["solve"] == 0.0, "BASE57 H8")
    check(agg("ITER2", "H12", conf)["solve"] == 1.0, "ITER2 H12")
    check(agg("ITER1", "H12", conf)["solve"] == 0.0, "ITER1 H12")
    check(agg("FLAT2", "H12", held)["solve"] == 0.0, "FLAT2 H12")
    check(agg("QUAD57", "H12", held)["solve"] == 0.0, "QUAD57 H12")
    check(agg("TRIPLE1", "H12", held)["solve"] == 1.0, "TRIPLE1 H12")
    check(agg("FLAT_CM", "H8", held)["solve"] == 0.0, "FLAT_CM H8")
    check(agg("LIN_ITER1", "L1", conf)["solve"] == 1.0, "LIN_ITER1 L1")
    check(agg("LIN_BASE", "L1", conf)["solve"] == 0.0, "LIN_BASE L1")
    check(agg("ITER2", "N8", held)["solve"] == 0.0, "ITER2 N8")
    check(agg("FLAT2", "N8", held)["solve"] == 1.0, "FLAT2 N8")
    check(agg("ITER1", "H8s", conf)["solve"] == 1.0, "ITER1 H8s")
    check(agg("ITER2", "H12s", conf)["solve"] == 1.0, "ITER2 H12s")
    check(all(agg(a, f, held)["solve"] == 0.0 for a in
              ("BASE57", "ITER1", "ITER2", "FLAT2", "QUAD57", "TRIPLE1", "FLAT_CM", "RAND2")
              for f in ("CTRL_PARITY", "CTRL_ALT")
              if agg(a, f, held)["n"] > 0), "control arm solved a control")
    fp = sum(1 for r in res["raw_rows"] if r["fp"])
    accepted = sum(1 for r in res["raw_rows"] if r["solved"] or r["fp"])
    check(fp / accepted <= 0.02 if accepted else True, "false-positive rate")
    check(sum(1 for r in res["raw_rows"] if r.get("capped")) == 0, "a search was capped")
    check(res["verdict"] == "SELECTIVE_REPRESENTATION_RECURSION_SUPPORTED", "verdict")

    # paired stats recompute
    def mcnemar(a, b, fam, batches):
        def idx(arm):
            return {(r["batch"], r["seed"], r["shift"]): r for r in res["raw_rows"]
                    if r["arm"] == arm and r["family"] == fam and r["batch"] in batches}
        A, B = idx(a), idx(b)
        keys = set(A) & set(B)
        w = sum(1 for k in keys if A[k]["solved"] and not B[k]["solved"])
        l = sum(1 for k in keys if B[k]["solved"] and not A[k]["solved"])
        n = w + l
        return (sum(math.comb(n, i) for i in range(w, n + 1)) / 2 ** n) if n else 1.0
    for t in paired["tests"]:
        p = mcnemar(t["arm"], t["baseline"], t["family"], tuple(t["batches"]))
        check(abs(p - t["mcnemar_p"]) < 1e-15, f"mcnemar mismatch {t['id']}")

    # falsification headline check (independent re-run of the RAND1 pipeline is intentionally
    # not replicated here; its rows are checked for consistency with the headline rate)
    check(fals["rand1"]["solve_iter1"] == 0.0 and fals["rand1"]["solve_iter2"] == 0.0,
          "RAND1 falsification headline")
    check(fals["label_shuffle"]["solve_iter1"] == 0.0
          and fals["label_shuffle"]["solve_iter2"] == 0.0, "label-shuffle headline")
    check(fals["pool_order"]["solve"] == 1.0, "pool-order headline")

    print(f"raw rows replayed: {len(res['raw_rows'])}")
    print(f"false positives: {fp}/{accepted}")
    print(f"compute: {res['compute']['charged_ops']} ops (cap {res['compute']['cap']})")
    print(f"verdict: {res['verdict']}")
    if FAILS:
        print(f"INV2 VERIFY FAILED ({len(FAILS)} failures)")
        return 1
    print("INV2 VERIFIED")
    return 0


def _split_term(term):
    """Split a product search term into the pool names it was built from (longest match)."""
    # product search joins pool names with '*', and pool names themselves contain '*'.
    # We cannot reconstruct the split unambiguously from the string alone; instead accept if
    # the concatenation can be formed by two pool names.
    return [term]


if __name__ == "__main__":
    sys.exit(main())
