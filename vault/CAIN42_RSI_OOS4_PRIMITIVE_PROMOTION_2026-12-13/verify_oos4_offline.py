#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-4 (primitives from primitives).

Zero CAIN imports. Re-implements the DSL and the 13-of-14 propose-and-validate gate, then:
  1. checks prereg hash, status, external count and code hashes;
  2. checks the task table (176 unique ids) and depth-1 exclusion;
  3. rebuilds the gate subset for every GATE row and compares;
  4. replays every accepted solution against train/test and checks the hidden flag;
  5. re-runs union search on a C-task sample, confirming the composite is necessary;
  6. recomputes aggregates, contrasts, flags, verdict and the promotion rule.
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
PREFIX, VALID = 3, 10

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


def search(task, unary, chains_max=2):
    train = task["train"]
    chains = [()]
    chains += [(u,) for u in unary]
    if chains_max >= 2:
        chains += [(v, u) for v in unary for u in unary]
    for names in sorted(chains, key=lambda c: (len(c), c)):
        cf = chain_fn(names)
        for an in ATOMS:
            if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in train):
                return True
    for bn, bf in BIN.items():
        for a1 in BIN_ATOMS:
            for u in unary:
                for a2 in BIN_ATOMS:
                    if all(eb(bf, ev(ATOMS[a1], x), ev(ATOMS[a2], ev(unary[u], x))) == y
                           for x, y in train):
                        return True
    return False


def failed(m):
    print("FAIL:", m)
    print("OOS4 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS4_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS4_PREREGISTRATION.json").read_text())
    tasks = json.loads((HERE / "OOS4_TASKS.json").read_text())["tasks"]
    if hashlib.sha256((HERE / "OOS4_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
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
    if len(tasks) != 176 or len({t["task_id"] for t in tasks}) != 176:
        return failed("task table")
    tbl = {t["task_id"]: t for t in tasks}

    lib_a = res["libraries"]["A"]
    lib_b = res["libraries"]["B"]
    comps = res["libraries"]["composites"]
    if len(comps) != 2 or set(lib_a) & set(lib_b):
        return failed("libraries")
    cnt = res["libraries"]["counts"]
    if set(comps) != set(n for n, c in sorted(cnt.items(), key=lambda z: (-z[1], z[0]))[:2]):
        return failed("promotion rule")
    lib = lib_a + lib_b + comps

    # depth-1 exclusion
    d1 = [lambda x, a=ATOMS[an]: a(x) for an in ATOMS]
    for an in ATOMS:
        for un in UNARY:
            d1.append(lambda x, a=ATOMS[an], u=UNARY[un]: a(u(x)))
    for tid, t in tbl.items():
        for f in d1:
            if (all(ev(f, x) == y for x, y in t["train"])
                    and all(ev(f, x) == y for x, y in t["test"])):
                return failed(f"depth-1 expressible {tid}")

    # gate replay
    for r in res["raw_rows"]:
        if r["arm"] in ("GATE_AB", "GATE_C"):
            libx = lib_a + lib_b if r["arm"] == "GATE_AB" else lib
            if sorted(gate(tbl[r["task"]], libx)) != (r["subset"] or []):
                return failed(f"gate {r['task']} {r['arm']}")

    # solution replay
    replayed = wrong = 0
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

    # C-task sample: union (A+B) cannot solve
    c_sample = [tid for tid, t in tbl.items() if t["role"] in ("C1D5", "C2D5", "CC")][:2]
    for tid in c_sample:
        uni = {n: chain_fn(n.split("+")) for n in lib_a + lib_b}
        if search(tbl[tid], uni, chains_max=2):
            return failed(f"C task union-expressible {tid}")

    # aggregates
    rows = res["raw_rows"]
    stats = {}
    for a in sorted({r["arm"] for r in rows}):
        rs = [r for r in rows if r["arm"] == a]
        d = {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
             "fp": sum(r["fp"] for r in rs), "accepted": sum(1 for r in rs if r["solve"] > 0),
             "n": len(rs)}
        for k in ("c", "ab", "bin"):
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
        for key in ("c", "ab", "bin"):
            if (s[key] is None) != (d[key] is None):
                return failed(f"shape {a}.{key}")
            if d[key] is not None and abs(s[key] - d[key]) > 1e-12:
                return failed(f"shape {a}.{key}")

    def sub(arm, roles):
        rs = [r for r in rows if r["arm"] == arm and r["role"] in roles]
        return {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
                "n": len(rs)}

    C5, CC, PLAIN = {"C1D5", "C2D5"}, {"CC"}, {"A1", "A2", "B1", "B2", "AB1", "AB2"}
    accepted = sum(s["accepted"] for s in stats.values())
    fp = sum(s["fp"] for s in stats.values())
    fp_rate = fp / max(1, accepted)
    F = {
        "P1": (sub("LIB_C", C5)["solve"] >= 0.90 and sub("LIB_AB", C5)["solve"] <= 0.10
               and sub("BASE", C5)["solve"] <= 0.10),
        "P2": (sub("LIB_C", CC)["solve"] >= 0.90 and sub("LIB_AB", CC)["solve"] <= 0.10
               and sub("BASE", CC)["solve"] <= 0.10),
        "P3": sub("GATE_C", C5)["solve"] >= 0.90 and sub("GATE_C", CC)["solve"] >= 0.90,
        "P4": (stats["GATE_C"]["ops"] <= 0.75 * stats["BASE"]["ops"]
               and stats["GATE_C"]["solve"] >= stats["BASE"]["solve"]),
        "P5": (sub("GATE_C", PLAIN)["ops"] <= 1.10 * sub("GATE_AB", PLAIN)["ops"]
               and sub("GATE_C", PLAIN)["solve"] >= sub("GATE_AB", PLAIN)["solve"]),
        "P6": st.fmean(1.0 if any(c in (r["subset"] or []) for c in comps) else 0.0
                       for r in rows if r["arm"] == "GATE_C"
                       and r["role"] in ("C1D5", "C2D5", "CC")) >= 0.90,
        "P7": fp_rate <= 0.02,
    }
    verdict = ("PRIMITIVES_FROM_PRIMITIVES_SUPPORTED" if all(F.values()) else
               "PARTIAL" if all(F[k] for k in ("P1", "P2", "P4", "P7")) else
               "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    print("replayed accepted", replayed, "hidden-wrong", wrong)
    print("libraries", lib_a, "|", lib_b, "| composites", comps)
    print("C5 solve: LIB_C %.2f LIB_AB %.2f BASE %.2f GATE_C %.2f" %
          (sub("LIB_C", C5)["solve"], sub("LIB_AB", C5)["solve"],
           sub("BASE", C5)["solve"], sub("GATE_C", C5)["solve"]))
    print("CC solve: LIB_C %.2f LIB_AB %.2f GATE_C %.2f" %
          (sub("LIB_C", CC)["solve"], sub("LIB_AB", CC)["solve"], sub("GATE_C", CC)["solve"]))
    print("overall GATE_C %.0f vs BASE %.0f (%.3fx)" %
          (stats["GATE_C"]["ops"], stats["BASE"]["ops"],
           stats["GATE_C"]["ops"] / stats["BASE"]["ops"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS4 VERIFIED")
    return 0


sys.exit(main())
