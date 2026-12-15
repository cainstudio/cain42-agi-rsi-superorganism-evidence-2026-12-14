#!/usr/bin/env python3
"""Independent replay verifier for RSI-LATTICE-4 (confirmatory attempt).

Reimplements band sampling, declaration orders, the compute-matched random decoration,
declared-range synthesis, all 12 arms and every aggregate.  Sealed modules (label_bound,
observability_limit, multi_axis, tiered_gate, scaled_axis) are imported read-only.
"""
from __future__ import annotations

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
ARMS = ("CURRENT", "ESC2", "ESC4", "ESC8", "ESC16", "RAND8", "ESC8_CAP",
        "REFUSE", "ESC8_ABSTAIN", "ABSTAIN_ALL", "ORACLE", "NORMAL")


def sweep(s, axis):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    have = {v for a, v in REORDER if a == axis}
    return [(axis, v) for v in range(s, hi + 1, s) if v not in have]


def build_orders():
    orders = {"CURRENT": list(REORDER), "REFUSE": list(REORDER),
              "ESC8_ABSTAIN": list(REORDER)}
    sweeps = {}
    for s in (2, 4, 8, 16):
        sw = sweep(s, "len") + sweep(s, "mag")
        sweeps[s] = sw
        orders["ESC%d" % s] = list(REORDER) + sw
    orders["ESC8_CAP"] = list(orders["ESC8"])
    return orders, sweeps


def rand_order(seed, axis, w, i, sweeps):
    rng = random.Random(f"lattice4|rand8|{seed}|{axis}|{w}|{i}")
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


def synthesize(task, axis, witness, mode):
    if axis == "len":
        a, b, n = S._search(task, 1, witness, lambda L: _div(task, [1] * L), LEN_MAX)
        return a, b, n, (lambda x, _a=a, _b=b: sum(x) + (1 if _a <= len(x) <= _b else 0))
    maxv = min(S.FIXED_MAXV, 2 * witness + 2) if mode == "cap" else MAG_MAX
    a, b, n = S._search(task, 1, witness, lambda V: _div(task, [V]), maxv)
    return a, b, n, (lambda x, _a=a, _b=b:
                     sum(x) + (1 if _a <= max((abs(v) for v in x), default=0) <= _b else 0))


def evaluate(task, pol, pats, order, k, policy="commit", synth_mode="declared"):
    cover = L.evaluate_dp(task, pol, pats, R=4)
    if cover["detected"]:
        return {"identified": cover["identified"], "correct": cover["correct"],
                "false_commit": cover["false_commit"], "abstained": cover["abstained"],
                "detected": True, "labels": cover["labels"], "ops": cover["ops"],
                "status": "cover", "axis": None, "sweep_pos": None}
    labels = cover["labels"]
    hit, pos = None, None
    for j in range(min(k, len(order))):
        a, v = order[j]
        labels += 1
        if _probe(task, a, v):
            hit, pos = (a, v), j + 1
            break
    ops = cover["ops"] + 2 * (labels - cover["labels"])
    if hit is None:
        if policy == "abstain":
            return {"identified": False, "correct": False, "false_commit": False,
                    "abstained": True, "detected": False, "labels": labels, "ops": ops,
                    "status": "refused", "axis": None, "sweep_pos": None}
        ok = all(sum(x) == y for x, y in task["hidden"])
        return {"identified": True, "correct": ok, "false_commit": not ok,
                "abstained": False, "detected": False, "labels": labels, "ops": ops,
                "status": "no_witness_within_k", "axis": None, "sweep_pos": None}
    axis, witness = hit
    cross = [witness] if axis == "len" else [1] * witness
    labels += 1
    if _div(task, cross):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "detected": True, "labels": labels,
                "ops": cover["ops"] + 2 * (labels - cover["labels"]),
                "status": "axis_ambiguous", "axis": None, "sweep_pos": pos}
    a, b, n, fn = synthesize(task, axis, witness, synth_mode)
    labels += n
    ok = all(fn(x) == y for x, y in task["hidden"])
    return {"identified": True, "correct": ok, "false_commit": not ok,
            "abstained": False, "detected": True, "labels": labels,
            "ops": cover["ops"] + 2 * (labels - cover["labels"]),
            "status": "synthesized", "axis": axis, "lo": a, "hi": b, "sweep_pos": pos}


