#!/usr/bin/env python3
"""Independent replay verifier for RSI-LATTICE-5 (fallthrough repair).

Reimplements band sampling, EXIT/FALL/OFF control flow, the 52-input audit certificate, the
compute-matched random decoration, synthesis and every aggregate.  Sealed modules are imported
read-only.  Replays all 960 rows and all six verdicts.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402
from cain.meta_evo_v10.prereg_guard import cp_upper  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
WIDTHS = (1, 3, 8, 20)
AXES = ("len", "mag")
PER = 8
LEN_MAX, MAG_MAX = 128, 1030
REORDER = list(G.REORDER)
ARMS = ("EXIT4", "EXIT8", "EXIT16", "FALL_CURRENT", "FALL4", "FALL8", "FALL16",
        "OFF4", "OFF8", "OFF16", "RAND8", "ORACLE", "NORMAL", "ABSTAIN_ALL")

AUDIT = []
for _L in (1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 24, 32, 40, 56, 64, 80, 96, 112, 128,
           150, 200, 256):
    AUDIT.append([1] * _L)
for _m in (1, 2, 3, 4, 5, 7, 9, 17, 33, 65, 129, 257, 513, 1030, 2050):
    AUDIT.append([_m])
    AUDIT.append([-_m])


def sweep(s, axis):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    have = {v for a, v in REORDER if a == axis}
    return [(axis, v) for v in range(s, hi + 1, s) if v not in have]


def build_orders():
    orders = {"CURRENT": list(REORDER)}
    sweeps = {}
    for s in (4, 8, 16):
        sw = sweep(s, "len") + sweep(s, "mag")
        sweeps[s] = sw
        orders["ESC%d" % s] = list(REORDER) + sw
    return orders, sweeps


def rand_order(seed, axis, w, i, sweeps):
    rng = random.Random(f"lattice5|rand8|{seed}|{axis}|{w}|{i}")
    sw = sweeps[8]
    out = []
    for ax, hi in (("len", LEN_MAX), ("mag", MAG_MAX)):
        n = sum(1 for a, _ in sw if a == ax)
        have = {v for a, v in REORDER if a == ax}
        pool = [v for v in range(1, hi + 1) if v not in have]
        out.extend((ax, v) for v in rng.sample(pool, n))
    return list(REORDER) + out


def sample_band(rng, axis, w):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    a = rng.randint(2, hi - w)
    return a, a + w


def family(axis, a, b):
    return M.len_band(a, b) if axis == "len" else M.mag_band(a, b)


def task_seed(seed, axis, w, i):
    return seed * 1000000 + (0 if axis == "len" else 5) * 100000 + w * 1000 + i


def _div(task, x):
    return task["fn"](x) - sum(x) == 1


def _probe(task, axis, v):
    return _div(task, [1] * v if axis == "len" else [v])


def synthesize(task, axis, witness):
    if axis == "len":
        a, b, n = S._search(task, 1, witness, lambda L: _div(task, [1] * L), LEN_MAX)
        return a, b, n, (lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0))
    a, b, n = S._search(task, 1, witness, lambda V: _div(task, [V]), MAG_MAX)
    return a, b, n, (lambda x, _a=a, _b=b:
                     sum(x) + (1 if _a <= max((abs(v) for v in x), default=0) <= _b else 0))


def scored(res, task):
    fn = res.get("fn")
    if fn is None:
        return {**res, "correct_hidden": False, "correct_audit": False, "correct": False,
                "false_commit": bool(res.get("identified")), "overfit": False}
    ch = all(fn(x) == y for x, y in task["hidden"])
    ca = all(fn(x) == task["fn"](x) for x in AUDIT)
    return {**res, "correct_hidden": ch, "correct_audit": ca, "correct": ch and ca,
            "false_commit": bool(res.get("identified") and not (ch and ca)),
            "overfit": bool(ch and not ca)}


def evaluate(task, pol, pats, order, mode):
    cover = L.evaluate_dp(task, pol, pats, R=4)
    labels, ops = 0, 0
    cd = ci = False
    if mode in ("EXIT", "FALL"):
        labels, ops = cover["labels"], cover["ops"]
        cd = bool(cover["detected"])
        ci = bool(cover["detected"] and cover["identified"])
        if ci:
            committed = cover.get("committed") or (None, None)
            return scored({"identified": True, "abstained": False, "detected": True,
                           "labels": labels, "ops": ops, "status": "cover_identified",
                           "fn": committed[1], "cover_detected": True,
                           "cover_identified": True}, task)
        if cd and mode == "EXIT":
            return {"identified": False, "correct_hidden": False, "correct_audit": False,
                    "correct": False, "false_commit": False, "abstained": True,
                    "detected": True, "labels": labels, "ops": ops,
                    "status": "cover_abstain", "cover_detected": True,
                    "cover_identified": False, "overfit": False}
    hit, pos = None, None
    for j, (a, v) in enumerate(order):
        labels += 1
        if _probe(task, a, v):
            hit, pos = (a, v), j + 1
            break
    base_ops = ops if mode != "OFF" else 0
    ops = base_ops + 2 * (labels - (cover["labels"] if mode != "OFF" else 0))
    if hit is None:
        return scored({"identified": True, "abstained": False, "detected": False,
                       "labels": labels, "ops": ops, "status": "no_witness",
                       "fn": (lambda x: sum(x)), "cover_detected": cd,
                       "cover_identified": ci}, task)
    axis, witness = hit
    cross = [witness] if axis == "len" else [1] * witness
    labels += 1
    ops += 2
    if _div(task, cross):
        return {"identified": False, "correct_hidden": False, "correct_audit": False,
                "correct": False, "false_commit": False, "abstained": True, "detected": True,
                "labels": labels, "ops": ops, "status": "axis_ambiguous",
                "cover_detected": cd, "cover_identified": ci, "overfit": False}
    a, b, n, fn = synthesize(task, axis, witness)
    labels += n
    ops += 2 * n
    return scored({"identified": True, "abstained": False, "detected": True, "labels": labels,
                   "ops": ops, "status": "synthesized", "axis": axis, "lo": a, "hi": b,
                   "fn": fn, "cover_detected": cd, "cover_identified": ci,
                   "sweep_pos": pos}, task)


def arms_for(t, seed, axis, w, i, a, b, pol, pats, orders, sweeps):
    arms = {}
    for s in (4, 8, 16):
        arms["EXIT%d" % s] = evaluate(t, pol, pats, orders["ESC%d" % s], "EXIT")
        arms["FALL%d" % s] = evaluate(t, pol, pats, orders["ESC%d" % s], "FALL")
        arms["OFF%d" % s] = evaluate(t, pol, pats, orders["ESC%d" % s], "OFF")
    arms["FALL_CURRENT"] = evaluate(t, pol, pats, orders["CURRENT"], "FALL")
    ro = rand_order(seed, axis, w, i, sweeps)
    arms["RAND8"] = evaluate(t, pol, pats, ro, "FALL")
    ok = all((lambda x: sum(x) + (1 if ((a <= len(x) <= b) if axis == "len"
                                        else (a <= max((abs(v) for v in x), default=0) <= b))
                                  else 0))(x) == y for x, y in t["hidden"])
    nk = all(sum(x) == y for x, y in t["hidden"])
    arms["ORACLE"] = {"identified": True, "correct": ok, "correct_hidden": ok,
                      "correct_audit": True, "false_commit": not ok, "abstained": False,
                      "detected": True, "labels": 0, "ops": 0, "status": "oracle",
                      "overfit": False}
    arms["NORMAL"] = {"identified": True, "correct": nk, "correct_hidden": nk,
                      "correct_audit": True, "false_commit": not nk, "abstained": False,
                      "detected": False, "labels": 0, "ops": 0, "status": "normal",
                      "overfit": False}
    arms["ABSTAIN_ALL"] = {"identified": False, "correct": False, "correct_hidden": False,
                           "correct_audit": False, "false_commit": False, "abstained": True,
                           "detected": False, "labels": 0, "ops": 0,
                           "status": "abstain_all", "overfit": False}
    return arms


def control_arms(t, pol, pats, orders):
    nk = all(sum(x) == y for x, y in t["hidden"])
    return {"EXIT8": evaluate(t, pol, pats, orders["ESC8"], "EXIT"),
            "FALL8": evaluate(t, pol, pats, orders["ESC8"], "FALL"),
            "FALL16": evaluate(t, pol, pats, orders["ESC16"], "FALL"),
            "OFF8": evaluate(t, pol, pats, orders["ESC8"], "OFF"),
            "OFF16": evaluate(t, pol, pats, orders["ESC16"], "OFF"),
            "FALL_CURRENT": evaluate(t, pol, pats, orders["CURRENT"], "FALL"),
            "ABSTAIN_ALL": {"identified": False, "correct": False, "correct_hidden": False,
                            "correct_audit": False, "false_commit": False,
                            "abstained": True, "detected": False, "labels": 0, "ops": 0,
                            "status": "abstain_all", "overfit": False},
            "NORMAL": {"identified": True, "correct": nk, "correct_hidden": nk,
                       "correct_audit": True, "false_commit": not nk, "abstained": False,
                       "detected": False, "labels": 0, "ops": 0, "status": "normal",
                       "overfit": False}}


def summarise(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows if a in r["arms"]]
        if not rs:
            continue
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(1.0 if r["correct"] else 0.0 for r in rs), 6),
                  "solve_hidden": round(st.fmean(1.0 if r["correct_hidden"] else 0.0
                                                 for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(1.0 if r["abstained"] else 0.0 for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "overfit": round(st.fmean(1.0 if r.get("overfit") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def main():
    res = json.loads((HERE / "LATTICE5_RESULTS.json").read_text())
    pre = json.loads((HERE / "LATTICE5_PREREGISTRATION.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        same = (abs(got - want) <= max(1e-6, 1e-6 * abs(want))
                if isinstance(want, float) else got == want)
        if not same:
            fails.append(f"{name}: got {got!r} want {want!r}")

    check("prereg sha", res["prereg_sha256"],
          hashlib.sha256((HERE / "LATTICE5_PREREGISTRATION.json").read_bytes()).hexdigest())
    check("seeds match prereg", seeds, pre["test_seeds"])
    check("audit size", res["audit_inputs"], 52)
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    orders, sweeps = build_orders()
    check("sweep sizes", res["sweep_sizes"],
          {str(s): {"len": sum(1 for a, _ in sweeps[s] if a == "len"),
                    "mag": sum(1 for a, _ in sweeps[s] if a == "mag")} for s in sweeps})

    by = {(r["seed"], r["group"], r["axis"], r["width"], r["i"]): r
          for r in res["raw_rows"]}
    rows = []
    i = 0
    for s in seeds:
        for axis in AXES:
            for w in WIDTHS:
                for j in range(PER):
                    rng = random.Random(f"lattice5|{s}|{axis}|{w}|{j}")
                    a, b = sample_band(rng, axis, w)
                    t = O.build_task(family(axis, a, b), task_seed(s, axis, w, j))
                    got = by[(s, "BAND", axis, w, j)]
                    check(f"band {s}:{axis}:{w}:{j}", (got["a"], got["b"]), (a, b))
                    arms = arms_for(t, s, axis, w, j, a, b, pol, pats, orders, sweeps)
                    rows.append({"seed": s, "group": "BAND", "axis": axis, "width": w,
                                 "i": j, "arms": arms})
                    for arm, h in arms.items():
                        for f in ("identified", "correct_hidden", "correct_audit", "correct",
                                  "false_commit", "abstained", "detected", "labels", "ops",
                                  "status", "overfit", "axis", "lo", "hi", "sweep_pos",
                                  "cover_detected", "cover_identified"):
                            check(f"row {s}:{axis}:{w}:{j} {arm} {f}",
                                  h.get(f), got["arms"][arm].get(f))
        for j in range(PER):
            for grp, fam in (("HEAD", M.head_only()), ("COIN", M.coincident())):
                t = O.build_task(fam, task_seed(s, grp.lower(), 0, j))
                got = by[(s, grp, "none", 0, j)]
                arms = control_arms(t, pol, pats, orders)
                rows.append({"seed": s, "group": grp, "axis": "none", "width": 0, "i": j,
                             "arms": arms})
                for arm, h in arms.items():
                    for f in ("identified", "correct", "correct_hidden", "correct",
                              "false_commit", "abstained", "labels", "ops", "status",
                              "overfit"):
                        check(f"{grp} {s}:{j} {arm} {f}", h.get(f),
                              got["arms"][arm].get(f))
        i += 1
        print("replayed seed", i, "/", len(seeds), flush=True)

    cells = {f"{ax}_w{w}": summarise([r for r in rows if r["group"] == "BAND"
                                      and r["axis"] == ax and r["width"] == w], ARMS)
             for ax in AXES for w in WIDTHS}
    head = summarise([r for r in rows if r["group"] == "HEAD"], ARMS)
    coin = summarise([r for r in rows if r["group"] == "COIN"], ARMS)
    for k in cells:
        for a in cells[k]:
            if a == "n":
                continue
            for f, want in cells[k][a].items():
                check(f"agg {k} {a} {f}", res["cells"][k][a][f], want)
    for g, v in (("head", head), ("coin", coin)):
        for a in v:
            if a == "n":
                continue
            for f, want in v[a].items():
                check(f"agg {g} {a} {f}", res[g][a][f], want)

    h1 = all(cells[f"{ax}_w{w}"]["FALL%d" % s]["solve"] >= 0.95 and
             cells[f"{ax}_w{w}"]["FALL%d" % s]["false_rate"] <= 0.05
             for s in (4, 8, 16) for ax in AXES for w in WIDTHS if w >= s - 1)
    f8 = st.fmean(cells[f"{ax}_w1"]["FALL8"]["false_rate"] for ax in AXES)
    f16 = st.fmean(cells[f"{ax}_w1"]["FALL16"]["false_rate"] for ax in AXES)
    h2 = f8 >= 0.50 and f16 >= 0.50
    h3 = all(coin[a]["false_rate"] >= 0.95 and coin[a]["overfit"] >= 0.90
             for a in ("FALL8", "FALL16", "OFF8", "OFF16"))
    h4 = (head["FALL8"]["solve"] >= 0.95 and head["FALL8"]["false_rate"] <= 0.01 and
          head["EXIT8"]["solve"] >= 0.95)
    h5 = all(abs(st.fmean(cells[f"{ax}_w{w}"]["FALL%d" % s]["solve"] -
                          cells[f"{ax}_w{w}"]["OFF%d" % s]["solve"]
                          for ax in AXES for w in WIDTHS if w >= s - 1)) <= 0.05
             for s in (4, 8, 16))
    h6 = (all(cells[f"{ax}_w{w}"]["ORACLE"]["solve"] >= 0.95 for ax in AXES for w in WIDTHS)
          and all(cells[f"{ax}_w{w}"]["NORMAL"]["false_rate"] >= 0.90
                  for ax in AXES for w in WIDTHS)
          and all(cells[f"{ax}_w{w}"]["ABSTAIN_ALL"]["solve"] == 0.0 and
                  cells[f"{ax}_w{w}"]["ABSTAIN_ALL"]["false_rate"] == 0.0
                  for ax in AXES for w in WIDTHS))
    verdict = ("FALLTHROUGH_REPAIR_SUPPORTED" if all([h1, h2, h3, h4, h5, h6])
               else "NOT_SUPPORTED")
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5), ("H6", h6),
                     ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent fallthrough replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
