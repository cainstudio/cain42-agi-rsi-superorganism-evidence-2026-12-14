#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-COMP-5 (composition order).

Re-implements the unary DSL, the task truth from the stored chains, both gates (OOS-10 and the
single-branch FIX), and checks every recorded row:
  * task labels equal atom(chain(x)) for train/test/hidden
  * GATE_CE/GATE_FIX subset and gate ops reproduced exactly
  * every accepted program fits all visible and hidden examples
  * solve aggregates, flags and verdict recomputed
  * proposal diagnostic: how often each gate proposed the needed singleton [E] on EO/EI

Synthesis-step ops (the O.synth search after the gate) are not re-derived here; the verifier
checks that the recorded total is at least the gate cost and that the accepted program is correct.
This is internal consistency, not external replication.
"""
import hashlib
import itertools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-COMP-5-ORDER-COMPOSITION"

FEATS = {}


def _apply_chain(chain, x):
    v = x
    for n in chain:
        v = UNARY[n](v)
    return v


UNARY = {
    "diff1": lambda x: [x[i + 1] - x[i] for i in range(len(x) - 1)],
    "abs_diff1": lambda x: [abs(x[i + 1] - x[i]) for i in range(len(x) - 1)],
    "sign": lambda x: [1 if v > 0 else (-1 if v < 0 else 0) for v in x],
    "prefix_sum": lambda x: list(itertools.accumulate(x)),
    "win3_sum": lambda x: [sum(x[i:i + 3]) for i in range(max(0, len(x) - 2))],
    "sort_asc": lambda x: sorted(x),
    "reverse": lambda x: list(reversed(x)),
    "square": lambda x: [v * v for v in x],
    "negate": lambda x: [-v for v in x],
    "nz_filter": lambda x: [v for v in x if v != 0],
    "parity_mask": lambda x: [v % 2 for v in x],
    "mod3": lambda x: [v % 3 for v in x],
}
ATOM_SUM = lambda x: sum(x)


def fail(m):
    print("FAIL:", m)
    print("COMP5 VERIFY FAILED")
    return 1


def parse_program(name):
    """Only unary-chain programs are expected (atom(chain) or atom)."""
    if name is None:
        return None
    if "(" not in name:
        return [], name
    if "," in name:
        return None  # binary form: not expected for these tasks
    atom, rest = name.split("(", 1)
    inner = rest[:-1]
    return inner.split("+"), atom


def fit_program(name, task):
    p = parse_program(name)
    if p is None:
        return False
    chain, atom = p
    if atom != "sum":
        return False
    for x, y in task["train"] + task["test"] + task["hidden_eval"]:
        if ATOM_SUM(_apply_chain(chain, x)) != y:
            return False
    return True


def gate(task, lib, fix=False):
    ops = 0
    prop = task["train"][:3]
    val = task["train"][3:13]

    def fn_for(n):
        return (lambda x, c=n.split("+"): _apply_chain(c, x))

    fns = {n: fn_for(n) for n in lib}

    def check(f):
        return (all(ATOM_SUM(f(x)) == y for x, y in prop)
                and all(ATOM_SUM(f(x)) == y for x, y in val))

    for L in lib:
        for an in ("sum",):
            ops += len(prop)
            if check(lambda x, l=fns[L]: l(x)):
                return frozenset([L]), ops
        for un in UNARY:
            ops += len(prop)
            if check(lambda x, l=fns[L], u=UNARY[un]: u(l(x))):
                return frozenset([L]), ops
    for L1, L2 in itertools.product(lib, repeat=2):
        ops += len(prop)
        if check(lambda x, l1=fns[L1], l2=fns[L2]: l2(l1(x))):
            return frozenset([L1, L2]), ops
    if fix:
        for L in lib:
            for un in UNARY:
                ops += len(prop)
                if check(lambda x, l=fns[L], u=UNARY[un]: l(u(x))):
                    return frozenset([L]), ops
    return frozenset(), ops


def main():
    pre_b = (HERE / "COMP5_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "COMP5_RESULTS.json").read_text())
    tasks = json.loads((HERE / "COMP5_TASKS.json").read_text())
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if pre["status_line"] != STATUS or res["status_line"] != STATUS:
        return fail("status")
    if pre["study_id"] != STUDY or res["study_id"] != STUDY:
        return fail("study id")
    if pre.get("external_replications") != 0 or res.get("external_replications") != 0:
        return fail("external replication must be 0")
    src = pathlib.Path("/root/cain-studio-platform/cain/meta_evo_v10/comp5_order_composition.py")
    if pre["code_hashes"]["cain/meta_evo_v10/comp5_order_composition.py"] != \
            hashlib.sha256(src.read_bytes()).hexdigest():
        return fail("source hash")
    libs = pre["libraries"]
    e = libs["E"]
    comps = libs["C"]
    lib_c = list(libs["A"]) + list(libs["B"]) + [c[1] for c in comps]
    lib_ce = lib_c + [e]

    # 1. task truth
    bad = []
    for s, stream in tasks["streams"].items():
        for t in stream:
            for split in ("train", "test", "hidden_eval"):
                for x, y in t[split]:
                    if ATOM_SUM(_apply_chain(t["chain"], x)) != y:
                        bad.append((s, t["task_id"], split))
                        break
    if bad:
        print(bad[:5])
        return fail("task labels disagree with the stored chain")

    # 2. replay gates and check programs
    replayed = 0
    for r in res["raw_rows"]:
        t = next(x for st in tasks["streams"].values() for x in st
                 if x["task_id"] == r["task"])
        if r["arm"] in ("GATE_CE", "GATE_FIX"):
            sub, gops = gate(t, lib_ce, fix=(r["arm"] == "GATE_FIX"))
            if sorted(sub) != sorted(r["subset"]):
                return fail(f"{r['task']} {r['arm']} subset {sorted(sub)} != {r['subset']}")
            if r["ops"] < gops:
                return fail(f"{r['task']} {r['arm']} ops below gate cost")
            replayed += 1
        if r["solve"] > 0 and not fit_program(r["program"], t):
            return fail(f"{r['task']} {r['arm']} accepted program does not fit")

    # 3. aggregates / flags
    def agg(arm, roles=None):
        rs = [r for r in res["raw_rows"] if r["arm"] == arm
              and (roles is None or r["role"] in roles)]
        return (sum(r["solve"] for r in rs) / len(rs),
                sum(r["ops"] for r in rs) / len(rs), len(rs))

    E_ROLES = {"EO", "EI"}
    S1 = (agg("LIB_CE", E_ROLES)[0] >= 0.90 and agg("LIB_C", E_ROLES)[0] <= 0.10
          and agg("BASE", E_ROLES)[0] <= 0.05)
    eo = [r for r in res["raw_rows"] if r["arm"] == "GATE_CE" and r["role"] == "EO"]
    ei = [r for r in res["raw_rows"] if r["arm"] == "GATE_CE" and r["role"] == "EI"]
    S2 = (sum(r["solve"] for r in eo) / len(eo) >= 0.90
          and sum(r["solve"] for r in ei) / len(ei) <= 0.10)
    feo = [r for r in res["raw_rows"] if r["arm"] == "GATE_FIX" and r["role"] == "EO"]
    fei = [r for r in res["raw_rows"] if r["arm"] == "GATE_FIX" and r["role"] == "EI"]
    S3 = (sum(r["solve"] for r in fei) / len(fei) >= 0.90
          and sum(r["solve"] for r in feo) / len(feo) >= 0.90
          and agg("GATE_FIX")[1] <= 0.75 * agg("BASE")[1])
    ctrl = {"CC8", "D1", "A1"}
    accepted = sum(1 for r in res["raw_rows"] if r["solve"] > 0)
    fp = sum(r["fp"] for r in res["raw_rows"])
    S4 = agg("GATE_FIX", ctrl)[0] >= 0.95 and fp / max(1, accepted) <= 0.02
    flags = {"S1": bool(S1), "S2": bool(S2), "S3": bool(S3), "S4": bool(S4)}
    verdict = ("ORDER_ASYMMETRY_CONFIRMED_AND_REPAIRED" if all(flags.values()) else
               "REPAIR_FAILED" if S2 else "ASYMMETRY_NOT_CONFIRMED")
    if flags != res["flags"]:
        return fail(f"flags {flags} != {res['flags']}")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != {res['verdict']}")

    # 4. proposal diagnostic
    def singleton_rate(arm, role):
        rs = [r for r in res["raw_rows"] if r["arm"] == arm and r["role"] == role]
        return sum(1 for r in rs if sorted(r["subset"]) == [e]) / len(rs)

    print(f"replayed gate rows: {replayed}")
    print(f"tasks truth-checked: {sum(len(v) for v in tasks['streams'].values())}")
    for arm in ("BASE", "LIB_C", "LIB_CE", "GATE_CE", "GATE_FIX"):
        print(arm, "EO", f"{agg(arm, {'EO'})[0]:.3f}", "EI", f"{agg(arm, {'EI'})[0]:.3f}",
              "ops", int(agg(arm)[1]))
    print("GATE_CE EI solves:", sum(r["solve"] for r in ei), "/", len(ei),
          "subsets:", sorted({tuple(sorted(r["subset"])) for r in ei}))
    print("GATE_FIX EI solves:", sum(r["solve"] for r in fei), "/", len(fei))
    print(f"correct singleton [E] proposal: GATE_CE EO {singleton_rate('GATE_CE','EO'):.2f} "
          f"EI {singleton_rate('GATE_CE','EI'):.2f}; "
          f"GATE_FIX EO {singleton_rate('GATE_FIX','EO'):.2f} "
          f"EI {singleton_rate('GATE_FIX','EI'):.2f}")
    print("flags", flags, "verdict", verdict)
    print("COMP5 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
