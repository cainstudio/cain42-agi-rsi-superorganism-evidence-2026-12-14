#!/usr/bin/env python3
"""RSI-LATTICE-6 — declaration order: coarse-to-fine on a fixed certified probe set.

LATTICE-5 confirmed that a spacing-s sweep certifies every band of width >= s-1, and that
falling through on cover detection recovers certified cells to 1.000.  The remaining cost is
*where the witness sits in the order*: `len w20` costs 24.7 labels while `mag w20` costs 109.9.

This study keeps the probe SET fixed (the even grid, which certifies every band of width >= 1:
589 probes including REORDER) and varies only its ORDER:

  FINE      ascending even grid (the LATTICE-5 declaration)
  C4/C8/C16/C32   the same set, staged coarse-to-fine from spacing 4/8/16/32
  RANDOM    the same set, uniformly shuffled (compute-matched structural control)

Because the set is identical, every order has the same coverage, the same false rate (0 on every
band width >= 1) and the same solve.  Any difference is pure label efficiency.

Prediction (declared before test, exact enumeration over band positions with declared constants
cover=2, synth=20): coarse-first spends a few cheap probes that can hit wide bands early and
defers the dense grid to narrow/silent cases.  It should cut wide-band labels ~3-4x at a <=8%
penalty on a narrow-band prior.

Cells: 4 declared priors (narrow, balanced, wide, gapped) x 2 axes x their support widths,
8 tasks per width per seed, 12 fresh drand seeds.  Scoring: hidden + the 52-input audit
certificate declared in LATTICE-5.
"""
from __future__ import annotations

import glob
import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_LATTICE6_DECLARATION_ORDER_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-LATTICE-6-DECLARATION-ORDER"
DEV_SEEDS = (99999, 100000, 100001, 100002)
N_TEST = 12
PER = 8
AXES = ("len", "mag")
WIDTHS = (1, 3, 8, 20)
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


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def used_seeds():
    out = set()
    for f in glob.glob(str(REPO / "CAIN42_RSI_*" / "**" / "*PREREGISTRATION.json"),
                       recursive=True):
        try:
            d = json.load(open(f))
            if isinstance(d.get("test_seeds"), list):
                out.update(x for x in d["test_seeds"] if isinstance(x, int))
        except Exception:
            pass
    return out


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
    """LATTICE-5 FALL control flow: cover detection without identification falls through."""
    cover = L.evaluate_dp(task, pol, pats, R=4)
    labels, ops = cover["labels"], cover["ops"]
    if cover["detected"] and cover["identified"]:
        committed = cover.get("committed") or (None, None)
        return scored({"identified": True, "abstained": False, "detected": True,
                       "labels": labels, "ops": ops, "status": "cover_identified",
                       "fn": committed[1], "sweep_pos": None}, task)
    hit, pos = None, None
    for j, (a, v) in enumerate(order):
        labels += 1
        if _probe(task, a, v):
            hit, pos = (a, v), j + 1
            break
    if hit is None:
        return scored({"identified": True, "abstained": False, "detected": False,
                       "labels": labels, "ops": ops + 2 * (labels - cover["labels"]),
                       "status": "no_witness", "fn": (lambda x: sum(x)),
                       "sweep_pos": None}, task)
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