def arms_for(t, seed, axis, w, i, a, b, pol, pats, orders, sweeps):
    arms = {}
    arms["CURRENT"] = evaluate(t, pol, pats, orders["CURRENT"], len(orders["CURRENT"]))
    for s in (2, 4, 8, 16):
        o = orders["ESC%d" % s]
        arms["ESC%d" % s] = evaluate(t, pol, pats, o, len(o))
    ro = rand_order(seed, axis, w, i, sweeps)
    arms["RAND8"] = evaluate(t, pol, pats, ro, len(ro))
    o8 = orders["ESC8"]
    arms["ESC8_CAP"] = evaluate(t, pol, pats, o8, len(o8), synth_mode="cap")
    arms["REFUSE"] = evaluate(t, pol, pats, orders["REFUSE"], len(orders["REFUSE"]),
                              policy="abstain")
    arms["ESC8_ABSTAIN"] = evaluate(t, pol, pats, o8, len(o8), policy="abstain")
    arms["ABSTAIN_ALL"] = {"identified": False, "correct": False, "false_commit": False,
                           "abstained": True, "detected": False, "labels": 0, "ops": 0,
                           "status": "abstain_all", "axis": None, "sweep_pos": None}
    oracle = (lambda x, _ax=axis, _a=a, _b=b:
              sum(x) + (1 if ((_a <= len(x) <= _b) if _ax == "len"
                              else (_a <= max((abs(v) for v in x), default=0) <= _b)) else 0))
    ok = all(oracle(x) == y for x, y in t["hidden"])
    nk = all(sum(x) == y for x, y in t["hidden"])
    arms["ORACLE"] = {"identified": True, "correct": ok, "false_commit": not ok,
                      "abstained": False, "detected": True, "labels": 0, "ops": 0,
                      "status": "oracle", "axis": axis, "sweep_pos": None}
    arms["NORMAL"] = {"identified": True, "correct": nk, "false_commit": not nk,
                      "abstained": False, "detected": False, "labels": 0, "ops": 0,
                      "status": "normal", "axis": None, "sweep_pos": None}
    return arms


def control_arms(t, pol, pats, orders):
    nk = all(sum(x) == y for x, y in t["hidden"])
    return {"CURRENT": evaluate(t, pol, pats, orders["CURRENT"], len(orders["CURRENT"])),
            "ESC8": evaluate(t, pol, pats, orders["ESC8"], len(orders["ESC8"])),
            "ESC16": evaluate(t, pol, pats, orders["ESC16"], len(orders["ESC16"])),
            "REFUSE": evaluate(t, pol, pats, orders["REFUSE"], len(orders["REFUSE"]),
                               policy="abstain"),
            "ESC8_ABSTAIN": evaluate(t, pol, pats, orders["ESC8"], len(orders["ESC8"]),
                                     policy="abstain"),
            "ABSTAIN_ALL": {"identified": False, "correct": False, "false_commit": False,
                            "abstained": True, "detected": False, "labels": 0, "ops": 0,
                            "status": "abstain_all", "axis": None, "sweep_pos": None},
            "NORMAL": {"identified": True, "correct": nk, "false_commit": not nk,
                       "abstained": False, "detected": False, "labels": 0, "ops": 0,
                       "status": "normal", "axis": None, "sweep_pos": None}}


