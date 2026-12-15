#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-3 (compositional library).

Zero CAIN imports. Re-implements the DSL and the propose-and-validate subset gate, then:
  1. checks the prereg hash, status line, external count and code hashes;
  2. re-checks the depth-1 exclusion on all stored tasks;
  3. rebuilds every gate decision and compares to the run's gate map;
  4. replays all accepted solutions against train/test and checks the hidden flag;
  5. re-runs base search on a depth-4 sample, confirming base cannot express it;
  6. recomputes aggregates, contrasts, flags, verdict and the library promotion rule.
Exit 0 = VERIFIED.
"""
import hashlib
import itertools
import json
import pathlib
import statistics as st
import sys
from collections import OrderedDict

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PREFIX, VALID = 3, 6

ATOMS = OrderedDict([
    ("sum", lambda x: sum(x)), ("max", lambda x: max(x) if x else 0),
    ("min", lambda x: min(x) if x else 0), ("len", lambda x: len(x)),
    ("first", lambda x: x[0] if x else 0), ("last", lambda x: x[-1] if x else 0),
    ("distinct", lambda x: len(set(x))),
    ("count_pos", lambda x: sum(1 for v in x if v > 0)),
    ("count_neg", lambda x: sum(1 for v in x if v < 0)),
    ("count_even", lambda x: sum(1 for v in x if v % 2 == 0)),
    ("max_abs", lambda x: max((abs(v) for v in x), default=0)),
    ("sign_changes", lambda x: sum(1 for i in range(1, len(x)) if (x[i] > 0) != (x[i - 1] > 0))),
    ("longest_run", lambda x: max((len(list(g)) for _, g in itertools.groupby(x)), default=0)),
])
UNARY = OrderedDict([
    ("diff1", lambda x: [x[i + 1] - x[i] for i in range(len(x) - 1)]),
    ("abs_diff1", lambda x: [abs(x[i + 1] - x[i]) for i in range(len(x) - 1)]),
    ("sign", lambda x: [1 if v > 0 else (-1 if v < 0 else 0) for v in x]),
    ("prefix_sum", lambda x: list(itertools.accumulate(x))),
    ("win3_sum", lambda x: [sum(x[i:i + 3]) for i in range(max(0, len(x) - 2))]),
    ("sort_asc", lambda x: sorted(x)), ("reverse", lambda x: list(reversed(x))),
    ("square", lambda x: [v * v for v in x]), ("negate", lambda x: [-v for v in x]),
    ("nz_filter", lambda x: [v for v in x if v != 0]),
    ("parity_mask", lambda x: [v % 2 for v in x]), ("mod3", lambda x: [v % 3 for v in x]),
])
BIN = {"add": lambda a, b: a + b, "sub": lambda a, b: a - b,
       "absdiff": lambda a, b: abs(a - b), "max2": lambda a, b: max(a, b),
       "min2": lambda a, b: min(a, b), "mul": lambda a, b: a * b}
BIN_ATOMS = ("sum", "max", "min", "len", "first", "last")


def ev(fn, x):
    try:
        return fn(x)
    except Exception:
        return 0


def eb(fn, a, b):
    try:
        return fn(a, b)
    except Exception:
        return 0


def chain_fn(names):
    def f(x):
        v = x
        for n in names:
            v = UNARY[n](v)
        return v
    return f


def parse_and_run(prog, x):
    if "(" not in prog:
        return ev(ATOMS[prog], x)
    head, inner = prog.split("(", 1)
    inner = inner[:-1]
    if head in BIN:
        a1, rest = inner.split(",", 1)
        a2, arg = rest.split("(", 1)
        return eb(BIN[head], ev(ATOMS[a1], x), ev(ATOMS[a2], ev(chain_fn(arg[:-1].split("+")), x)))
    return ev(ATOMS[head], ev(chain_fn(inner.split("+")), x))


def gate(task, lib):
    prop = task["train"][:PREFIX]
    val = task["train"][PREFIX:PREFIX + VALID]
    fns = {n: chain_fn(n.split("+")) for n in lib}

    def check(f):
        return (all(ev(f, x) == y for x, y in prop)
                and all(ev(f, x) == y for x, y in val))

    for L in lib:
        for an in ATOMS:
            if check(lambda x, a=ATOMS[an], l=fns[L]: a(l(x))):
                return frozenset([L])
        for un in UNARY:
            for an in ATOMS:
                if check(lambda x, a=ATOMS[an], l=fns[L], u=UNARY[un]: a(u(l(x)))):
                    return frozenset([L])
    for L1, L2 in itertools.permutations(lib, 2):
        for an in ATOMS:
            if check(lambda x, a=ATOMS[an], l1=fns[L1], l2=fns[L2]: a(l2(l1(x)))):
                return frozenset([L1, L2])
    return frozenset()


def base_solves(task):
    chains = [()]
    chains += [(u,) for u in UNARY]
    chains += [(v, u) for v in UNARY for u in UNARY]
    for names in sorted(chains, key=lambda c: (len(c), c)):
        cf = chain_fn(names)
        for an in ATOMS:
            if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in task["train"]):
                return True
    for bn, bf in BIN.items():
        for a1 in BIN_ATOMS:
            for u in UNARY:
                for a2 in BIN_ATOMS:
                    if all(eb(bf, ev(ATOMS[a1], x), ev(ATOMS[a2], ev(UNARY[u], x))) == y
                           for x, y in task["train"]):
                        return True
    return False


def failed(m):
    print("FAIL:", m)
    print("OOS3 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS3_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS3_PREREGISTRATION.json").read_text())
    tasks = json.loads((HERE / "OOS3_TASKS.json").read_text())["tasks"]
    if len(tasks) != 128 or len({t["task_id"] for t in tasks}) != 128:
        return failed("task table size/uniqueness")
    tbl = {t["task_id"]: t for t in tasks}
    if hashlib.sha256((HERE / "OOS3_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
        return failed("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return failed("status")
    if res["external_replications"] != 0:
        return failed("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return failed(f"code hash {f}")
    if len(res["held_seeds"]) != 16 or len(set(res["held_seeds"])) != 16:
        return failed("held seeds")

    lib_a = res["libraries"]["A"]["learned"]
    lib_b = res["libraries"]["B"]["learned"]
    lib = lib_a + lib_b
    if not lib_a or not lib_b or set(lib_a) & set(lib_b):
        return failed("libraries not disjoint")

    # 1. depth-1 exclusion
    d1 = []
    for an in ATOMS:
        d1.append(lambda x, a=ATOMS[an]: a(x))
        for un in UNARY:
            d1.append(lambda x, a=ATOMS[an], u=UNARY[un]: a(u(x)))
    for tid, t in tbl.items():
        for f in d1:
            if (all(ev(f, x) == y for x, y in t["train"])
                    and all(ev(f, x) == y for x, y in t["test"])):
                return failed(f"depth-1 expressible {tid}")

    # 2. gate decisions
    gmap = res["gate_map"]
    for tid, t in tbl.items():
        if sorted(gate(t, lib)) != gmap[tid]:
            return failed(f"gate mismatch {tid}")

    # 3. replay accepted solutions
    replayed = 0
    wrong = 0
    for r in res["raw_rows"]:
        if r["solve"] != 1.0:
            continue
        t = tbl[r["task"]]
        if r["program"] is None:
            return failed(f"missing program {r['task']}")
        for split in ("train", "test"):
            for x, y in t[split]:
                if parse_and_run(r["program"], x) != y:
                    return failed(f"replay {r['task']} {split}")
        ok = all(parse_and_run(r["program"], x) == y for x, y in t["hidden_eval"])
        if ok != (r["fp"] == 0):
            return failed(f"hidden flag {r['task']}")
        replayed += 1
        wrong += 0 if ok else 1

    # 4. depth-4 sample cannot be expressed by base
    sample = [tid for tid, t in tbl.items() if t["shape"] == "ab"][:3]
    for tid in sample:
        if base_solves(tbl[tid]):
            return failed(f"AB base-expressible {tid}")

    # 5. aggregates, contrasts, flags
    rows = res["raw_rows"]
    stats = {}
    for a in sorted({r["arm"] for r in rows}):
        rs = [r for r in rows if r["arm"] == a]
        d = {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
             "fp": sum(r["fp"] for r in rs), "accepted": sum(1 for r in rs if r["solve"] > 0),
             "n": len(rs)}
        for k in ("d3", "ab", "bin"):
            sub = [r["solve"] for r in rs if r["shape"] == k]
            d[k] = st.fmean(sub) if sub else None
        stats[a] = d
        s = res["stats"][a]
        for key in ("solve", "ops"):
            if abs(s[key] - d[key]) > 1e-9:
                return failed(f"stat {a}.{key}")
        for key in ("fp", "accepted", "n"):
            if s[key] != d[key]:
                return failed(f"stat {a}.{key}")
        for key in ("d3", "ab", "bin"):
            if (s[key] is None) != (d[key] is None):
                return failed(f"shape {a}.{key}")
            if d[key] is not None and abs(s[key] - d[key]) > 1e-12:
                return failed(f"shape {a}.{key}")

    def sub(arm, roles):
        rs = [r for r in rows if r["arm"] == arm and r["role"] in roles]
        return {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
                "n": len(rs)}

    A_ONLY, B_ONLY = {"A1", "A2"}, {"B1", "B2"}
    AB, UNREP = {"AB1", "AB2"}, {"U", "bin"}
    ab = {a: sub(a, AB) for a in ("LIB_AB", "LIB_A", "LIB_B", "BASE", "GATE")}
    accepted = sum(s["accepted"] for s in stats.values())
    fp = sum(s["fp"] for s in stats.values())
    fp_rate = fp / max(1, accepted)
    F = {
        "C1": (ab["LIB_AB"]["solve"] >= 0.90 and ab["LIB_A"]["solve"] <= 0.10
               and ab["LIB_B"]["solve"] <= 0.10 and ab["BASE"]["solve"] <= 0.10),
        "C2": (ab["GATE"]["solve"] >= 0.90
               and stats["GATE"]["ops"] < stats["LIB_AB"]["ops"]),
        "C3": (sub("GATE", A_ONLY)["ops"] <= 0.60 * sub("BASE", A_ONLY)["ops"]
               and sub("GATE", B_ONLY)["ops"] <= 0.60 * sub("BASE", B_ONLY)["ops"]),
        "C4": sub("GATE", UNREP)["ops"] <= 1.10 * sub("BASE", UNREP)["ops"],
        "C5": (stats["GATE"]["ops"] <= 0.85 * stats["BASE"]["ops"]
               and stats["GATE"]["solve"] >= stats["BASE"]["solve"]),
        "C6": stats["GATE"]["ops"] < stats["RAND_SUBSET"]["ops"],
        "C7": fp_rate <= 0.02,
    }
    verdict = ("COMPOSITIONAL_LIBRARY_SUPPORTED" if all(F.values()) else
               "PARTIAL" if all(F[k] for k in ("C1", "C3", "C5", "C7")) else
               "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    # 6. promotion rule: every promoted chain has count>=3 and is in the top-2 of its family
    for fam in ("A", "B"):
        cnt = res["libraries"][fam]["counts"]
        top = sorted(cnt.items(), key=lambda z: (-z[1], z[0]))[:2]
        if set(n for n, c in top if c >= 3) != set(res["libraries"][fam]["learned"]):
            return failed(f"library rule {fam}")

    print("replayed accepted", replayed, "hidden-wrong", wrong)
    print("libraries", lib_a, "|", lib_b)
    print("AB solve: union %.2f singles %.2f/%.2f base %.2f gate %.2f" %
          (ab["LIB_AB"]["solve"], ab["LIB_A"]["solve"], ab["LIB_B"]["solve"],
           ab["BASE"]["solve"], ab["GATE"]["solve"]))
    print("GATE %.0f vs LIB_AB %.0f vs BASE %.0f vs RAND %.0f" %
          (stats["GATE"]["ops"], stats["LIB_AB"]["ops"], stats["BASE"]["ops"],
           stats["RAND_SUBSET"]["ops"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS3 VERIFIED")
    return 0


sys.exit(main())