def arms_for(t, seed, prior, axis, w, i, pol, pats, orders, fine):
    arms = {}
    for name in ("FINE", "C4", "C8", "C16", "C32"):
        arms[name] = evaluate(t, pol, pats, orders[name])
    arms["RANDOM"] = evaluate(t, pol, pats, random_order(seed, prior, axis, w, i, fine))
    a, b = t["_a"], t["_b"]
    ok = all((lambda x: sum(x) + (1 if ((a <= len(x) <= b) if axis == "len"
                                        else (a <= max((abs(v) for v in x), default=0) <= b))
                                  else 0))(x) == y for x, y in t["hidden"])
    nk = all(sum(x) == y for x, y in t["hidden"])
    arms["ORACLE"] = {"identified": True, "correct": ok, "correct_hidden": ok,
                      "correct_audit": True, "false_commit": not ok, "abstained": False,
                      "detected": True, "labels": 0, "ops": 0, "status": "oracle",
                      "overfit": False, "sweep_pos": None}
    arms["NORMAL"] = {"identified": True, "correct": nk, "correct_hidden": nk,
                      "correct_audit": True, "false_commit": not nk, "abstained": False,
                      "detected": False, "labels": 0, "ops": 0, "status": "normal",
                      "overfit": False, "sweep_pos": None}
    arms["ABSTAIN_ALL"] = {"identified": False, "correct": False, "correct_hidden": False,
                           "correct_audit": False, "false_commit": False, "abstained": True,
                           "detected": False, "labels": 0, "ops": 0,
                           "status": "abstain_all", "overfit": False, "sweep_pos": None}
    return arms


def run_seed(seed, pol, pats, orders, fine):
    rows = []
    for pidx, (prior, weights) in enumerate(PRIORS.items()):
        support = [w for w, p in weights.items() if p > 0]
        for axis in AXES:
            for w in support:
                for i in range(PER):
                    rng = random.Random(f"lattice6|{prior}|{seed}|{axis}|{w}|{i}")
                    a, b = sample_band(rng, axis, w)
                    t = O.build_task(M.len_band(a, b) if axis == "len" else M.mag_band(a, b),
                                     task_seed(seed, pidx, axis, w, i))
                    t["_a"], t["_b"] = a, b
                    rows.append({"seed": seed, "prior": prior, "axis": axis, "width": w,
                                 "a": a, "b": b, "i": i,
                                 "arms": arms_for(t, seed, prior, axis, w, i, pol, pats,
                                                  orders, fine)})
    return rows


def run_controls(seed, pol, pats, orders, fine):
    rows = []
    for i in range(PER):
        for grp, fam in (("HEAD", M.head_only()), ("COIN", M.coincident())):
            t = O.build_task(fam, task_seed(seed, 9, grp.lower(), 0, i))
            arms = {name: evaluate(t, pol, pats, orders[name])
                    for name in ("FINE", "C8", "C32")}
            nk = all(sum(x) == y for x, y in t["hidden"])
            arms["NORMAL"] = {"identified": True, "correct": nk, "correct_hidden": nk,
                              "correct_audit": True, "false_commit": not nk,
                              "abstained": False, "detected": False, "labels": 0, "ops": 0,
                              "status": "normal", "overfit": False, "sweep_pos": None}
            arms["ABSTAIN_ALL"] = {"identified": False, "correct": False,
                                   "correct_hidden": False, "correct_audit": False,
                                   "false_commit": False, "abstained": True, "detected": False,
                                   "labels": 0, "ops": 0, "status": "abstain_all",
                                   "overfit": False, "sweep_pos": None}
            rows.append({"seed": seed, "group": grp, "i": i, "arms": arms})
    return rows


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
    # per-arm weighted labels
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
    """Exact expected first-hit labels over band positions; declared constants."""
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
                # commit on silence: silent tasks pay the full order
                mean = (st.fmean(labs) if labs else 0.0) * (1 - miss) + \
                       (COVER_LABELS + len(order)) * miss
                acc += p * 0.5 * mean
        out[name] = round(acc / tot_w, 3)
    return out