def summarise(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows if a in r["arms"]]
        if not rs:
            continue
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(1.0 if r["correct"] else 0.0 for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(1.0 if r["abstained"] else 0.0 for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def main():
    res = json.loads((HERE / "LATTICE4_RESULTS.json").read_text())
    pre = json.loads((HERE / "LATTICE4_PREREGISTRATION.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        same = (abs(got - want) <= max(1e-6, 1e-6 * abs(want))
                if isinstance(want, float) else got == want)
        if not same:
            fails.append(f"{name}: got {got!r} want {want!r}")

    check("prereg sha", res["prereg_sha256"],
          __import__("hashlib").sha256(
              (HERE / "LATTICE4_PREREGISTRATION.json").read_bytes()).hexdigest())
    check("seeds match prereg", seeds, pre["test_seeds"])
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    orders, sweeps = build_orders()
    check("sweep sizes", res["sweep_sizes"],
          {str(s): {"len": sum(1 for a, _ in sweeps[s] if a == "len"),
                    "mag": sum(1 for a, _ in sweeps[s] if a == "mag")} for s in sweeps})
    check("order CURRENT", pre["orders"]["CURRENT"], [list(p) for p in orders["CURRENT"]])

    by = {(r["seed"], r["group"], r["axis"], r["width"], r["i"]): r
          for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for axis in AXES:
            for w in WIDTHS:
                for i in range(PER):
                    rng = random.Random(f"lattice4|{s}|{axis}|{w}|{i}")
                    a, b = sample_band(rng, axis, w)
                    t = O.build_task(family(axis, a, b), task_seed(s, axis, w, i))
                    got = by[(s, "BAND", axis, w, i)]
                    check(f"band {s}:{axis}:{w}:{i}", (got["a"], got["b"]), (a, b))
                    arms = arms_for(t, s, axis, w, i, a, b, pol, pats, orders, sweeps)
                    rec = {"seed": s, "group": "BAND", "axis": axis, "width": w, "i": i,
                           "arms": arms}
                    for arm, h in arms.items():
                        for f in ("identified", "correct", "false_commit", "abstained",
                                  "detected", "labels", "ops", "status", "axis", "sweep_pos"):
                            check(f"row {s}:{axis}:{w}:{i} {arm} {f}",
                                  h.get(f), got["arms"][arm].get(f))
                    rows.append(rec)
        for i in range(PER):
            t = O.build_task(M.head_only(), task_seed(s, "head", 0, i))
            got = by[(s, "HEAD", "none", 0, i)]
            arms = control_arms(t, pol, pats, orders)
            rec = {"seed": s, "group": "HEAD", "axis": "none", "width": 0, "i": i,
                   "arms": arms}
            for arm, h in arms.items():
                for f in ("identified", "correct", "false_commit", "abstained", "labels",
                          "ops", "status"):
                    check(f"head {s}:{i} {arm} {f}", h.get(f),
                          got["arms"][arm].get(f))
            rows.append(rec)
        for i in range(PER):
            t = O.build_task(M.coincident(), task_seed(s, "coin", 0, i))
            got = by[(s, "COIN", "none", 0, i)]
            arms = control_arms(t, pol, pats, orders)
            rec = {"seed": s, "group": "COIN", "axis": "none", "width": 0, "i": i,
                   "arms": arms}
            for arm, h in arms.items():
                for f in ("identified", "correct", "false_commit", "abstained", "labels",
                          "ops", "status"):
                    check(f"coin {s}:{i} {arm} {f}", h.get(f), got["arms"][arm].get(f))
            rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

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

    h1 = True
    for s in (2, 4, 8, 16):
        for ax in AXES:
            for w in WIDTHS:
                if w < s - 1:
                    continue
                c = cells[f"{ax}_w{w}"]["ESC%d" % s]
                h1 = h1 and c["solve"] >= 0.90 and c["false_rate"] <= 0.05
    f8 = st.fmean(cells[f"{ax}_w1"]["ESC8"]["false_rate"] for ax in AXES)
    f16 = st.fmean(cells[f"{ax}_w1"]["ESC16"]["false_rate"] for ax in AXES)
    h2 = f8 >= 0.50 and f16 >= 0.50
    deltas = [cells[f"{ax}_w8"]["ESC8"]["solve"] - cells[f"{ax}_w8"]["RAND8"]["solve"]
              for ax in AXES]
    h3 = st.fmean(deltas) >= 0.15
    band = [r for r in rows if r["group"] == "BAND"]
    ref_false = st.fmean(1.0 if r["arms"]["REFUSE"]["false_commit"] else 0.0 for r in band)
    abs_false = st.fmean(1.0 if r["arms"]["ESC8_ABSTAIN"]["false_commit"] else 0.0 for r in band)
    h4 = (ref_false == 0.0 and abs_false == 0.0 and head["REFUSE"]["solve"] <= 0.05 and
          head["ESC8_ABSTAIN"]["solve"] <= 0.05 and head["CURRENT"]["solve"] >= 0.95)
    cap = [cells[f"{ax}_w{w}"]["ESC8"]["solve"] - cells[f"{ax}_w{w}"]["ESC8_CAP"]["solve"]
           for ax in AXES for w in WIDTHS]
    h5 = abs(st.fmean(cap)) <= 0.05
    h6 = (all(cells[f"{ax}_w{w}"]["ORACLE"]["solve"] >= 0.95 for ax in AXES for w in WIDTHS)
          and all(cells[f"{ax}_w{w}"]["NORMAL"]["false_rate"] >= 0.90
                  for ax in AXES for w in WIDTHS)
          and coin["ESC16"]["false_rate"] >= 0.90
          and all(cells[f"{ax}_w{w}"]["ABSTAIN_ALL"]["solve"] == 0.0 and
                  cells[f"{ax}_w{w}"]["ABSTAIN_ALL"]["false_rate"] == 0.0
                  for ax in AXES for w in WIDTHS))
    verdict = ("CERTIFIED_ESCALATION_SUPPORTED" if all([h1, h2, h3, h4, h6])
               else "NOT_SUPPORTED")
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5), ("H6", h6),
                     ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent certified-escalation replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
