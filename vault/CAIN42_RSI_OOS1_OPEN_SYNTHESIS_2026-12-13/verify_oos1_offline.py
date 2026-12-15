#!/usr/bin/env python3
"""Independent verifier for RSI-OOS-1.

Zero CAIN imports. Re-implements the list->int DSL from the report, then:
  1. checks the prereg hash, status line, external-replication count and code hashes;
  2. checks the depth-1 exclusion constraint on every stored task;
  3. replays every claimed SYNTH / SYNTH_LIB / SYNTH_RLIB / RANDOM_SEARCH solution
     against the stored train/test/hidden examples;
  4. recomputes per-arm and per-motif aggregates, contrasts, flags and verdict;
  5. checks the library promotion rule against the recorded stage counts.
ENGINE rows carry no program string; their solves are reported as non-replayable.
Exit 0 = VERIFIED.
"""
import hashlib
import itertools
import json
import pathlib
import re
import statistics as st
import sys
from collections import OrderedDict, Counter

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

ATOMS = OrderedDict([
    ("sum", lambda x: sum(x)),
    ("max", lambda x: max(x) if x else 0),
    ("min", lambda x: min(x) if x else 0),
    ("len", lambda x: len(x)),
    ("first", lambda x: x[0] if x else 0),
    ("last", lambda x: x[-1] if x else 0),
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
    ("sort_asc", lambda x: sorted(x)),
    ("reverse", lambda x: list(reversed(x))),
    ("square", lambda x: [v * v for v in x]),
    ("negate", lambda x: [-v for v in x]),
    ("nz_filter", lambda x: [v for v in x if v != 0]),
    ("parity_mask", lambda x: [v % 2 for v in x]),
    ("mod3", lambda x: [v % 3 for v in x]),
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
    """Parse the recorded program string and evaluate it on one input."""
    if "(" not in prog:
        return ev(ATOMS[prog], x)
    head, inner = prog.split("(", 1)
    inner = inner[:-1]
    if head in BIN:
        a1, rest = inner.split(",", 1)
        a2, arg = rest.split("(", 1)
        return eb(BIN[head], ev(ATOMS[a1], x), ev(ATOMS[a2], ev(chain_fn(arg[:-1].split("+")), x)))
    return ev(ATOMS[head], ev(chain_fn(inner.split("+")), x))


def failed(m):
    print("FAIL:", m)
    print("OOS1 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "OOS1_RESULTS.json").read_text())
    pre = json.loads((HERE / "OOS1_PREREGISTRATION.json").read_text())
    tbl = json.loads((HERE / "OOS1_TASKS.json").read_text())["tasks"]
    if hashlib.sha256((HERE / "OOS1_PREREGISTRATION.json").read_bytes()).hexdigest() != res["prereg_sha256"]:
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

    # 1. depth-1 exclusion on every stored task
    d1 = []
    for an in ATOMS:
        d1.append(lambda x, a=ATOMS[an]: a(x))
        for un in UNARY:
            d1.append(lambda x, a=ATOMS[an], u=UNARY[un]: a(u(x)))
    for tid, t in tbl.items():
        for f in d1:
            if (all(ev(f, x) == y for x, y in t["train"])
                    and all(ev(f, x) == y for x, y in t["test"])):
                return failed(f"depth-1 expressible target {tid}")
        if len(t["train"]) != 14 or len(t["test"]) != 7 or len(t["hidden_eval"]) != 9:
            return failed(f"split sizes {tid}")

    # 2. replay every claimed solution
    replayed = Counter()
    for r in res["raw_rows"]:
        if r["solve"] != 1.0 or r["arm"] == "ENGINE":
            continue
        if r["arm"] == "CATALOG":
            return failed("catalog solve claimed")
        t = tbl[r["task"]]
        if r["program"] is None:
            return failed(f"missing program {r['task']}")
        for split in ("train", "test", "hidden_eval"):
            for x, y in t[split]:
                if parse_and_run(r["program"], x) != y:
                    return failed(f"replay {r['task']} {r['program']} {split}")
        replayed[r["arm"]] += 1

    # 3. aggregates
    rows = res["raw_rows"]
    arms = sorted({r["arm"] for r in rows})
    stats = {}
    for a in arms:
        rs = [r for r in rows if r["arm"] == a]
        d = {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
             "fp": sum(r["fp"] for r in rs), "accepted": sum(1 for r in rs if r["solve"] > 0),
             "n": len(rs)}
        for k in ("M1", "M2", "M3", "M4"):
            sub = [r["solve"] for r in rs if r["motif"] == k]
            d[k] = st.fmean(sub) if sub else None
        stats[a] = d
        s = res["stats"][a]
        for key in ("solve", "ops"):
            if abs(s[key] - d[key]) > 1e-9:
                return failed(f"stat {a}.{key}")
        for key in ("fp", "accepted", "n"):
            if s[key] != d[key]:
                return failed(f"stat {a}.{key}")
        for key in ("M1", "M2", "M3", "M4"):
            if (s[key] is None) != (d[key] is None):
                return failed(f"motif {a}.{key}")
            if d[key] is not None and abs(s[key] - d[key]) > 1e-12:
                return failed(f"motif {a}.{key}")

    accepted = sum(s["accepted"] for s in stats.values())
    fp = sum(s["fp"] for s in stats.values())
    fp_rate = fp / max(1, accepted)

    def sub(arm, motifs=None):
        rs = [r for r in rows if r["arm"] == arm and (motifs is None or r["motif"] in motifs)]
        return {"solve": st.fmean(r["solve"] for r in rs), "ops": st.fmean(r["ops"] for r in rs),
                "n": len(rs)}

    lib = res["library"]["promoted"]
    promoted_motifs = {k for k, v in pre["motifs"].items() if "+".join(v) in set(lib)}
    pm = promoted_motifs or (set(pre["motifs"]) - {"M4"})
    lib_p, syn_p, rlib_p = sub("SYNTH_LIB", pm), sub("SYNTH", pm), sub("SYNTH_RLIB", pm)
    lib_m4, rlib_m4 = sub("SYNTH_LIB", {"M4"}), sub("SYNTH_RLIB", {"M4"})
    F = {
        "M1": stats["CATALOG"]["solve"] == 0.0,
        "H1": stats["SYNTH"]["solve"] >= 0.95,
        "H2": lib_p["solve"] >= syn_p["solve"] and lib_p["ops"] <= 0.75 * syn_p["ops"],
        "H3": lib_p["ops"] < rlib_p["ops"],
        "H4": lib_m4["solve"] == rlib_m4["solve"] and lib_m4["ops"] <= 1.10 * rlib_m4["ops"],
        "H5": fp_rate <= 0.02,
    }
    verdict = ("CONSTRUCTION_AND_LIBRARY_SUPPORTED" if all(F.values()) else
               "CONSTRUCTION_SUPPORTED" if (F["M1"] and F["H1"] and F["H5"]) else
               "PARTIAL" if F["M1"] else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return failed(f"flags/verdict {F} {verdict}")

    # 4. promotion rule
    sc = res["library"]["stage_counts"]
    want = [m for m, n in sorted(sc.items(), key=lambda z: (-z[1], z[0])) if n >= 3][:3]
    if set(want) != set(lib):
        return failed(f"library rule {want} != {lib}")
    if set(lib) & {"+".join(pre["motifs"]["M4"])}:
        return failed("unseen motif promoted")

    print("replayed solutions", dict(replayed), "engine non-replayable",
          sum(1 for r in rows if r["arm"] == "ENGINE" and r["solve"] == 1.0))
    print("library", lib, "promoted motifs", sorted(pm))
    print("promoted: lib %.1f ops / synth %.1f / rlib %.1f" %
          (lib_p["ops"], syn_p["ops"], rlib_p["ops"]))
    print("M4: lib %.1f ops / rlib %.1f ops" % (lib_m4["ops"], rlib_m4["ops"]))
    print("fp", res["fp"], "flags", F, "verdict", verdict)
    print("OOS1 VERIFIED")
    return 0


sys.exit(main())
