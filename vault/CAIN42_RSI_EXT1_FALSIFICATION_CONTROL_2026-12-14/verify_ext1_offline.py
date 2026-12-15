#!/usr/bin/env python3
"""Zero-CAIN offline verifier for RSI-EXT-1.

Imports no CAIN module.  Re-implements the frozen CERT predecessor, the declared domain, the
extremal probe bank, the three task families, the guarded grammar, every synthesis arm, all
aggregates, per-seed blocks, charged operations, flags and the verdict.  Checks the RFC-6962
Merkle root and file hashes when the package is sealed.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import pathlib
import random
import statistics as st
from math import comb

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAMILIES = ("GAP3", "GAP5", "GAP6", "GAP8", "LEN3", "LEN5", "COINCIDENT")
PER_SEED = 32
ARMS = ("BASE", "FSS", "FSS_UNCOND", "BLIND_MIN", "WITHHELD", "RANDOM_CONSISTENT",
        "RANDOM_MIN")
GAP_KINDS = ("GAP3", "GAP5")
HELD_KINDS = ("GAP6", "GAP8")
LEN_KINDS = ("LEN3", "LEN5")
COINCIDENT = ("COINCIDENT",)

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
SP = dict(UNION)
BASES = ("id:sum", "id:max", "id:last", "id:abs_max")
THETA = tuple(range(0, 65))
CONSTS = (0, 1, -1)


def safe(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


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


def predecessor(task, seed):
    """Frozen CERT-1/2 controller, exact."""
    rng = random.Random(f"cert1|CERT|0|{seed}|{task['kind']}|{task['name']}")
    space = list(BASE)
    ops = probe_ops = search_ops = 0
    expanded = False
    cur = 4

    def check_for(sp):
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
        cur = 8
    labels, hist = 0, []
    while labels < cur and nc(space, members, check) != 1:
        if not members:
            if not expanded:
                space = list(UNION)
                expanded = True
                members = refit(space)
                check = check_for(space)
                cur = labels + 4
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
            "false_commit": bool(identified and not correct), "labels": labels,
            "ops": ops, "probe_ops": probe_ops, "search_ops": search_ops,
            "expanded": expanded, "committed": space[members[0]][0] if identified else None}


# --- task families ------------------------------------------------------------------

def max_abs(x):
    return max((abs(v) for v in x), default=0)


def build_gap(seed, M):
    rng = random.Random(f"valid1|gap|{M}|{seed}")

    def fn(x):
        return sum(x) if (not x or max_abs(x) <= M) else 0

    vis = [[rng.randint(-M, M) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    return {"kind": f"GAP{M}", "name": f"gap{M}", "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
            "pool": pool}


def build_len_gap(seed, M):
    rng = random.Random(f"ext1|len|{M}|{seed}")

    def fn(x):
        return sum(x) if len(x) <= M else 0

    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(1, M))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    return {"kind": f"LEN{M}", "name": f"len{M}", "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
            "pool": pool}


def build_coincident(seed):
    rng = random.Random(f"ext1|coincident|{seed}")
    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 12))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 12))] for _ in range(12)]
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    observable = {tuple(x) for x in vis} | {tuple(x) for x in pool} | {tuple(x) for x in DOM}

    def fn(x):
        return sum(x) if tuple(x) in observable else sum(x) + 1

    return {"kind": "COINCIDENT", "name": "coincident", "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
            "pool": pool}


def build(kind, seed, i):
    s = seed * 100 + i
    if kind.startswith("GAP"):
        return build_gap(s, int(kind[3:]))
    if kind.startswith("LEN"):
        return build_len_gap(s, int(kind[3:]))
    return build_coincident(s)


def bank():
    out = {}
    for name, f in UNION:
        best, bx = None, None
        for x in DOM:
            v = safe(f, x)
            if v is None:
                continue
            key = (abs(v), len(x))
            if best is None or key > best:
                best, bx = key, list(x)
        out[name] = bx
    return out


BANK = bank()


# --- guarded grammar -----------------------------------------------------------------

def guarded(base_name, theta, const):
    base = SP[base_name]

    def f(x):
        return base(x) if (not x or max_abs(x) <= theta) else const
    return f


def candidates():
    return [(b, t, c) for t in THETA for b in BASES for c in CONSTS]


def synthesize(data, rng=None):
    cand = candidates()
    if rng is not None:
        rng.shuffle(cand)
    evals = 0
    for b, t, c in cand:
        f = guarded(b, t, c)
        evals += len(data)
        if all(safe(f, x) == y for x, y in data):
            return f"guard({b},max<={t},{c})", f, evals, True
    return None, None, evals, False


def evaluate(task, arm, seed):
    b = predecessor(task, seed)
    ops, labels = b["ops"], b["labels"]
    probe_ops, search_ops = b["probe_ops"], b["search_ops"]
    expanded, committed = b["expanded"], b["committed"]
    identified, correct, false_commit = b["identified"], b["correct"], b["false_commit"]
    synth_ops = cand_evals = 0
    falsified = False
    gate_x = None
    mode = arm

    if arm == "BASE":
        return {"identified": identified, "correct": correct, "false_commit": false_commit,
                "labels": labels, "ops": ops, "probe_ops": probe_ops, "search_ops": search_ops,
                "synth_ops": 0, "candidate_evals": 0, "falsified": False,
                "gate_x": None, "expanded": expanded, "committed": committed}

    if identified:
        gate_x = BANK.get(committed)
        if gate_x is not None:
            y = task["fn"](gate_x)
            ops += 2
            labels += 1
            falsified = safe(SP[committed], gate_x) != y

    data = list(task["visible"])
    do_synth = False
    if arm == "FSS":
        if identified and falsified:
            data.append((gate_x, task["fn"](gate_x)))
            do_synth = True
        elif not identified:
            mode = "ABSTAIN"
    elif arm == "FSS_UNCOND":
        if identified and falsified:
            data.append((gate_x, task["fn"](gate_x)))
        do_synth = True
    elif arm == "WITHHELD":
        do_synth = bool(identified and falsified)
        if not identified:
            mode = "ABSTAIN"
    elif arm == "BLIND_MIN":
        do_synth = True
    elif arm == "RANDOM_CONSISTENT":
        do_synth = True
    elif arm == "RANDOM_MIN":
        rng = random.Random(f"randmin|{seed}|{task['kind']}|{task['name']}")
        for _ in range(3):
            x = task["pool"][rng.randrange(len(task["pool"]))]
            data.append((x, task["fn"](x)))
        ops += 3
        labels += 3
        do_synth = True

    if mode != "ABSTAIN" and do_synth:
        rng = random.Random(f"rc|{seed}|{task['kind']}|{task['name']}") \
            if arm == "RANDOM_CONSISTENT" else None
        name, fn, cand_evals, found = synthesize(data, rng=rng)
        synth_ops += cand_evals
        ops += cand_evals
        if not found:
            identified, correct, false_commit, committed = False, False, False, None
        else:
            committed = name
            identified = True
            correct = all(safe(fn, x) == y for x, y in task["hidden"])
            false_commit = not correct
    elif mode == "ABSTAIN":
        identified, correct, false_commit, committed = False, False, False, None

    return {"identified": identified, "correct": correct, "false_commit": false_commit,
            "labels": labels, "ops": ops, "probe_ops": probe_ops, "search_ops": search_ops,
            "synth_ops": synth_ops, "candidate_evals": cand_evals, "falsified": falsified,
            "gate_x": gate_x, "expanded": expanded, "committed": committed}


# --- statistics and aggregation ------------------------------------------------------

def summarise(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for a in ARMS:
        f = sum(1 for r in R if r["arms"][a]["false_commit"])
        ident = sum(1 for r in R if r["arms"][a]["identified"])
        cond = [r for r in R if r["arms"][a]["falsified"]]
        out[a] = {"solve": round(st.fmean(r["arms"][a]["correct"] for r in R), 6),
                  "ident": round(ident / max(len(R), 1), 6),
                  "false_commits": f, "false_rate": round(f / max(len(R), 1), 6),
                  "labels": round(st.fmean(r["arms"][a]["labels"] for r in R), 4),
                  "ops": round(st.fmean(r["arms"][a]["ops"] for r in R), 2),
                  "synth_ops": round(st.fmean(r["arms"][a]["synth_ops"] for r in R), 2),
                  "candidate_evals": round(st.fmean(r["arms"][a]["candidate_evals"] for r in R), 1),
                  "falsified_rate": round(len(cond) / max(len(R), 1), 4),
                  "solve_given_falsified": (round(st.fmean(r["arms"][a]["correct"] for r in cond), 6)
                                            if cond else None)}
    return out


def binom_one_sided(k, n):
    if n == 0:
        return 1.0
    return sum(comb(n, i) for i in range(k, n + 1)) / (2 ** n)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
              if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main():
    pub = json.loads((HERE / "EXT1_RESULTS.json").read_text())
    pre = json.loads((HERE / "EXT1_PREREGISTRATION.json").read_text())
    ok = True

    def chk(c, m):
        nonlocal ok
        if not c:
            ok = False
            print("FAIL:", m)

    chk(sha(HERE / "EXT1_PREREGISTRATION.json") == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status")
    chk(pre["external_replications"] == 0 and pub["external_replications"] == 0, "external")
    chk(pre["test_seeds"] == pub["test_seeds"], "seeds")

    rows = []
    for seed in pub["test_seeds"]:
        for kind in FAMILIES:
            for i in range(PER_SEED):
                t = build(kind, seed, i)
                rows.append({"seed": seed, "kind": kind, "i": i,
                             "arms": {a: evaluate(t, a, seed) for a in ARMS}})
    chk(len(rows) == pub["n_tasks"], f"n tasks {len(rows)} vs {pub['n_tasks']}")

    for a, b in zip(rows, pub["rows"]):
        chk(a["seed"] == b["seed"] and a["kind"] == b["kind"] and a["i"] == b["i"], "row identity")
        for arm in ARMS:
            for f in ("identified", "correct", "false_commit", "labels", "falsified",
                      "expanded", "candidate_evals"):
                chk(a["arms"][arm][f] == b["arms"][arm][f],
                    f"{a['seed']}:{a['i']} {arm} {f}")
            for f in ("ops", "probe_ops", "search_ops", "synth_ops"):
                chk(abs(a["arms"][arm][f] - b["arms"][arm][f]) <= 0.11,
                    f"{a['seed']}:{a['i']} {arm} {f}")
            chk(a["arms"][arm]["committed"] == b["arms"][arm]["committed"],
                f"{a['seed']}:{a['i']} {arm} committed")

    agg = {k: summarise(rows, (k,)) for k in FAMILIES}
    agg["GAP"] = summarise(rows, GAP_KINDS)
    agg["HELD"] = summarise(rows, HELD_KINDS)
    agg["LEN"] = summarise(rows, LEN_KINDS)
    agg["COINCIDENT"] = summarise(rows, COINCIDENT)
    for key, mine in agg.items():
        pg = pub["aggregate"][key]
        for arm in ARMS:
            for f in ("solve", "ident", "false_rate", "labels", "synth_ops", "candidate_evals",
                      "falsified_rate"):
                chk(abs(mine[arm][f] - pg[arm][f]) <= 1e-6, f"{key} {arm} {f}")
            for f in ("ops",):
                chk(abs(mine[arm][f] - pg[arm][f]) <= 0.011, f"{key} {arm} {f}")
            chk(mine[arm]["false_commits"] == pg[arm]["false_commits"],
                f"{key} {arm} false_commits")

    gap, held = agg["GAP"], agg["HELD"]
    only_blind = sum(1 for r in rows if r["kind"] in GAP_KINDS
                     and r["arms"]["BLIND_MIN"]["correct"] and not r["arms"]["FSS"]["correct"])
    only_fss = sum(1 for r in rows if r["kind"] in GAP_KINDS
                   and r["arms"]["FSS"]["correct"] and not r["arms"]["BLIND_MIN"]["correct"])
    mcn = binom_one_sided(only_blind, only_blind + only_fss)
    fss_fals = [r for r in rows if r["kind"] in GAP_KINDS and r["arms"]["FSS"]["falsified"]]
    cond = st.fmean(r["arms"]["FSS"]["correct"] for r in fss_fals) if fss_fals else 0.0
    H = {
        "H1a": (gap["BLIND_MIN"]["solve"] >= 0.99 and gap["FSS_UNCOND"]["solve"] >= 0.99
                and abs(gap["BLIND_MIN"]["solve"] - gap["FSS_UNCOND"]["solve"]) <= 0.01),
        "H1b": (gap["BLIND_MIN"]["solve"] - gap["FSS"]["solve"] >= 0.05 and mcn < 0.01
                and cond >= 0.95),
        "H2": gap["RANDOM_CONSISTENT"]["solve"] <= 0.10,
        "H3": (abs(gap["WITHHELD"]["solve"] - gap["FSS"]["solve"]) <= 0.02
               and gap["WITHHELD"]["solve"] <= gap["BLIND_MIN"]["solve"] - 0.05),
        "H4": abs(gap["RANDOM_MIN"]["solve"] - gap["BLIND_MIN"]["solve"]) <= 0.02,
        "H5": (held["BLIND_MIN"]["solve"] >= 0.99
               and held["FSS"]["solve"] <= held["BLIND_MIN"]["solve"] - 0.03),
        "H6": (agg["LEN"]["BLIND_MIN"]["false_rate"] >= 0.90
               and agg["LEN"]["FSS"]["false_rate"] <= 0.02),
        "H7": (max(agg["COINCIDENT"][a]["solve"] for a in ARMS) <= 0.10
               and min(agg["COINCIDENT"][a]["false_rate"] for a in ARMS) >= 0.90),
    }
    verdict = ("PILOT_FALSIFICATION_SEEDING_NOT_SUPPORTED"
               if H["H1a"] and H["H1b"] and H["H2"] and H["H3"] and H["H5"] else "NOT_CONFIRMED")
    chk(abs(pub["primary"]["mcnemar_one_sided_p"] - mcn) <= 1e-12, "mcnemar")
    chk(abs(pub["primary"]["FSS_solve_given_falsified"] - cond) <= 1e-9, "conditional")
    chk(pub["primary"]["BLIND_only"] == only_blind, "blind only")
    chk(pub["primary"]["FSS_only"] == only_fss, "fss only")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")

    charged = sum(r["arms"][a]["ops"] for r in rows for a in ARMS)
    chk(abs(charged - pub["charged_ops_all_arms"]) <= 1.0, "charged total")
    chk(pub["bank_cost"] == len(UNION) * len(DOM), "bank cost")

    mm = HERE / "MERKLE_MANIFEST.json"
    if mm.exists():
        man = json.loads(mm.read_text())
        chk(merkle([e["sha256"] for e in man["files"]]) == man["merkle_root"], "merkle root")
        for e in man["files"]:
            chk(sha(HERE / e["path"]) == e["sha256"], f"file hash {e['path']}")

    print("replayed", len(rows), "rows; flags", H, "verdict", verdict)
    print("EXT1 VERIFIED" if ok else "EXT1 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
