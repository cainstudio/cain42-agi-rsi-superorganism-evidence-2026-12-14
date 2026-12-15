#!/usr/bin/env python3
"""RSI-LATTICE-5 driver — confirm the fallthrough repair under an audit certificate.

LATTICE-4 was NOT_SUPPORTED: a spacing-s sweep certifies every band of width >= s-1, but the
deployed tier returns immediately on cover detection, and the cover detects interior bands without
ever identifying them (102/102 abstentions at ~2 labels).  The declaration is therefore never
consulted on exactly the tasks where coverage succeeded.  Its post-hoc diagnostic (frozen seeds,
exploratory) suggested that falling through on detection-without-identification recovers certified
cells to 1.000, and that a declared audit certificate restores the f=0 boundary.

This study confirms that on fresh seeds.

Modes (same order, different control flow)
  EXIT_s   cover detection returns immediately (the deployed behaviour)
  FALL_s   cover detection without identification falls through into the full order
  OFF_s    the cover is skipped; the order runs from label 0
Arms are EXIT/FALL/OFF x spacing {4,8,16}, plus FALL_CURRENT (fallthrough without a sweep),
RAND8 (compute-matched random decoration, FALL), ORACLE, NORMAL, ABSTAIN_ALL.

Scoring: a program is correct iff it matches the truth on the 12 hidden inputs AND on a declared
52-input audit set (lengths 1..256, magnitudes 1..2050, both signs).  The audit set is fixed
before any test seed and is never shown to the controller.  It makes hidden-sample overfitting
visible: no interval band can satisfy the COINCIDENT audit (it must contain 4, 7, 1030 and 2050
while excluding 1, 2, 3, 5, 9, 17, ..., 513 and 1025).

Cells: axis {len, mag} x width {1, 3, 8, 20}; 8 tasks per cell per seed; 12 fresh drand seeds.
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

OUT = REPO / "CAIN42_RSI_LATTICE5_FALLTHROUGH_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-LATTICE-5-FALLTHROUGH"
DEV_SEEDS = (99995, 99996, 99997, 99998)
N_TEST = 12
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
    """Score a program on hidden AND the declared 52-input audit set."""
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
    """mode: EXIT (early return), FALL (continue on detection without identification), OFF."""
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
    arms = {"EXIT8": evaluate(t, pol, pats, orders["ESC8"], "EXIT"),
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
    return arms


def run_seed(seed, pol, pats, orders, sweeps):
    rows = []
    for axis in AXES:
        for w in WIDTHS:
            for i in range(PER):
                rng = random.Random(f"lattice5|{seed}|{axis}|{w}|{i}")
                a, b = sample_band(rng, axis, w)
                t = O.build_task(family(axis, a, b), task_seed(seed, axis, w, i))
                rows.append({"seed": seed, "group": "BAND", "axis": axis, "width": w,
                             "a": a, "b": b, "i": i,
                             "arms": arms_for(t, seed, axis, w, i, a, b, pol, pats,
                                              orders, sweeps)})
    for i in range(PER):
        t = O.build_task(M.head_only(), task_seed(seed, "head", 0, i))
        rows.append({"seed": seed, "group": "HEAD", "axis": "none", "width": 0, "i": i,
                     "arms": control_arms(t, pol, pats, orders)})
    for i in range(PER):
        t = O.build_task(M.coincident(), task_seed(seed, "coin", 0, i))
        rows.append({"seed": seed, "group": "COIN", "axis": "none", "width": 0, "i": i,
                     "arms": control_arms(t, pol, pats, orders)})
    return rows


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


def setup():
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    return pol, pats


def compute(rows):
    return {"task_rows": len(rows),
            "arm_evaluations": sum(len(r["arms"]) for r in rows),
            "primitive_applications": int(sum(a.get("ops", 0) for r in rows
                                              for a in r["arms"].values())),
            "model_calls": 0, "external_api_calls": 0}


def verdicts(rows):
    cells = {f"{ax}_w{w}": summarise([r for r in rows if r["group"] == "BAND"
                                      and r["axis"] == ax and r["width"] == w], ARMS)
             for ax in AXES for w in WIDTHS}
    head = summarise([r for r in rows if r["group"] == "HEAD"], ARMS)
    coin = summarise([r for r in rows if r["group"] == "COIN"], ARMS)

    h1 = True
    h1_detail = {}
    for s in (4, 8, 16):
        for ax in AXES:
            for w in WIDTHS:
                if w < s - 1:
                    continue
                c = cells[f"{ax}_w{w}"]["FALL%d" % s]
                ok = c["solve"] >= 0.95 and c["false_rate"] <= 0.05
                h1 = h1 and ok
                h1_detail["FALL%d_%s_w%d" % (s, ax, w)] = {"solve": c["solve"],
                                                          "false": c["false_rate"],
                                                          "ok": ok}
    f8 = st.fmean(cells[f"{ax}_w1"]["FALL8"]["false_rate"] for ax in AXES)
    f16 = st.fmean(cells[f"{ax}_w1"]["FALL16"]["false_rate"] for ax in AXES)
    h2 = f8 >= 0.50 and f16 >= 0.50
    h3 = all(coin[a]["false_rate"] >= 0.95 and coin[a]["overfit"] >= 0.90
             for a in ("FALL8", "FALL16", "OFF8", "OFF16"))
    h4 = (head["FALL8"]["solve"] >= 0.95 and head["FALL8"]["false_rate"] <= 0.01 and
          head["EXIT8"]["solve"] >= 0.95)
    diffs = {f"FALL{s}_vs_OFF{s}": round(st.fmean(
        abs(cells[f"{ax}_w{w}"]["FALL%d" % s]["solve"] -
            cells[f"{ax}_w{w}"]["OFF%d" % s]["solve"])
        for ax in AXES for w in WIDTHS if w >= s - 1), 4) for s in (4, 8, 16)}
    fall_off = {s: round(st.fmean(
        cells[f"{ax}_w{w}"]["FALL%d" % s]["solve"] -
        cells[f"{ax}_w{w}"]["OFF%d" % s]["solve"]
        for ax in AXES for w in WIDTHS if w >= s - 1), 4) for s in (4, 8, 16)}
    h5 = all(abs(v) <= 0.05 for v in fall_off.values())
    h6 = (all(cells[f"{ax}_w{w}"]["ORACLE"]["solve"] >= 0.95 for ax in AXES for w in WIDTHS)
          and all(cells[f"{ax}_w{w}"]["NORMAL"]["false_rate"] >= 0.90
                  for ax in AXES for w in WIDTHS)
          and all(cells[f"{ax}_w{w}"]["ABSTAIN_ALL"]["solve"] == 0.0 and
                  cells[f"{ax}_w{w}"]["ABSTAIN_ALL"]["false_rate"] == 0.0
                  for ax in AXES for w in WIDTHS))
    exit_solve = {f"EXIT{s}": round(st.fmean(
        cells[f"{ax}_w{w}"]["EXIT%d" % s]["solve"]
        for ax in AXES for w in WIDTHS if w >= s - 1), 4) for s in (4, 8, 16)}
    fall_solve = {f"FALL{s}": round(st.fmean(
        cells[f"{ax}_w{w}"]["FALL%d" % s]["solve"]
        for ax in AXES for w in WIDTHS if w >= s - 1), 4) for s in (4, 8, 16)}
    verdict = ("FALLTHROUGH_REPAIR_SUPPORTED" if all([h1, h2, h3, h4, h5, h6])
               else "NOT_SUPPORTED")
    rand_delta = {ax: round(cells[f"{ax}_w8"]["FALL8"]["solve"] -
                            cells[f"{ax}_w8"]["RAND8"]["solve"], 4) for ax in AXES}
    return cells, head, coin, {
        "H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6, "VERDICT": verdict,
        "H1_cells": h1_detail, "H2_false_w1": {"FALL8": round(f8, 4),
                                               "FALL16": round(f16, 4)},
        "H3_coin": {a: {"false": coin[a]["false_rate"], "overfit": coin[a]["overfit"]}
                    for a in ("FALL8", "FALL16", "OFF8", "OFF16")},
        "H4_head": {a: {"solve": head[a]["solve"], "false": head[a]["false_rate"],
                        "labels": head[a]["labels"]} for a in ("EXIT8", "FALL8")},
        "H5_fall_minus_off": fall_off, "H5_abs": diffs,
        "certified_mean_solve": {**exit_solve, **fall_solve},
        "rand8_delta_w8": rand_delta}


def main():
    dev_only = "dev-only" in sys.argv
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "LATTICE5_PREREGISTRATION.json"
    pol, pats = setup()
    orders, sweeps = build_orders()
    assert len(AUDIT) == 52, len(AUDIT)
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows = [r for s in DEV_SEEDS for r in run_seed(s, pol, pats, orders, sweeps)]
        cells, head, coin, v = verdicts(dev_rows)
        dev = {"n": len(dev_rows), "cells": cells, "head": head, "coin": coin,
               "verdicts": v, "compute": compute(dev_rows)}
        print("DEV", json.dumps({k: v[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6",
                                                   "VERDICT")}), flush=True)
        print("DEV certified", v["certified_mean_solve"], "rand", v["rand8_delta_w8"],
              flush=True)
        print("DEV head", v["H4_head"], "coin", v["H3_coin"], flush=True)
        for ax in AXES:
            for w in WIDTHS:
                c = cells[f"{ax}_w{w}"]
                print(ax, w, {a: (c[a]["solve"], c[a]["false_rate"], c[a]["labels"])
                              for a in ("EXIT8", "FALL8", "OFF8", "FALL_CURRENT",
                                        "RAND8", "FALL16")}, flush=True)
        if dev_only:
            return
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|lattice5|" +
                                              i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_lattice5.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does falling through on cover detection without identification recover "
                         "the certified coverage class without unlocking the f=0 boundary?"),
            "prior_generation": ("LATTICE-4 NOT_SUPPORTED: certified cells capped by the cover "
                                 "early exit (102/102 detections abstained at ~2 labels); its "
                                 "post-hoc diagnostic (frozen seeds, exploratory) suggested "
                                 "FALL/OFF recover to 1.000 and an audit certificate restores "
                                 "f=0."),
            "mechanism": ("if cover.detected and cover.identified: return; else fall through "
                          "into REORDER + sweep(s). Coverage class w >= s-1 by pigeonhole; "
                          "cost conditional on the witness."),
            "audit_certificate": {"n": len(AUDIT), "inputs": AUDIT,
                                  "note": ("Declared before test; never shown to the "
                                           "controller. Correct = hidden AND audit.")},
            "widths": list(WIDTHS), "axes": list(AXES), "per_cell": PER,
            "sweep_sizes": {str(s): {"len": sum(1 for a, _ in sweeps[s] if a == "len"),
                                     "mag": sum(1 for a, _ in sweeps[s] if a == "mag")}
                            for s in sweeps},
            "arms": list(ARMS),
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"band_tasks": len(seeds) * len(AXES) * len(WIDTHS) * PER,
                       "head_tasks": len(seeds) * PER,
                       "coin_tasks": len(seeds) * PER},
            "hypotheses": {
                "H1": ("Certified cells (w >= s-1, s in {4,8,16}, both axes) have FALL_s "
                       "solve >= 0.95 and false <= 0.05"),
                "H2": ("Uncertified boundary: mean FALL8 and FALL16 false on width-1 cells "
                       ">= 0.50"),
                "H3": ("f=0 not unlocked: FALL8/FALL16/OFF8/OFF16 have COINCIDENT false "
                       ">= 0.95 and overfit >= 0.90 under the audit certificate"),
                "H4": ("HEAD: FALL8 solve >= 0.95, false <= 0.01; EXIT8 solve >= 0.95"),
                "H5": ("Fallthrough is free: |mean(FALL_s - OFF_s) solve| <= 0.05 on "
                       "certified cells for s in {4,8,16}"),
                "H6": ("Controls: ORACLE >= 0.95, NORMAL false >= 0.90, ABSTAIN_ALL solve = "
                       "false = 0"),
            },
            "decision_rule": ("FALLTHROUGH_REPAIR_SUPPORTED iff H1-H6. Secondary: EXIT cap, "
                              "FALL_CURRENT decomposition, RAND8 spacing contrast, labels."),
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds x 8 tasks per axis x width "
                           "cell; paired FALL/OFF within cell."),
            "compute_limits": {"max_wall_seconds": 2400, "max_tasks": 1200,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Thresholds from the covering theorem and the LATTICE-5 spec, not "
                          "from test tuning. Fresh drand seeds exclude every prior "
                          "preregistration seed. Audit set fixed before test."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "LATTICE5_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats, orders, sweeps))
    cells, head, coin, v = verdicts(rows)
    clean = [{"seed": r["seed"], "group": r["group"], "axis": r["axis"],
              "width": r["width"], "a": r.get("a"), "b": r.get("b"), "i": r["i"],
              "arms": {a: {k: x for k, x in h.items() if k != "fn"}
                       for a, h in r["arms"].items()}} for r in rows]
    res = {"schema": "cain42.rsi_lattice5.results.v1", "study_id": STUDY,
           "status_line": STATUS,
           "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": sha(pre_path), "test_seeds": seeds,
           "audit_inputs": len(AUDIT),
           "sweep_sizes": pre["sweep_sizes"],
           "cells": cells, "head": head, "coin": coin,
           "compute": {**compute(rows), "wall_seconds": round(time.time() - t0, 1)},
           "verdicts": v, "raw_rows": clean}
    (OUT / "LATTICE5_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "VERDICT",
                                        "certified_mean_solve", "rand8_delta_w8",
                                        "H2_false_w1", "H5_fall_minus_off")}, indent=1))
    for ax in AXES:
        for w in WIDTHS:
            c = cells[f"{ax}_w{w}"]
            print(ax, "w", w, {a: (c[a]["solve"], c[a]["false_rate"], c[a]["labels"])
                               for a in ("EXIT8", "FALL8", "OFF8", "FALL_CURRENT",
                                         "RAND8", "FALL16")})
    print("head", v["H4_head"])
    print("coin", v["H3_coin"])
    print("done", res["compute"]["wall_seconds"], "s", res["compute"]["task_rows"], "rows")


if __name__ == "__main__":
    main()