def verdicts(rows, controls, pred):
    cells = {f"{p}_{ax}_w{w}": sum_cells([r for r in rows if r["prior"] == p
                                          and r["axis"] == ax and r["width"] == w])
             for p in PRIORS for ax in AXES for w in PRIORS[p] if PRIORS[p][w] > 0}
    wl = {p: weighted_labels(rows, p) for p in PRIORS}
    ratios = {p: {a: round(wl[p][a] / wl[p]["FINE"], 4) for a in wl[p]} for p in PRIORS}
    pr = {p: {a: round(pred[p][a] / pred[p]["FINE"], 4) for a in pred[p]} for p in PRIORS}
    ordered = ("FINE", "C4", "C8", "C16", "C32")
    ratio_err = {p: {a: round(abs(pr[p][a] - ratios[p][a]), 4) for a in ordered}
                 for p in PRIORS}
    h1 = all(cells[k][a]["solve"] >= 0.999 and cells[k][a]["false_rate"] == 0.0
             for k in cells for a in ("FINE", "C4", "C8", "C16", "C32", "RANDOM"))
    h2 = wl["wide"]["C32"] <= 0.60 * wl["wide"]["FINE"]
    h3 = all(wl[p]["C32"] <= 1.15 * min(wl[p][a] for a in ("FINE", "C4", "C8", "C16", "C32"))
             for p in PRIORS)
    h4 = max(v for p in ratio_err for v in ratio_err[p].values()) <= 0.10
    h5 = wl["wide"]["RANDOM"] >= 1.10 * wl["wide"]["C32"]
    head = sum_cells([r for r in controls if r["group"] == "HEAD"])
    coin = sum_cells([r for r in controls if r["group"] == "COIN"])
    h6 = (head["FINE"]["solve"] >= 0.99 and
          coin["C32"]["false_rate"] >= 0.95 and coin["C32"]["overfit"] >= 0.90 and
          all(cells[k]["ORACLE"]["solve"] >= 0.99 for k in cells) and
          all(cells[k]["NORMAL"]["false_rate"] >= 0.95 for k in cells))
    verdict = ("COARSE_TO_FINE_SUPPORTED" if all([h1, h2, h3, h4, h5, h6])
               else "NOT_SUPPORTED")
    return cells, wl, ratios, pr, ratio_err, head, coin, {
        "H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6, "VERDICT": verdict,
        "weighted_labels": wl, "ratios": ratios, "predicted_ratios": pr,
        "ratio_error": ratio_err, "max_ratio_error": round(
            max(v for p in ratio_err for v in ratio_err[p].values()), 4)}


