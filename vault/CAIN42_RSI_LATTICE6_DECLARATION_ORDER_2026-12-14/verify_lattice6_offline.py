#!/usr/bin/env python3
"""Independent replay verifier for RSI-LATTICE-6 (declaration order).

Reimplements the certified probe set, the five orders, the shuffled control, task sampling,
the FALL evaluation, audit scoring, prior-weighted labels, the declared prediction table and
every verdict.  Sealed modules are imported read-only.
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
PER = 8
AXES = ("len", "mag")
LEN_MAX, MAG_MAX = 128, 1030
REORDER = list(G.REORDER)
ARMS = ("FINE", "C4", "C8", "C16", "C32", "RANDOM", "ORACLE", "NORMAL", "ABSTAIN_ALL")
PRIORS = {
    "narrow": {1: 0.60, 3: 0.30, 8: 0.08, 20: 0.02},
    "balanced": {1: 0.25, 3: 0.25, 8: 0.25, 20: 0.25},
    "wide": {1: 0.05, 3: 0.10, 8: 0.25, 20: 0.60},
    "gapped": {1: 0.00, 3: 0.00, 8: 0.50, 20: 0.50},
}
COVER_LABELS, SYNTH_LABELS = 2, 20

AUDIT = []
for _L in (1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 24, 32, 40, 56, 64, 80, 96, 112, 128,
           150, 200, 256):
    AUDIT.append([1] * _L)
for _m in (1, 2, 3, 4, 5, 7, 9, 17, 33, 65, 129, 257, 513, 1030, 2050):
    AUDIT.append([_m])
    AUDIT.append([-_m])


def sweep(s, axis):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    return [(axis, v) for v in range(s, hi + 1, s)]


def order_from_stages(stages):
    out = list(REORDER)
    seen = set(out)
    for s in stages:
        for p in sweep(s, "len") + sweep(s, "mag"):
            if p not in seen:
                out.append(p)
                seen.add(p)
    return out


def build_orders():
    return {"FINE": order_from_stages([2]),
            "C4": order_from_stages([4, 2]),
            "C8": order_from_stages([8, 4, 2]),
            "C16": order_from_stages([16, 8, 4, 2]),
            "C32": order_from_stages([32, 16, 8, 4, 2])}


def random_order(seed, prior, axis, w, i, fine):
    rng = random.Random(f"lattice6|rand|{prior}|{seed}|{axis}|{w}|{i}")
    tail = fine[len(REORDER):]
    rng.shuffle(tail)
    return list(REORDER) + tail


def sample_band(rng, axis, w):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    a = rng.randint(2, hi - w)
    return a, a + w


def task_seed(seed, prior_idx, axis, w, i):
    return (seed * 1000000 + prior_idx * 100000 + (0 if axis == "len" else 5) * 10000
            + w * 100 + i)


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


def evaluate(task, pol, pats, order):
    cover = L.evaluate_dp(task, pol, pats, R=4)
    labels, ops = cover["labels"], cover["ops"]
    if cover["detected"] and cover["identified"]:
        committed = cover.get("committed") or (None, None)
        return scored({"identified": True, "abstained": False, "detected": True,
                       "labels": labels, "ops": ops, "status": "cover_identified",
                       "fn": committed[1]}, task)
    hit, pos = None, None
    for j, (a, v) in enumerate(order):
        labels += 1
        if _probe(task, a, v):
            hit, pos = (a, v), j + 1
            break
    if hit is None:
        return scored({"identified": True, "abstained": False, "detected": False,
                       "labels": labels, "ops": ops + 2 * (labels - cover["labels"]),
                       "status": "no_witness", "fn": (lambda x: sum(x))}, task)
    axis, witness = hit
    cross = [witness] if axis == "len" else [1] * witness
    labels += 1
    if _div(task, cross):
        return {"identified": False, "correct_hidden": False, "correct_audit": False,
                "correct": False, "false_commit": False, "abstained": True, "detected": True,
                "labels": labels, "ops": ops + 2 * (labels - cover["labels"]),
                "status": "axis_ambiguous", "overfit": False, "sweep_pos": pos}
    a, b, n, fn = synthesize(task, axis, witness)
    labels += n
    return scored({"identified": True, "abstained": False, "detected": True, "labels": labels,
                   "ops": ops + 2 * (labels - cover["labels"]), "status": "synthesized",
                   "axis": axis, "lo": a, "hi": b, "fn": fn, "sweep_pos": pos}, task)


def sum_cells(rows, arms=ARMS):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows if a in r["arms"]]
        if not rs:
            continue
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(1.0 if r["correct"] else 0.0 for r in rs), 6),
                  "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(1.0 if r["abstained"] else 0.0 for r in rs), 6),
                  "overfit": round(st.fmean(1.0 if r.get("overfit") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def weighted_labels(rows, prior):
    weights = PRIORS[prior]
    tot_w = sum(weights.values())
    out = {}
    for arm in ARMS:
        s = 0.0
        for w, p in weights.items():
            if p <= 0:
                continue
            cells = [r for r in rows if r["prior"] == prior and r["width"] == w]
            s += p * st.fmean(r["arms"][arm]["labels"] for r in cells)
        out[arm] = round(s / tot_w, 3)
    return out


def predicted(orders, prior):
    weights = PRIORS[prior]
    tot_w = sum(weights.values())
    out = {}
    for name, order in orders.items():
        acc = 0.0
        for w, p in weights.items():
            if p <= 0:
                continue
            for axis in AXES:
                hi = LEN_MAX if axis == "len" else MAG_MAX
                pos = []
                for a in range(2, hi - w + 1):
                    hit = None
                    for j, (x, v) in enumerate(order):
                        if x == axis and a <= v <= a + w:
                            hit = j + 1
                            break
                    pos.append(hit)
                labs = [COVER_LABELS + h + SYNTH_LABELS for h in pos if h is not None]
                miss = sum(1 for h in pos if h is None) / len(pos)
                mean = (st.fmean(labs) if labs else 0.0) * (1 - miss) + \
                       (COVER_LABELS + len(order)) * miss
                acc += p * 0.5 * mean
        out[name] = round(acc / tot_w, 3)
    return out


def main():
    res = json.loads((HERE / "LATTICE6_RESULTS.json").read_text())
    pre = json.loads((HERE / "LATTICE6_PREREGISTRATION.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        same = (abs(got - want) <= max(1e-6, 1e-6 * abs(want))
                if isinstance(want, float) else got == want)
        if not same:
            fails.append(f"{name}: got {got!r} want {want!r}")

    check("prereg sha", res["prereg_sha256"],
          hashlib.sha256((HERE / "LATTICE6_PREREGISTRATION.json").read_bytes()).hexdigest())
    check("seeds", seeds, pre["test_seeds"])
    check("audit size", res["audit_inputs"], 52)
    orders = build_orders()
    fine = orders["FINE"]
    check("probe set size", res["probe_set_size"], len(fine))
    pred = {p: predicted(orders, p) for p in PRIORS}
    for p in PRIORS:
        check(f"prediction {p}", pre["predictions"][p], pred[p])

    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior_w = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                         "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior_w, pats, R=4)
    by = {(r["seed"], r["prior"], r["axis"], r["width"], r["i"]): r
          for r in res["raw_rows"]}
    cby = {(r["seed"], r["group"], r["i"]): r for r in res["control_rows"]}
    rows, ctrl = [], []
    for s in seeds:
        for pidx, (prior, weights) in enumerate(PRIORS.items()):
            support = [w for w, p in weights.items() if p > 0]
            for axis in AXES:
                for w in support:
                    for i in range(PER):
                        rng = random.Random(f"lattice6|{prior}|{s}|{axis}|{w}|{i}")
                        a, b = sample_band(rng, axis, w)
                        t = O.build_task(M.len_band(a, b) if axis == "len"
                                         else M.mag_band(a, b),
                                         task_seed(s, pidx, axis, w, i))
                        t["_a"], t["_b"] = a, b
                        got = by[(s, prior, axis, w, i)]
                        check(f"band {s}:{prior}:{axis}:{w}:{i}",
                              (got["a"], got["b"]), (a, b))
                        arms = {}
                        for name in ("FINE", "C4", "C8", "C16", "C32"):
                            arms[name] = evaluate(t, pol, pats, orders[name])
                        arms["RANDOM"] = evaluate(t, pol, pats,
                                                  random_order(s, prior, axis, w, i, fine))
                        ok = all((lambda x: sum(x) + (1 if ((a <= len(x) <= b)
                                                            if axis == "len"
                                                            else (a <= max((abs(v) for v in x),
                                                                           default=0) <= b))
                                                      else 0))(x) == y
                                 for x, y in t["hidden"])
                        nk = all(sum(x) == y for x, y in t["hidden"])
                        arms["ORACLE"] = {"identified": True, "correct": ok,
                                          "correct_hidden": ok, "correct_audit": True,
                                          "false_commit": not ok, "abstained": False,
                                          "detected": True, "labels": 0, "ops": 0,
                                          "status": "oracle", "overfit": False}
                        arms["NORMAL"] = {"identified": True, "correct": nk,
                                          "correct_hidden": nk, "correct_audit": True,
                                          "false_commit": not nk, "abstained": False,
                                          "detected": False, "labels": 0, "ops": 0,
                                          "status": "normal", "overfit": False}
                        arms["ABSTAIN_ALL"] = {"identified": False, "correct": False,
                                               "correct_hidden": False,
                                               "correct_audit": False, "false_commit": False,
                                               "abstained": True, "detected": False,
                                               "labels": 0, "ops": 0, "status": "abstain_all",
                                               "overfit": False}
                        rec = {"seed": s, "prior": prior, "axis": axis, "width": w,
                               "i": i, "arms": arms}
                        for arm, h in arms.items():
                            for f in ("identified", "correct_hidden", "correct_audit",
                                      "correct", "false_commit", "abstained", "detected",
                                      "labels", "ops", "status", "overfit", "sweep_pos"):
                                check(f"row {s}:{prior}:{axis}:{w}:{i} {arm} {f}",
                                      h.get(f), got["arms"][arm].get(f))
                        rows.append(rec)
        for i in range(PER):
            for grp, fam in (("HEAD", M.head_only()), ("COIN", M.coincident())):
                t = O.build_task(fam, task_seed(s, 9, grp.lower(), 0, i))
                got = cby[(s, grp, i)]
                arms = {name: evaluate(t, pol, pats, orders[name])
                        for name in ("FINE", "C8", "C32")}
                nk = all(sum(x) == y for x, y in t["hidden"])
                arms["NORMAL"] = {"identified": True, "correct": nk, "correct_hidden": nk,
                                  "correct_audit": True, "false_commit": not nk,
                                  "abstained": False, "detected": False, "labels": 0, "ops": 0,
                                  "status": "normal", "overfit": False}
                arms["ABSTAIN_ALL"] = {"identified": False, "correct": False,
                                       "correct_hidden": False, "correct_audit": False,
                                       "false_commit": False, "abstained": True,
                                       "detected": False, "labels": 0, "ops": 0,
                                       "status": "abstain_all", "overfit": False}
                rec = {"seed": s, "group": grp, "i": i, "arms": arms}
                for arm, h in arms.items():
                    for f in ("identified", "correct", "correct_hidden", "correct",
                              "false_commit", "abstained", "labels", "ops", "status",
                              "overfit"):
                        check(f"{grp} {s}:{i} {arm} {f}", h.get(f),
                              got["arms"][arm].get(f))
                ctrl.append(rec)
        print("replayed seed", s, flush=True)

    cells = {f"{p}_{ax}_w{w}": sum_cells([r for r in rows if r["prior"] == p
                                          and r["axis"] == ax and r["width"] == w])
             for p in PRIORS for ax in AXES for w in PRIORS[p] if PRIORS[p][w] > 0}
    for k in cells:
        for a in cells[k]:
            if a == "n":
                continue
            for f, want in cells[k][a].items():
                check(f"agg {k} {a} {f}", res["cells"][k][a][f], want)
    wl = {p: weighted_labels(rows, p) for p in PRIORS}
    for p in PRIORS:
        check(f"weighted {p}", res["weighted_labels"][p], wl[p])
    head = sum_cells([r for r in ctrl if r["group"] == "HEAD"])
    coin = sum_cells([r for r in ctrl if r["group"] == "COIN"])
    h1 = all(cells[k][a]["solve"] >= 0.999 and cells[k][a]["false_rate"] == 0.0
             for k in cells for a in ("FINE", "C4", "C8", "C16", "C32", "RANDOM"))
    h2 = wl["wide"]["C32"] <= 0.60 * wl["wide"]["FINE"]
    h3 = all(wl[p]["C32"] <= 1.15 * min(wl[p][a] for a in ("FINE", "C4", "C8", "C16", "C32"))
             for p in PRIORS)
    ratios = {p: {a: round(wl[p][a] / wl[p]["FINE"], 4) for a in wl[p]} for p in PRIORS}
    pr = {p: {a: round(pred[p][a] / pred[p]["FINE"], 4) for a in pred[p]} for p in PRIORS}
    err = {p: {a: round(abs(pr[p][a] - ratios[p][a]), 4)
               for a in ("FINE", "C4", "C8", "C16", "C32")} for p in PRIORS}
    h4 = max(v for p in err for v in err[p].values()) <= 0.10
    h5 = wl["wide"]["RANDOM"] >= 1.10 * wl["wide"]["C32"]
    h6 = (head["FINE"]["solve"] >= 0.99 and
          coin["C32"]["false_rate"] >= 0.95 and coin["C32"]["overfit"] >= 0.90 and
          all(cells[k]["ORACLE"]["solve"] >= 0.99 for k in cells) and
          all(cells[k]["NORMAL"]["false_rate"] >= 0.95 for k in cells))
    verdict = ("COARSE_TO_FINE_SUPPORTED" if all([h1, h2, h3, h4, h5, h6])
               else "NOT_SUPPORTED")
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent declaration-order replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows) + len(ctrl),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows + ctrl),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
