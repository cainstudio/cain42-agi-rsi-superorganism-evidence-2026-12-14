#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-10 (iterated promotion).

Zero CAIN imports. Re-implements the DSL and the 13-of-14 gate (including L2 == L1).
  1. checks prereg hash, status, external count, code hashes, seeds, 10x8 table;
  2. re-checks depth-1 exclusion and the E promotion rule (E = C22.C11);
  3. rebuilds every GATE_CE subset;
  4. replays every accepted solution and hidden flag;
  5. re-runs the A+B+C union search on an E-task sample (E must be necessary);
  6. recomputes aggregates, contrasts, flags and verdict.
Exit 0 = VERIFIED.
"""
import hashlib
import itertools
import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

ATOMS = {
    "sum": lambda x: sum(x), "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0, "len": lambda x: len(x),
    "first": lambda x: x[0] if x else 0, "last": lambda x: x[-1] if x else 0,
    "distinct": lambda x: len(set(x)),
    "count_pos": lambda x: sum(1 for v in x if v > 0),
    "count_neg": lambda x: sum(1 for v in x if v < 0),
    "count_even": lambda x: sum(1 for v in x if v % 2 == 0),
    "max_abs": lambda x: max((abs(v) for v in x), default=0),
    "sign_changes": lambda x: sum(1 for i in range(1, len(x)) if (x[i] > 0) != (x[i - 1] > 0)),
    "longest_run": lambda x: max((len(list(g)) for _, g in itertools.groupby(x)), default=0),
}
UNARY = {
    "diff1": lambda x: [x[i + 1] - x[i] for i in range(len(x) - 1)],
    "abs_diff1": lambda x: [abs(x[i + 1] - x[i]) for i in range(len(x) - 1)],
    "sign": lambda x: [1 if v > 0 else (-1 if v < 0 else 0) for v in x],
    "prefix_sum": lambda x: list(itertools.accumulate(x)),
    "win3_sum": lambda x: [sum(x[i:i + 3]) for i in range(max(0, len(x) - 2))],
    "sort_asc": lambda x: sorted(x), "reverse": lambda x: list(reversed(x)),
    "square": lambda x: [v * v for v in x], "negate": lambda x: [-v for v in x],
    "nz_filter": lambda x: [v for v in x if v != 0],
    "parity_mask": lambda x: [v % 2 for v in x], "mod3": lambda x: [v % 3 for v in x],
}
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


def flat(names):
    out = []
    for n in names:
        out.extend(n.split("+"))
    return out


def chain_fn(names):
    fs = [UNARY[n] for n in flat(names)]

    def f(x):
        v = x
        for fn in fs:
            v = fn(v)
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
    prop = task["train"][:3]
    val = task["train"][3:13]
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
    for L1, L2 in itertools.product(lib, repeat=2):
        for an in ATOMS:
            if check(lambda x, a=ATOMS[an], l1=fns[L1], l2=fns[L2]: a(l2(l1(x)))):
                return frozenset([L1, L2])
    return frozenset()


def union_solves(task, lib):
    un = dict(UNARY)
    for n in lib:
        un[n] = chain_fn(n.split("+"))
    train = task["train"]

    def cf(x, ns):
        v = x
        for n in ns:
            v = un[n](v)
        return v

    chains = [()] + [(u,) for u in un] + [(v, u) for v in un for u in un]
    for names in sorted(chains, key=lambda c: (len(c), c)):
        for an in ATOMS:
            if all(ev(ATOMS[an], cf(x, names)) == y for x, y in train):
                return True
    for bn, bf in BIN.items():
        for a1 in BIN_ATOMS:
            for u in un:
                for a2 in BIN_ATOMS:
                    if all(eb(bf, ev(ATOMS[a1], x), ev(ATOMS[a2], ev(un[u], x))) == y
                           for x, y in train):
                        return True
    return False


def failed(m):
    print("FAIL:", m)
    print("OOS10 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS10_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS10_PREREGISTRATION.json").read_text())
    streams = json.loads((HERE / "OOS10_TASKS.json").read_text())["streams"]
    if hashlib.sha256((HERE / "OOS10_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
        return failed("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return failed("status")
    if res["external_replications"] != 0:
        return failed("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return failed(f"code hash {f}")
    if len(res["held_seeds"]) != 10 or len(set(res["held_seeds"])) != 10:
        return failed("held seeds")
    if len(streams) != 10 or any(len(v) != 8 for v in streams.values()):
        return failed("stream table")

    lib_a, lib_b = res["libraries"]["A"], res["libraries"]["B"]
    comps = [(n, c) for n, c in res["libraries"]["C"]]
    e_chain = res["libraries"]["E"]
    lib_c = list(lib_a) + list(lib_b) + [c for _, c in comps]
    lib_ce = lib_c + ([e_chain] if e_chain else [])
    if len(comps) != 4 or set(lib_a) & set(lib_b):
        return failed("libraries")
    if {c for _, c in comps} != {la + "+" + lb for la in lib_a for lb in lib_b}:
        return failed("C construction")
    cbr = dict(comps)
    if e_chain and e_chain != cbr["C22"] + "+" + cbr["C11"]:
        return failed("E promotion rule")

    tbl = {}
    for seed, ts in streams.items():
        for t in ts:
            tbl[t["task_id"]] = t
    if len(tbl) != 80:
        return failed("task table")

    d1 = [lambda x, a=ATOMS[an]: a(x) for an in ATOMS]
    for an in ATOMS:
        for un in UNARY:
            d1.append(lambda x, a=ATOMS[an], u=UNARY[un]: a(u(x)))
    for tid, t in tbl.items():
        for f in d1:
            if (all(ev(f, x) == y for x, y in t["train"])
                    and all(ev(f, x) == y for x, y in t["test"])):
                return failed(f"depth-1 expressible {tid}")

    for r in res["raw_rows"]:
        if r["arm"] == "GATE_CE":
            if sorted(gate(tbl[r["task"]], lib_ce)) != (r["subset"] or []):
                return failed(f"gate {r['task']}")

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

    sample = [tid for tid, t in tbl.items() if t["role"] in ("E9", "EE16")][:1]
    for tid in sample:
        if union_solves(tbl[tid], lib_c):
            return failed(f"E task solvable without E {tid}")

    def agg(arm, roles=None):
        rs = [r for r in res["raw_rows"] if r["arm"] == arm
              and (roles is None or r["role"] in roles)]
        return {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
                "n": len(rs)}

    for a, s in res["stats"].items():
        d = agg(a)
        for k in ("solve", "ops"):
            if abs(s[k] - d[k]) > 1e-9:
                return failed(f"stat {a}.{k}")
        if s["n"] != d["n"]:
            return failed(f"stat {a}.n")

    E = {"E9", "EE16"}
    CTRL = {"C5", "CC8", "D1", "A1"}
    accepted = sum(1 for r in res["raw_rows"] if r["solve"] > 0)
    fp = sum(r["fp"] for r in res["raw_rows"])
    fp_rate = fp / max(1, accepted)
    F = {
        "R1": (agg("LIB_CE", E)["solve"] >= 0.90 and agg("LIB_C", E)["solve"] <= 0.10),
        "R2": agg("LIB_CE", CTRL)["solve"] >= 0.95,
        "R3": (agg("GATE_CE", E)["solve"] >= 0.90
               and agg("GATE_CE")["ops"] <= 0.75 * agg("BASE")["ops"]),
        "R4": (agg("GATE_CE")["solve"] >= agg("LIB_CE")["solve"] - 0.02
               and agg("GATE_CE")["ops"] <= 1.10 * agg("LIB_CE")["ops"]),
        "R5": fp_rate <= 0.02,
    }
    verdict = ("ITERATED_PROMOTION_SUPPORTED" if all(F.values()) else
               "PARTIAL" if all(F[k] for k in ("R1", "R2", "R5")) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    print("replayed accepted", replayed, "hidden-wrong", wrong)
    print("E: LIB_CE %.2f (%.0f) LIB_C %.2f BASE %.2f GATE %.2f (%.0f)" %
          (agg("LIB_CE", E)["solve"], agg("LIB_CE", E)["ops"], agg("LIB_C", E)["solve"],
           agg("BASE", E)["solve"], agg("GATE_CE", E)["solve"], agg("GATE_CE", E)["ops"]))
    print("overall GATE %.0f vs BASE %.0f (%.3fx) vs LIB_CE (%.3fx)" %
          (agg("GATE_CE")["ops"], agg("BASE")["ops"],
           agg("GATE_CE")["ops"] / agg("BASE")["ops"],
           agg("GATE_CE")["ops"] / agg("LIB_CE")["ops"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS10 VERIFIED")
    return 0


sys.exit(main())
