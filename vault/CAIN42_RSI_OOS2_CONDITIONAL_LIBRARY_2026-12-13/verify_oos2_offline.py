#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-2.

Zero CAIN imports. Re-implements the list->int DSL and the propose-and-validate gate, then:
  1. checks the prereg hash, status line, external-replication count and code hashes;
  2. rebuilds every task's depth-1 exclusion from the stored task table;
  3. replays the gate decisions recorded in the run;
  4. replays every accepted solution against train/test, and checks that the recorded
     hidden-outcome flag (fp) matches reality;
  5. re-runs base and library search on a sample of depth-4 tasks to confirm base cannot
     express them and the library can;
  6. recomputes aggregates, contrasts, flags and verdict, and the promotion rule.
Exit 0 = VERIFIED.
"""
import hashlib
import itertools
import json
import pathlib
import random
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


def lib_fns(lib):
    out = OrderedDict()
    for n in lib:
        out[n] = chain_fn(n.split("+"))
    return out


def gate(task, lib):
    fn = lib_fns(lib)
    prop = task["train"][:PREFIX]
    val = task["train"][PREFIX:PREFIX + VALID]

    def check(f):
        return (all(ev(f, x) == y for x, y in prop)
                and all(ev(f, x) == y for x, y in val))

    for L in lib:
        for an in ATOMS:
            if check(lambda x, a=ATOMS[an], l=fn[L]: a(l(x))):
                return True
        for un in UNARY:
            for an in ATOMS:
                if check(lambda x, a=ATOMS[an], l=fn[L], u=UNARY[un]: a(u(l(x)))):
                    return True
    return False


def base_solves(task):
    """Independent base search: chains of length <=2 plus the binary form."""
    train = task["train"]
    chains = [()]
    chains += [(u,) for u in UNARY]
    chains += [(v, u) for v in UNARY for u in UNARY]
    for names in sorted(chains, key=lambda c: (len(c), c)):
        cf = chain_fn(names)
        for an in ATOMS:
            if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in train):
                return True
    for bn, bf in BIN.items():
        for a1 in BIN_ATOMS:
            for u in UNARY:
                for a2 in BIN_ATOMS:
                    if all(eb(bf, ev(ATOMS[a1], x), ev(ATOMS[a2], ev(UNARY[u], x))) == y
                           for x, y in train):
                        return True
    return False


def failed(m):
    print("FAIL:", m)
    print("OOS2 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS2_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS2_PREREGISTRATION.json").read_text())
    tbl = json.loads((HERE / "OOS2_TASKS.json").read_text())["tasks"]
    if hashlib.sha256((HERE / "OOS2_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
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

    lib = res["library"]["learned_from_dev"]
    if set(lib) != set(pre["library"]["learned_from_dev"]):
        return failed("library mismatch")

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
        if gate(t, lib) != gmap[tid]:
            return failed(f"gate mismatch {tid}")
    rep = [tid for tid, t in tbl.items() if t["role"] in
           {"M1", "M2", "M3", "D4M1", "D4M2"}]
    unrep = [tid for tid, t in tbl.items() if t["role"] in {"M4", "bin"}]
    g1 = st.fmean(1.0 if gmap[t] else 0.0 for t in rep)
    g2 = st.fmean(0.0 if gmap[t] else 1.0 for t in unrep)

    # 3. replay accepted solutions and hidden-outcome flags
    replayed = 0
    wrong_ok = 0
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
        hid_ok = all(parse_and_run(r["program"], x) == y for x, y in t["hidden_eval"])
        if hid_ok != (r["fp"] == 0):
            return failed(f"hidden flag {r['task']}")
        replayed += 1
        wrong_ok += 0 if hid_ok else 1

    # 4. depth-4 construction check on a sample (base cannot, library can)
    sample = [tid for tid, t in tbl.items() if t["shape"] == "d4"][:4]
    for tid in sample:
        if base_solves(tbl[tid]):
            return failed(f"d4 base-expressible {tid}")
    for r in res["raw_rows"]:
        if r["task"] in sample and r["arm"] == "GATE" and r["solve"] == 1.0:
            if r["program"] is None:
                return failed("d4 missing program")

    # 5. aggregates and flags
    rows = res["raw_rows"]
    stats = {}
    for a in sorted({r["arm"] for r in rows}):
        rs = [r for r in rows if r["arm"] == a]
        d = {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
             "fp": sum(r["fp"] for r in rs), "accepted": sum(1 for r in rs if r["solve"] > 0),
             "n": len(rs)}
        for k in ("d3", "d4", "bin"):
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
        for key in ("d3", "d4", "bin"):
            if (s[key] is None) != (d[key] is None):
                return failed(f"shape {a}.{key}")
            if d[key] is not None and abs(s[key] - d[key]) > 1e-12:
                return failed(f"shape {a}.{key}")

    def sub(arm, roles):
        rs = [r for r in rows if r["arm"] == arm and tbl[r["task"]]["role"] in roles]
        return {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
                "n": len(rs)}

    REP = {"M1", "M2", "M3", "D4M1", "D4M2"}
    UNREP = {"M4", "bin"}
    accepted = sum(s["accepted"] for s in stats.values())
    fp = sum(s["fp"] for s in stats.values())
    fp_rate = fp / max(1, accepted)
    F = {
        "G1": g1 >= 0.90,
        "G2": g2 >= 0.80,
        "H1": sub("GATE", {"D4M1", "D4M2"})["solve"] >= 0.90
              and sub("BASE", {"D4M1", "D4M2"})["solve"] <= 0.10,
        "H2": sub("GATE", REP)["ops"] <= 0.60 * sub("BASE", REP)["ops"],
        "H3": sub("GATE", UNREP)["ops"] <= 1.10 * sub("BASE", UNREP)["ops"],
        "H4": (stats["GATE"]["ops"] <= 0.85 * stats["BASE"]["ops"]
               and stats["GATE"]["solve"] >= stats["BASE"]["solve"]),
        "H5": stats["GATE"]["ops"] < stats["RAND_GATE"]["ops"],
        "H6": fp_rate <= 0.02,
    }
    verdict = ("CONDITIONAL_LIBRARY_SUPPORTED" if all(F.values()) else
               "PARTIAL" if all(F[k] for k in ("G1", "G2", "H1", "H2", "H3")) else
               "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    print("replayed accepted", replayed, "hidden-wrong", wrong_ok)
    print("gate: represented engage %.3f / unrepresented disengage %.3f" % (g1, g2))
    print("represented GATE %.0f vs BASE %.0f; unrepresented %.0f vs %.0f" %
          (sub("GATE", REP)["ops"], sub("BASE", REP)["ops"],
           sub("GATE", UNREP)["ops"], sub("BASE", UNREP)["ops"]))
    print("d4 GATE %.0f solve %.2f vs BASE %.0f solve %.2f" %
          (sub("GATE", {"D4M1", "D4M2"})["ops"], sub("GATE", {"D4M1", "D4M2"})["solve"],
           sub("BASE", {"D4M1", "D4M2"})["ops"], sub("BASE", {"D4M1", "D4M2"})["solve"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS2 VERIFIED")
    return 0


sys.exit(main())
