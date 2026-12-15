#!/usr/bin/env python3
"""RSI-LATTICE-4 POST-HOC DIAGNOSTIC (exploratory; reuses the frozen test seeds).

The confirmatory run returned NOT_SUPPORTED because certified cells are capped: the tier does
`if cover["detected"]: return cover`, and the cover detects an interior band but never identifies
it (102/102 detections abstained at ~2 labels).  The sweep therefore never runs on exactly the
tasks where coverage succeeded.

This diagnostic localises the cause with three structural variants of the same declaration:

  EXIT_s   the deployed behaviour: cover detection returns immediately (abstention)
  FALL_s   cover detection with no identification falls through into the full order
  OFF_s    the cover is skipped; the order runs from label 0

It also replaces hidden-sample scoring with a declared 52-input audit certificate (hidden +
extreme lengths/magnitudes + in-domain ladder points), which makes sample-overfitting visible.

EXPLORATORY: seeds are reused, so this cannot confirm anything.  It is reported as a diagnosis
and as the design input for the next preregistered study.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
HERE = REPO / "CAIN42_RSI_LATTICE4_CERTIFIED_ESCALATION_2026-12-14"
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402

WIDTHS = (1, 3, 8, 20)
AXES = ("len", "mag")
PER = 8
LEN_MAX, MAG_MAX = 128, 1030
REORDER = list(G.REORDER)
ARMS = ("EXIT8", "FALL8", "FALL16", "OFF_CURRENT", "OFF4", "OFF8", "OFF16",
        "ORACLE", "NORMAL", "ABSTAIN_ALL")

AUDIT = [[1] * L for L in (1, 2, 3, 4, 5, 8, 12, 16, 24, 32, 48, 64, 80, 96,
                           112, 128, 150, 200)]
for _m in (1, 2, 3, 4, 5, 9, 17, 33, 65, 129, 257, 513, 1025, 1030, 1500, 2000, 2049):
    AUDIT.append([_m])
    AUDIT.append([-_m])


def sweep(s, axis):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    have = {v for a, v in REORDER if a == axis}
    return [(axis, v) for v in range(s, hi + 1, s) if v not in have]


def build_orders():
    o = {"CURRENT": list(REORDER)}
    for s in (4, 8, 16):
        o["ESC%d" % s] = list(REORDER) + sweep(s, "len") + sweep(s, "mag")
    return o


def sample_band(rng, axis, w):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    a = rng.randint(2, hi - w)
    return a, a + w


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
    """Score a returned program on hidden AND the declared audit set."""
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
    labels = 0
    ops = 0
    if mode in ("EXIT", "FALL"):
        labels, ops = cover["labels"], cover["ops"]
        if cover["detected"] and cover["identified"]:
            return scored({"identified": True, "correct_hidden": cover["correct"],
                           "abstained": False, "detected": True, "labels": labels,
                           "ops": ops, "status": "cover_identified",
                           "fn": cover.get("committed", (None, None))[1],
                           "cover_detected": True, "cover_identified": True}, task)
        if cover["detected"] and mode == "EXIT":
            return {"identified": False, "correct_hidden": False, "correct_audit": False,
                    "correct": False, "false_commit": False, "abstained": True,
                    "detected": True, "labels": labels, "ops": ops, "status": "cover_abstain",
                    "cover_detected": True, "cover_identified": False, "overfit": False}
        cd, ci = True, False
    else:
        cd, ci = False, False
    hit, pos = None, None
    for j, (a, v) in enumerate(order):
        labels += 1
        if _probe(task, a, v):
            hit, pos = (a, v), j + 1
            break
    if hit is None:
        nk = all(sum(x) == y for x, y in task["hidden"])
        na = all(sum(x) == task["fn"](x) for x in AUDIT)
        return {"identified": True, "correct_hidden": nk, "correct_audit": na,
                "correct": nk and na, "false_commit": not (nk and na), "abstained": False,
                "detected": False, "labels": labels,
                "ops": ops + 2 * (labels if mode == "OFF" else labels - cover["labels"]),
                "status": "no_witness", "cover_detected": cd, "cover_identified": ci,
                "overfit": False}
    axis, witness = hit
    cross = [witness] if axis == "len" else [1] * witness
    labels += 1
    if _div(task, cross):
        return {"identified": False, "correct_hidden": False, "correct_audit": False,
                "correct": False, "false_commit": False, "abstained": True, "detected": True,
                "labels": labels, "ops": ops + 2 * (labels if mode == "OFF"
                                                    else labels - cover["labels"]),
                "status": "axis_ambiguous", "cover_detected": cd,
                "cover_identified": ci, "overfit": False}
    a, b, n, fn = synthesize(task, axis, witness)
    labels += n
    return scored({"identified": True, "abstained": False, "detected": True, "labels": labels,
                   "ops": ops + 2 * (labels if mode == "OFF" else labels - cover["labels"]),
                   "status": "synthesized", "axis": axis, "lo": a, "hi": b, "fn": fn,
                   "cover_detected": cd, "cover_identified": ci}, task)


def main():
    res = json.loads((HERE / "LATTICE4_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    pol_pats = None
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    orders = build_orders()
    stored = {(r["seed"], r["axis"], r["width"], r["i"]): (r["a"], r["b"])
              for r in res["raw_rows"] if r["group"] == "BAND"}
    t0 = time.time()
    rows, mism = [], 0
    for seed in seeds:
        for axis in AXES:
            for w in WIDTHS:
                for i in range(PER):
                    rng = random.Random(f"lattice4|{seed}|{axis}|{w}|{i}")
                    a, b = sample_band(rng, axis, w)
                    if stored[(seed, axis, w, i)] != (a, b):
                        mism += 1
                    t = O.build_task(M.len_band(a, b) if axis == "len" else M.mag_band(a, b),
                                     task_seed(seed, axis, w, i))
                    arms = {}
                    for arm, mode, key in (("EXIT8", "EXIT", "ESC8"),
                                           ("FALL8", "FALL", "ESC8"),
                                           ("FALL16", "FALL", "ESC16"),
                                           ("OFF_CURRENT", "OFF", "CURRENT"),
                                           ("OFF4", "OFF", "ESC4"),
                                           ("OFF8", "OFF", "ESC8"),
                                           ("OFF16", "OFF", "ESC16")):
                        o = orders[key]
                        arms[arm] = evaluate(t, pol, pats, o, mode)
                    ok = all((lambda x: sum(x) + (1 if ((a <= len(x) <= b) if axis == "len"
                                                        else (a <= max((abs(v) for v in x),
                                                                       default=0) <= b))
                                                  else 0))(x) == y
                             for x, y in t["hidden"])
                    nk = all(sum(x) == y for x, y in t["hidden"])
                    arms["ORACLE"] = {"identified": True, "correct": ok, "correct_hidden": ok,
                                      "correct_audit": True, "false_commit": not ok,
                                      "abstained": False, "detected": True, "labels": 0,
                                      "ops": 0, "status": "oracle", "overfit": False}
                    arms["NORMAL"] = {"identified": True, "correct": nk, "correct_hidden": nk,
                                      "correct_audit": True, "false_commit": not nk,
                                      "abstained": False, "detected": False, "labels": 0,
                                      "ops": 0, "status": "normal", "overfit": False}
                    arms["ABSTAIN_ALL"] = {"identified": False, "correct": False,
                                           "correct_hidden": False, "correct_audit": False,
                                           "false_commit": False, "abstained": True,
                                           "detected": False, "labels": 0, "ops": 0,
                                           "status": "abstain_all", "overfit": False}
                    rows.append({"seed": seed, "group": "BAND", "axis": axis, "width": w,
                                 "a": a, "b": b, "i": i, "arms": arms})
        for i in range(PER):
            t = O.build_task(M.head_only(), task_seed(seed, "head", 0, i))
            arms = {arm: evaluate(t, pol, pats, orders[key], mode)
                    for arm, mode, key in (("EXIT8", "EXIT", "ESC8"),
                                           ("FALL8", "FALL", "ESC8"),
                                           ("OFF_CURRENT", "OFF", "CURRENT"),
                                           ("OFF8", "OFF", "ESC8"))}
            nk = all(sum(x) == y for x, y in t["hidden"])
            arms["NORMAL"] = {"identified": True, "correct": nk, "correct_hidden": nk,
                              "correct_audit": True, "false_commit": not nk,
                              "abstained": False, "detected": False, "labels": 0, "ops": 0,
                              "status": "normal", "overfit": False}
            rows.append({"seed": seed, "group": "HEAD", "axis": "none", "width": 0, "i": i,
                         "arms": arms})
        for i in range(PER):
            t = O.build_task(M.coincident(), task_seed(seed, "coin", 0, i))
            arms = {arm: evaluate(t, pol, pats, orders[key], mode)
                    for arm, mode, key in (("EXIT8", "EXIT", "ESC8"),
                                           ("FALL8", "FALL", "ESC8"),
                                           ("FALL16", "FALL", "ESC16"),
                                           ("OFF8", "OFF", "ESC8"),
                                           ("OFF16", "OFF", "ESC16"))}
            rows.append({"seed": seed, "group": "COIN", "axis": "none", "width": 0, "i": i,
                         "arms": arms})

    def summ(rs, arms):
        out = {"n": len(rs)}
        for a in arms:
            xs = [r["arms"][a] for r in rs if a in r["arms"]]
            if not xs:
                continue
            out[a] = {"solve": round(st.fmean(1.0 if x["correct"] else 0.0 for x in xs), 4),
                      "solve_hidden": round(st.fmean(1.0 if x["correct_hidden"] else 0.0
                                                     for x in xs), 4),
                      "false": round(st.fmean(1.0 if x["false_commit"] else 0.0 for x in xs), 4),
                      "abstain": round(st.fmean(1.0 if x["abstained"] else 0.0 for x in xs), 4),
                      "overfit": round(st.fmean(1.0 if x.get("overfit") else 0.0 for x in xs), 4),
                      "labels": round(st.fmean(x["labels"] for x in xs), 2),
                      "cover_det": round(st.fmean(1.0 if x.get("cover_detected") else 0.0
                                                  for x in xs), 4)}
        return out

    rows = [{"seed": r["seed"], "group": r["group"], "axis": r["axis"],
             "width": r["width"], "a": r.get("a"), "b": r.get("b"), "i": r["i"],
             "arms": {a: {k: v for k, v in x.items() if k != "fn"}
                      for a, x in r["arms"].items()}} for r in rows]
    band = [r for r in rows if r["group"] == "BAND"]
    cells = {f"{ax}_w{w}": summ([r for r in band if r["axis"] == ax and r["width"] == w], ARMS)
             for ax in AXES for w in WIDTHS}
    head = summ([r for r in rows if r["group"] == "HEAD"], ARMS)
    coin = summ([r for r in rows if r["group"] == "COIN"],
                ("EXIT8", "FALL8", "FALL16", "OFF8", "OFF16"))
    # certified cells: width >= s-1
    cert = {}
    for s in (4, 8, 16):
        ks = [k for k in cells if int(k.split("_w")[1]) >= s - 1]
        cert["EXIT%d" % s] = round(st.fmean(cells[k].get("EXIT%d" % s, {}).get("solve", 0)
                                            for k in ks), 4) if ks else None
    out = {"schema": "cain42.rsi_lattice4.diagnostic.v1", "study_id":
           "RSI-LATTICE-4-POSTHOC",
           "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
           "label": ("EXPLORATORY / POST-HOC: frozen test seeds reused; not confirmatory and "
                     "cannot change the confirmatory verdict."),
           "prereg_sha256": res["prereg_sha256"], "test_seeds": seeds,
           "audit_inputs": len(AUDIT),
           "task_rebuild_mismatches": mism,
           "cells": cells, "head": head, "coin": coin,
           "certified_cells": {"EXIT8_mean_solve": cert["EXIT8"], "FALL8": None,
                               "note": "see cells; FALL rows are per-cell"},
           "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                       "arm_evaluations": sum(len(r["arms"]) for r in rows),
                       "model_calls": 0, "external_api_calls": 0},
           "raw_rows": rows}
    # certified-cell means for the three variants
    for s in (4, 8, 16):
        ks = [k for k in cells if int(k.split("_w")[1]) >= s - 1]
        if "FALL%d" % s in cells[ks[0]]:
            out["certified_cells"]["FALL%d" % s] = round(st.fmean(
                cells[k]["FALL%d" % s]["solve"] for k in ks), 4)
        out["certified_cells"]["OFF%d" % s] = round(st.fmean(
            cells[k]["OFF%d" % s]["solve"] for k in ks), 4)
    (HERE / "LATTICE4_DIAGNOSTIC.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["certified_cells"], indent=1))
    for k in cells:
        c = cells[k]
        print(k, {a: (c[a]["solve"], c[a]["false"], c[a]["labels"]) for a in
                  ("EXIT8", "FALL8", "FALL16", "OFF8", "OFF16")})
    print("head", {a: (head[a]["solve"], head[a]["false"], head[a]["labels"])
                   for a in ("EXIT8", "FALL8", "OFF8", "NORMAL")})
    print("coin", {a: (coin[a]["solve"], coin[a]["false"], coin[a]["overfit"],
                       coin[a]["labels"]) for a in ("EXIT8", "FALL8", "FALL16", "OFF8", "OFF16")})
    print("mismatches", mism, "done", out["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()
