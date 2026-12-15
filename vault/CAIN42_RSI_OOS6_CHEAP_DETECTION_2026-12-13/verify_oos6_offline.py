#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-6 (cheap detection for vocabulary pruning).

Zero CAIN imports. Re-implements the DSL, the free-provenance search and the staged probe.
  1. checks prereg hash, status, external count, code hashes, seeds and the 12x12 table;
  2. simulates PROV and STAGED on the four warm-up tasks per seed, derives the pruned set,
     and checks every post-warm-up vocabulary size;
  3. replays every accepted solution against train/test and checks the hidden flag;
  4. recomputes aggregates, the post window, flags and verdict.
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
    fns = []
    for n in names:
        if n in UNARY:
            fns.append(UNARY[n])
        else:
            for q in n.split("+"):
                fns.append(UNARY[q])

    def f(x):
        v = x
        for fn in fns:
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


def chains_of(unary):
    out = [()]
    out += [(u,) for u in unary]
    out += [(v, u) for v in unary for u in unary]
    return sorted(out, key=lambda c: (len(c), c))


def synth_marked(task, unary, comp_names, used):
    """Mirror of the OOS-6 provenance search; only the `used` set and success matter."""
    train, val = task["train"], task["test"]
    for names in chains_of(unary):
        cf = chain_fn(names)
        for an in ATOMS:
            if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in train):
                for n in names:
                    if n in comp_names:
                        used.add(n)
                if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in val):
                    return True
    for bn, bf in BIN.items():
        for a1 in BIN_ATOMS:
            for un in unary:
                for a2 in BIN_ATOMS:
                    if all(eb(bf, ev(ATOMS[a1], x), ev(ATOMS[a2], ev(unary[un], x))) == y
                           for x, y in train):
                        if un in comp_names:
                            used.add(un)
                        if all(eb(bf, ev(ATOMS[a1], x), ev(ATOMS[a2], ev(unary[un], x))) == y
                               for x, y in val):
                            return True
    return False


def staged_touch(task, comps):
    hit = set()
    pre = task["train"][:1]
    con = task["train"][1:5]
    for n, c in comps:
        cf = chain_fn(c.split("+"))
        found = False
        for an in ATOMS:
            if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in pre):
                if all(ev(ATOMS[an], ev(cf, x)) == y for x, y in con):
                    hit.add(c)
                    found = True
                    break
            for un in UNARY:
                if all(ev(ATOMS[an], ev(UNARY[un], ev(cf, x))) == y for x, y in pre):
                    if all(ev(ATOMS[an], ev(UNARY[un], ev(cf, x))) == y for x, y in con):
                        hit.add(c)
                        found = True
                        break
            if found:
                break
    return hit


def failed(m):
    print("FAIL:", m)
    print("OOS6 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS6_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS6_PREREGISTRATION.json").read_text())
    streams = json.loads((HERE / "OOS6_TASKS.json").read_text())["streams"]
    if hashlib.sha256((HERE / "OOS6_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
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
    if len(streams) != 12 or any(len(v) != 12 for v in streams.values()):
        return failed("stream table")

    lib_a, lib_b = res["libraries"]["A"], res["libraries"]["B"]
    comps = [(n, c) for n, c in res["libraries"]["composites"]]
    if len(comps) != 4 or set(lib_a) & set(lib_b):
        return failed("libraries")
    if {c for _, c in comps} != {la + "+" + lb for la in lib_a for lb in lib_b}:
        return failed("composite construction")
    vocab = list(lib_a) + list(lib_b) + [c for _, c in comps]
    comp_names = {c for _, c in comps}

    tbl = {}
    for seed, ts in streams.items():
        for t in ts:
            tbl[t["task_id"]] = t
    if len(tbl) != 144:
        return failed("task table")

    # simulate pruning and check every post vocabulary size
    for seed, ts in streams.items():
        unary = OrderedDict(UNARY)
        for n in vocab:
            unary[n] = chain_fn(n.split("+"))
        used = set()
        for idx in range(4):
            if res["arms"]:
                synth_marked(ts[idx], unary, comp_names, used)
        prov_pruned = comp_names - used
        stag_hits = set()
        for idx in range(4):
            stag_hits |= staged_touch(ts[idx], comps)
        stag_pruned = comp_names - stag_hits
        for idx, t in enumerate(ts):
            for arm, pruned in (("PROV", prov_pruned), ("STAGED", stag_pruned)):
                want = len(unary) - (len(pruned) if idx >= 4 else 0)
                row = next(r for r in res["raw_rows"] if r["arm"] == arm and r["task"] == t["task_id"])
                if row["vocab_size"] != want:
                    return failed(f"vocab {arm} {t['task_id']} {row['vocab_size']} != {want}")

    # replay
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

    post = set(range(5, 12))
    for a, s in res["window"]["post_5_12"].items():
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
    pp_, sp = agg("PROV", post), agg("STAGED", post)
    C = {"C11", "C22"}
    F = {
        "H1": kp["ops"] >= 1.10 * op["ops"],
        "H2": pp_["ops"] <= 0.90 * kp["ops"] and pp_["solve"] >= kp["solve"],
        "H3": pp_["ops"] <= 1.10 * op["ops"],
        "H4": (agg("PROV", roles=C)["solve"] >= 0.95
               and agg("PROV", roles=C)["ops"] <= 1.10 * agg("KEEP_ALL", roles=C)["ops"]),
        "H5": (agg("PROV")["ops"] <= 0.95 * agg("KEEP_ALL")["ops"]
               and agg("PROV")["solve"] >= agg("BASE")["solve"]),
        "H6": pp_["ops"] <= 1.10 * sp["ops"] and pp_["solve"] >= sp["solve"],
        "H7": fp_rate <= 0.02,
    }
    verdict = ("PROVENANCE_VOCABULARY_PRUNING_SUPPORTED" if all(F.values()) else
               "PARTIAL" if all(F[k] for k in ("H1", "H2", "H4", "H7")) else
               "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    print("replayed accepted", replayed, "hidden-wrong", wrong)
    print("post: KEEP_ALL %.0f ORACLE %.0f PROV %.0f STAGED %.0f" %
          (kp["ops"], op["ops"], pp_["ops"], sp["ops"]))
    print("tax %.3f  prov/keep %.3f  prov/oracle %.3f  prov/staged %.3f" %
          (kp["ops"] / op["ops"], pp_["ops"] / kp["ops"],
           pp_["ops"] / op["ops"], pp_["ops"] / sp["ops"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS6 VERIFIED")
    return 0


sys.exit(main())
