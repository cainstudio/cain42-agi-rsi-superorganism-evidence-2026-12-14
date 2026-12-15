#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-5 (vocabulary pruning).

Zero CAIN imports. Re-implements the DSL and the 1-example applicability probe, then:
  1. checks prereg hash, status, external count, code hashes, seeds and task table;
  2. simulates the USAGE policy on the stored streams and checks every recorded vocab size;
  3. replays every accepted solution against train/test and checks the hidden flag;
  4. recomputes aggregates, the post-warm-up window, flags and verdict.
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


def touch(task, comps):
    hit = set()
    pre = task["train"][:2]
    for n, c in comps:
        cf = chain_fn(c.split("+"))
        for an in ATOMS:
            if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in pre):
                hit.add(c)
                break
            for un in UNARY:
                if all(ev(ATOMS[an], ev(UNARY[un], ev(cf, x))) == y for x, y in pre):
                    hit.add(c)
                    break
            if c in hit:
                break
    return hit


def failed(m):
    print("FAIL:", m)
    print("OOS5 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS5_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS5_PREREGISTRATION.json").read_text())
    streams = json.loads((HERE / "OOS5_TASKS.json").read_text())["streams"]
    if hashlib.sha256((HERE / "OOS5_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
        return failed("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return failed("status")
    if res["external_replications"] != 0:
        return failed("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return failed(f"code hash {f}")
    if len(res["held_seeds"]) != 12 or len(set(res["held_seeds"])) != 12:
        return failed("held seeds")
    if len(streams) != 12 or any(len(v) != 8 for v in streams.values()):
        return failed("stream table")

    lib_a, lib_b = res["libraries"]["A"], res["libraries"]["B"]
    comps = [(n, c) for n, c in res["libraries"]["composites"]]
    if len(comps) != 4 or set(lib_a) & set(lib_b):
        return failed("libraries")
    # composites must be the four A x B concatenations
    want = {la + "+" + lb for la in lib_a for lb in lib_b}
    if {c for _, c in comps} != want:
        return failed("composite construction")

    tbl = {}
    for seed, ts in streams.items():
        for t in ts:
            tbl[t["task_id"]] = t
    if len(tbl) != 96 or len(tbl) != sum(len(v) for v in streams.values()):
        return failed("task table")

    # simulate USAGE and check every recorded vocab size
    for seed, ts in streams.items():
        used, pruned = set(), set()
        for idx, t in enumerate(ts):
            if idx < 4:
                used |= touch(t, comps)
            if idx == 4:
                pruned = {c for _, c in comps if c not in used}
            want_size = 12 + 8 - len(pruned)
            row = next(r for r in res["raw_rows"] if r["arm"] == "USAGE" and r["task"] == t["task_id"])
            if row["vocab_size"] != want_size:
                return failed(f"vocab size {t['task_id']} {row['vocab_size']} != {want_size}")

    # replay accepted solutions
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

    # aggregates
    def agg(arm, idxs=None, roles=None):
        rs = [r for r in res["raw_rows"] if r["arm"] == arm
              and (idxs is None or r["idx"] in idxs)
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
    post = {4, 5, 6, 7}
    for a, s in res["window"]["post_5_8"].items():
        d = agg(a, post)
        for k in ("solve", "ops"):
            if abs(s[k] - d[k]) > 1e-9:
                return failed(f"window {a}.{k}")
        if s["n"] != d["n"]:
            return failed(f"window {a}.n")

    accepted = sum(1 for r in res["raw_rows"] if r["solve"] > 0)
    fp = sum(r["fp"] for r in res["raw_rows"])
    fp_rate = fp / max(1, accepted)
    kp, op = agg("KEEP_ALL", post), agg("ORACLE", post)
    up = agg("USAGE", post)
    C = {"C11", "C22"}
    F = {
        "F1": kp["ops"] >= 1.10 * op["ops"],
        "F2": up["ops"] <= 0.90 * kp["ops"] and up["solve"] >= kp["solve"],
        "F3": (agg("USAGE", roles=C)["solve"] >= 0.95
               and agg("USAGE", roles=C)["ops"] <= 1.10 * agg("KEEP_ALL", roles=C)["ops"]),
        "F4": up["ops"] <= 1.10 * op["ops"],
        "F5": (agg("USAGE")["ops"] <= 0.95 * agg("KEEP_ALL")["ops"]
               and agg("USAGE")["solve"] >= agg("BASE")["solve"]),
        "F6": fp_rate <= 0.02,
    }
    verdict = ("VOCABULARY_PRUNING_SUPPORTED" if all(F.values()) else
               "PARTIAL" if all(F[k] for k in ("F1", "F2", "F3", "F6")) else
               "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    print("replayed accepted", replayed, "hidden-wrong", wrong)
    print("post: KEEP_ALL %.0f ORACLE %.0f USAGE %.0f | ratios keep/oracle %.3f usage/keep %.3f usage/oracle %.3f" %
          (kp["ops"], op["ops"], up["ops"], kp["ops"] / op["ops"],
           up["ops"] / kp["ops"], up["ops"] / op["ops"]))
    print("overall USAGE %.0f vs KEEP_ALL %.0f (%.3fx)" %
          (agg("USAGE")["ops"], agg("KEEP_ALL")["ops"],
           agg("USAGE")["ops"] / agg("KEEP_ALL")["ops"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS5 VERIFIED")
    return 0


sys.exit(main())