def main():
    dev_only = "dev-only" in sys.argv
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "LATTICE6_PREREGISTRATION.json"
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior_w = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                         "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior_w, pats, R=4)
    orders = build_orders()
    fine = orders["FINE"]
    assert len(fine) == 589, len(fine)
    pred = {p: predicted(orders, p) for p in PRIORS}
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows, dev_ctrl = [], []
        for s in DEV_SEEDS:
            dev_rows += run_seed(s, pol, pats, orders, fine)
            dev_ctrl += run_controls(s, pol, pats, orders, fine)
        cells, wl, ratios, pr, err, head, coin, v = verdicts(dev_rows, dev_ctrl, pred)
        dev = {"n": len(dev_rows), "cells": cells, "weighted_labels": wl,
               "ratios": ratios, "verdicts": v,
               "compute": {"task_rows": len(dev_rows) + len(dev_ctrl),
                           "arm_evaluations": sum(len(r["arms"]) for r in dev_rows + dev_ctrl),
                           "model_calls": 0, "external_api_calls": 0}}
        print("DEV", json.dumps({k: v[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6",
                                                   "VERDICT", "max_ratio_error")}), flush=True)
        print("DEV labels", json.dumps(wl), flush=True)
        if dev_only:
            return
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|lattice6|" +
                                              i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_lattice6.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("On a fixed certified probe set, does coarse-to-fine ordering reduce "
                         "expected labels without changing coverage or false commits?"),
            "prior_generation": ("LATTICE-5: certified coverage 1.000 under FALL, but labels "
                                 "depend on witness position (len w20 24.7 vs mag w20 109.9)."),
            "mechanism": ("The even grid (589 probes, covers every band width >= 1) ordered "
                          "ascending (FINE) vs staged coarse-to-fine from 4/8/16/32. Same set, "
                          "same coverage; only the order changes. RANDOM shuffles the same set."),
            "audit_certificate": {"n": len(AUDIT), "inputs": AUDIT,
                                  "note": "Same declared certificate as LATTICE-5."},
            "priors": PRIORS, "cells": "4 priors x 2 axes x support widths x 8 tasks/seed",
            "test_seeds": seeds, "beacon": beacon,
            "predictions": pred,
            "predicted_ratios": {p: {a: round(pred[p][a] / pred[p]["FINE"], 4)
                                     for a in pred[p]} for p in PRIORS},
            "dev_calibration": dev,
            "sample": {"band_tasks": sum(len([w for w, q in PRIORS[p].items() if q > 0])
                                         for p in PRIORS) * len(AXES) * PER * len(seeds),
                       "control_tasks": len(seeds) * PER * 2},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": ("All orders solve 1.000 / false 0.000 on every band cell (same probe "
                       "set, identical certification)"),
                "H2": "On the wide prior, C32 labels <= 0.60x FINE",
                "H3": ("C32 labels <= 1.15x the best order on every prior (near-dominance: "
                       "coarse-first is cheap insurance)"),
                "H4": ("Predicted order/FINE label ratios match measured ratios within 0.10 on "
                       "all 4 priors x 5 orders = 20 predictions"),
                "H5": ("Structure, not permutation: RANDOM labels >= 1.10x C32 on the wide "
                       "prior (10% SESOI)"),
                "H6": ("Controls: HEAD solve >= 0.99; COINCIDENT C32 false >= 0.95 and "
                       "overfit >= 0.90; ORACLE >= 0.99; NORMAL false >= 0.95"),
            },
            "decision_rule": "COARSE_TO_FINE_SUPPORTED iff H1-H6.",
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds; prior-weighted labels; "
                           "prediction check by declared exact enumeration."),
            "compute_limits": {"max_wall_seconds": 2400, "max_tasks": 1800,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Predictions computed from the declared priors before test; fresh "
                          "drand seeds exclude every prior preregistration seed; the probe set "
                          "is identical across order arms by construction."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "LATTICE6_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows, ctrl = [], []
    for s in seeds:
        rows += run_seed(s, pol, pats, orders, fine)
        ctrl += run_controls(s, pol, pats, orders, fine)
    cells, wl, ratios, pr, err, head, coin, v = verdicts(rows, ctrl, pred)
    clean = [{"seed": r["seed"], "prior": r["prior"], "axis": r["axis"],
              "width": r["width"], "a": r.get("a"), "b": r.get("b"), "i": r["i"],
              "arms": {a: {k: x for k, x in h.items() if k != "fn"}
                       for a, h in r["arms"].items()}} for r in rows]
    cclean = [{"seed": r["seed"], "group": r["group"], "i": r["i"],
               "arms": {a: {k: x for k, x in h.items() if k != "fn"}
                        for a, h in r["arms"].items()}} for r in ctrl]
    res = {"schema": "cain42.rsi_lattice6.results.v1", "study_id": STUDY,
           "status_line": STATUS,
           "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": sha(pre_path), "test_seeds": seeds,
           "probe_set_size": len(fine), "audit_inputs": len(AUDIT),
           "cells": cells, "weighted_labels": wl, "ratios": ratios,
           "predicted_ratios": pr, "ratio_error": err,
           "head": head, "coin": coin, "verdicts": v,
           "compute": {"wall_seconds": round(time.time() - t0, 1),
                       "task_rows": len(rows) + len(ctrl),
                       "arm_evaluations": sum(len(r["arms"]) for r in rows + ctrl),
                       "primitive_applications": int(sum(a.get("ops", 0) for r in rows + ctrl
                                                         for a in r["arms"].values())),
                       "model_calls": 0, "external_api_calls": 0},
           "raw_rows": clean, "control_rows": cclean}
    (OUT / "LATTICE6_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "VERDICT",
                                        "max_ratio_error")}, indent=1))
    print("labels", json.dumps(wl, indent=1))
    print("ratios", json.dumps(ratios, indent=1))
    print("head", {a: (head[a]["solve"], head[a]["labels"]) for a in ("FINE", "C32")})
    print("coin", {a: (coin[a]["false_rate"], coin[a]["overfit"]) for a in ("FINE", "C32")})
    print("done", res["compute"]["wall_seconds"], "s", res["compute"]["task_rows"], "rows")


if __name__ == "__main__":
    main()
