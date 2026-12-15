#!/usr/bin/env python3
"""RSI-LATTICE-4 driver — certified escalation: buying coverage conditionally.

LATTICE-3 showed sparse declarations do not cover an arbitrary band distribution; the silent
state then false-commits.  This study tests the covering-theoretic repair.

Claim (pigeonhole): a uniform probe sweep of spacing s on an axis covers EVERY band with width
w = b - a on that axis whenever w >= s - 1 (any s consecutive integers contain a multiple of s).
Therefore a declaration order `REORDER + sweep(s)` carries a *certified* coverage class:
all bands of width >= s - 1, on both axes.

Because the tier stops at the first witness, the sweep cost is conditional for covered bands
(you pay only up to the witness) but the full depth is paid on silent tasks (which includes every
no-error task).  This is the honest price; there is no observable discriminator for "band
exists but is uncovered" (POL-1).

Arms
  CURRENT       the 21-probe declared lattice, commit on silence
  ESC2/4/8/16   REORDER + spacing-s sweep on both axes, commit on silence
  RAND8         REORDER + the same number of probes as ESC8, placed uniformly at random
                (compute-matched control: isolates SPACING from extra computation)
  ESC8_CAP      ESC8 but synthesis uses the prior 2*V*+2 magnitude range cap
                (isolates the synthesis-range confound in LATTICE-3's magnitude deficit)
  REFUSE        CURRENT probes, abstain on silence
  ESC8_ABSTAIN  ESC8 probes, abstain on silence
  ABSTAIN_ALL   degenerate control: abstain on every task
  ORACLE        true band (upper bound)
  NORMAL        base program id:sum (no-error control)

Cells: axis in {len, mag} x width in {1, 3, 8, 20}, 8 tasks per cell per seed.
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

OUT = REPO / "CAIN42_RSI_LATTICE4_CERTIFIED_ESCALATION_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-LATTICE-4-CERTIFIED-ESCALATION"
DEV_SEEDS = (99991, 99992, 99993, 99994)
N_TEST = 12
WIDTHS = (1, 3, 8, 20)
AXES = ("len", "mag")
PER = 8
LEN_MAX, MAG_MAX = 128, 1030
REORDER = list(G.REORDER)
ARMS = ("CURRENT", "ESC2", "ESC4", "ESC8", "ESC16", "RAND8", "ESC8_CAP",
        "REFUSE", "ESC8_ABSTAIN", "ABSTAIN_ALL", "ORACLE", "NORMAL")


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


# --- declaration construction -------------------------------------------------------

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
    """Compute-matched uniform-random decoration of REORDER (6 len + 128 mag for s=8)."""
    rng = random.Random(f"lattice4|rand8|{seed}|{axis}|{w}|{i}")
    sw = sweeps[8]
    out = []
    for ax, hi in (("len", LEN_MAX), ("mag", MAG_MAX)):
        n = sum(1 for a, _ in sw if a == ax)
        have = {v for a, v in REORDER if a == ax}
        pool = [v for v in range(1, hi + 1) if v not in have]
        out.extend((ax, v) for v in rng.sample(pool, n))
    return list(REORDER) + out


# --- task sampling ------------------------------------------------------------------

def sample_band(rng, axis, w):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    a = rng.randint(2, hi - w)          # a >= 2 avoids len-1 / mag-1 axis ambiguity
    return a, a + w


def family(axis, a, b):
    return M.len_band(a, b) if axis == "len" else M.mag_band(a, b)


def task_seed(seed, axis, w, i):
    return seed * 1000000 + (0 if axis == "len" else 5) * 100000 + w * 1000 + i


# --- evaluation ---------------------------------------------------------------------

def _div(task, x):
    return task["fn"](x) - sum(x) == 1


def _probe(task, axis, v):
    x = [1] * v if axis == "len" else [v]
    return _div(task, x)


def synthesize(task, axis, witness, mode):
    """Declared-range boundary search (mode='declared') or the prior 2*V*+2 cap."""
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


def arms_for(task, seed, axis, w, i, pol, pats, orders, sweeps):
    fn = task["fn"]
    ok = None
    arms = {}
    arms["CURRENT"] = evaluate(task, pol, pats, orders["CURRENT"], len(orders["CURRENT"]))
    for s in (2, 4, 8, 16):
        o = orders["ESC%d" % s]
        arms["ESC%d" % s] = evaluate(task, pol, pats, o, len(o))
    ro = rand_order(seed, axis, w, i, sweeps)
    arms["RAND8"] = evaluate(task, pol, pats, ro, len(ro))
    o8 = orders["ESC8"]
    arms["ESC8_CAP"] = evaluate(task, pol, pats, o8, len(o8), synth_mode="cap")
    arms["REFUSE"] = evaluate(task, pol, pats, orders["REFUSE"], len(orders["REFUSE"]),
                              policy="abstain")
    arms["ESC8_ABSTAIN"] = evaluate(task, pol, pats, o8, len(o8), policy="abstain")
    arms["ABSTAIN_ALL"] = {"identified": False, "correct": False, "false_commit": False,
                           "abstained": True, "detected": False, "labels": 0, "ops": 0,
                           "status": "abstain_all", "axis": None, "sweep_pos": None}
    a0, b0 = task["_a"], task["_b"]
    oracle = (lambda x, _ax=axis, _a=a0, _b=b0:
              sum(x) + (1 if ((_a <= len(x) <= _b) if _ax == "len"
                              else (_a <= max((abs(v) for v in x), default=0) <= _b)) else 0))
    ok = all(oracle(x) == y for x, y in task["hidden"])
    nk = all(sum(x) == y for x, y in task["hidden"])
    arms["ORACLE"] = {"identified": True, "correct": ok, "false_commit": not ok,
                      "abstained": False, "detected": True, "labels": 0, "ops": 0,
                      "status": "oracle", "axis": axis, "sweep_pos": None}
    arms["NORMAL"] = {"identified": True, "correct": nk, "false_commit": not nk,
                      "abstained": False, "detected": False, "labels": 0, "ops": 0,
                      "status": "normal", "axis": None, "sweep_pos": None}
    return arms


def run_seed(seed, pol, pats, orders, sweeps):
    rows = []
    for axis in AXES:
        for w in WIDTHS:
            for i in range(PER):
                rng = random.Random(f"lattice4|{seed}|{axis}|{w}|{i}")
                a, b = sample_band(rng, axis, w)
                t = O.build_task(family(axis, a, b), task_seed(seed, axis, w, i))
                t["_a"], t["_b"] = a, b
                rows.append({"seed": seed, "group": "BAND", "axis": axis, "width": w,
                             "a": a, "b": b, "i": i,
                             "arms": arms_for(t, seed, axis, w, i, pol, pats, orders, sweeps)})
    for i in range(PER):
        t = O.build_task(M.head_only(), task_seed(seed, "head", 0, i))
        rows.append({"seed": seed, "group": "HEAD", "axis": "none", "width": 0, "i": i,
                     "arms": control_arms(t, pol, pats, orders, seed, i)})
    for i in range(PER):
        t = O.build_task(M.coincident(), task_seed(seed, "coin", 0, i))
        rows.append({"seed": seed, "group": "COIN", "axis": "none", "width": 0, "i": i,
                     "arms": control_arms(t, pol, pats, orders, seed, i)})
    return rows


def control_arms(t, pol, pats, orders, seed, i):
    nk = all(sum(x) == y for x, y in t["hidden"])
    arms = {"CURRENT": evaluate(t, pol, pats, orders["CURRENT"], len(orders["CURRENT"])),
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
    return arms


# --- summaries ----------------------------------------------------------------------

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


def verdicts(rows, design):
    cells = {(ax, w): summarise([r for r in rows if r["group"] == "BAND"
                                 and r["axis"] == ax and r["width"] == w], ARMS)
             for ax in AXES for w in WIDTHS}
    head = summarise([r for r in rows if r["group"] == "HEAD"], ARMS)
    coin = summarise([r for r in rows if r["group"] == "COIN"], ARMS)
    h1 = True
    h1_detail = {}
    for s in (2, 4, 8, 16):
        for ax in AXES:
            for w in WIDTHS:
                if w < s - 1:
                    continue
                c = cells[(ax, w)]["ESC%d" % s]
                ok = c["solve"] >= 0.90 and c["false_rate"] <= 0.05
                h1 = h1 and ok
                h1_detail["ESC%d_%s_w%d" % (s, ax, w)] = {"solve": c["solve"],
                                                         "false": c["false_rate"],
                                                         "ok": ok}
    f8_w1 = st.fmean(cells[(ax, 1)]["ESC8"]["false_rate"] for ax in AXES)
    f16_w1 = st.fmean(cells[(ax, 1)]["ESC16"]["false_rate"] for ax in AXES)
    h2 = f8_w1 >= 0.50 and f16_w1 >= 0.50
    deltas = {ax: cells[(ax, 8)]["ESC8"]["solve"] - cells[(ax, 8)]["RAND8"]["solve"]
              for ax in AXES}
    h3 = st.fmean(deltas.values()) >= 0.15
    band_rows = [r for r in rows if r["group"] == "BAND"]
    ref_false = st.fmean(1.0 if r["arms"]["REFUSE"]["false_commit"] else 0.0 for r in band_rows)
    abs_false = st.fmean(1.0 if r["arms"]["ESC8_ABSTAIN"]["false_commit"] else 0.0
                         for r in band_rows)
    h4 = (ref_false == 0.0 and abs_false == 0.0 and
          head["REFUSE"]["solve"] <= 0.05 and head["ESC8_ABSTAIN"]["solve"] <= 0.05 and
          head["CURRENT"]["solve"] >= 0.95)
    cap_delta = {ax: cells[(ax, w)]["ESC8"]["solve"] - cells[(ax, w)]["ESC8_CAP"]["solve"]
                 for ax in AXES for w in WIDTHS}
    h5 = abs(st.fmean(cap_delta.values())) <= 0.05
    h6 = (all(cells[(ax, w)]["ORACLE"]["solve"] >= 0.95 for ax in AXES for w in WIDTHS) and
          all(cells[(ax, w)]["NORMAL"]["false_rate"] >= 0.90 for ax in AXES for w in WIDTHS) and
          coin["ESC16"]["false_rate"] >= 0.90 and
          all(cells[(ax, w)]["ABSTAIN_ALL"]["solve"] == 0.0 and
              cells[(ax, w)]["ABSTAIN_ALL"]["false_rate"] == 0.0
              for ax in AXES for w in WIDTHS))
    verdict = ("CERTIFIED_ESCALATION_SUPPORTED" if all([h1, h2, h3, h4, h6])
               else "NOT_SUPPORTED")
    return cells, head, coin, {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5,
                               "H6": h6, "VERDICT": verdict,
                               "H1_cells": h1_detail,
                               "H2_false_w1": {"ESC8": round(f8_w1, 4),
                                               "ESC16": round(f16_w1, 4)},
                               "H3_delta_by_axis": {k: round(v, 4) for k, v in deltas.items()},
                               "H3_delta_mean": round(st.fmean(deltas.values()), 4),
                               "H5_cap_delta_mean": round(st.fmean(cap_delta.values()), 4),
                               "H5_cap_delta_max": round(max(abs(v) for v in cap_delta.values()), 4)}


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "LATTICE4_PREREGISTRATION.json"
    pol, pats = setup()
    orders, sweeps = build_orders()
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows = [r for s in DEV_SEEDS for r in run_seed(s, pol, pats, orders, sweeps)]
        cells, head, coin, v = verdicts(dev_rows, None)
        dev = {"n": len(dev_rows), "cells": {f"{ax}_w{w}": cells[(ax, w)]
                                             for ax in AXES for w in WIDTHS},
               "head": head, "coin": coin, "verdicts": v, "compute": compute(dev_rows)}
        print("DEV H1", v["H1"], "H2", v["H2"], "H3", v["H3_delta_mean"],
              "H5", v["H5_cap_delta_mean"], flush=True)
        print("DEV cost ESC8 head", head["ESC8"]["labels"], "CURRENT", head["CURRENT"]["labels"],
              flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|lattice4|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_lattice4.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a declaration buy a certified coverage class (all bands of width "
                         ">= s-1) at conditional label cost, and does spacing, not extra "
                         "computation, cause the coverage?"),
            "prior_generation": ("LATTICE-2 (14/16 interior gaps silent), LATTICE-3 (sparse "
                                 "coverage does not scale; coverage ~ 1-(1-w/R)^m)."),
            "mechanism": ("REORDER + uniform spacing-s sweep on both axes; pigeonhole certifies "
                          "width >= s-1. Tier stops at first witness, so covered bands pay "
                          "only up to the witness; silent tasks pay full depth."),
            "widths": list(WIDTHS), "axes": list(AXES), "per_cell": PER,
            "orders": {k: [list(p) for p in v] for k, v in orders.items()},
            "sweep_sizes": {str(s): {"len": sum(1 for a, _ in sweeps[s] if a == "len"),
                                     "mag": sum(1 for a, _ in sweeps[s] if a == "mag")}
                            for s in sweeps},
            "arms": list(ARMS),
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "sample": {"band_tasks": len(seeds) * len(AXES) * len(WIDTHS) * PER,
                       "head_tasks": len(seeds) * PER,
                       "coin_tasks": len(seeds) * PER},
            "hypotheses": {
                "H1": ("Certified coverage: for s in {2,4,8,16}, every cell with width >= s-1 "
                       "has ESC_s solve >= 0.90 and false <= 0.05"),
                "H2": ("Sharp uncertified boundary: ESC8 and ESC16 mean false on width-1 cells "
                       ">= 0.50"),
                "H3": ("Spacing is causal: mean(ESC8 - RAND8 solve) >= 0.15 on width-8 cells, "
                       "RAND8 compute-matched to ESC8"),
                "H4": ("Abstention cost: REFUSE and ESC8_ABSTAIN false = 0 on band cells but "
                       "HEAD solve <= 0.05, while CURRENT HEAD solve >= 0.95"),
                "H5": ("Synthesis-range confound bounded: |mean(ESC8 - ESC8_CAP solve)| <= 0.05 "
                       "(diagnostic; LATTICE-3 magnitude deficit is not a range artifact)"),
                "H6": ("Controls: ORACLE >= 0.95, NORMAL false >= 0.90, COINCIDENT ESC16 false "
                       ">= 0.90, ABSTAIN_ALL solve = false = 0"),
            },
            "decision_rule": "CERTIFIED_ESCALATION_SUPPORTED iff H1,H2,H3,H4,H6 (H5 reported).",
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds x 8 tasks per axis x width "
                           "cell; H3 paired within cell."),
            "compute_limits": {"max_wall_seconds": 2400, "max_tasks": 1200,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Spacing thresholds come from the pigeonhole theorem, not from dev "
                          "tuning. Fresh drand seeds exclude every prior preregistration seed. "
                          "Design range/sampling fixed before test."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "LATTICE4_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats, orders, sweeps))
    cells, head, coin, v = verdicts(rows, None)
    res = {"schema": "cain42.rsi_lattice4.results.v1", "study_id": STUDY,
           "status_line": STATUS,
           "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": sha(pre_path), "test_seeds": seeds,
           "sweep_sizes": {str(s): {"len": sum(1 for a, _ in sweeps[s] if a == "len"),
                                    "mag": sum(1 for a, _ in sweeps[s] if a == "mag")}
                           for s in sweeps},
           "cells": {f"{ax}_w{w}": cells[(ax, w)] for ax in AXES for w in WIDTHS},
           "head": head, "coin": coin,
           "compute": {**compute(rows), "wall_seconds": round(time.time() - t0, 1)},
           "verdicts": v, "raw_rows": rows}
    res["compute"]["primitive_applications"] = int(res["compute"]["primitive_applications"])
    (OUT / "LATTICE4_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "VERDICT",
                                        "H3_delta_by_axis", "H2_false_w1")}, indent=1))
    for ax in AXES:
        for w in WIDTHS:
            c = cells[(ax, w)]
            print(ax, "w", w, {a: (c[a]["solve"], c[a]["false_rate"], c[a]["labels"])
                               for a in ("CURRENT", "ESC2", "ESC4", "ESC8", "ESC16",
                                         "RAND8", "ESC8_CAP", "REFUSE")})
    print("head", {a: (head[a]["solve"], head[a]["false_rate"], head[a]["labels"])
                   for a in ("CURRENT", "ESC8", "ESC16", "REFUSE", "NORMAL")})
    print("coin", {a: (coin[a]["solve"], coin[a]["false_rate"], coin[a]["detect"],
                       coin[a]["labels"]) for a in ("CURRENT", "ESC8", "ESC16")})
    print("done", res["compute"]["wall_seconds"], "s", res["compute"]["task_rows"], "rows")


if __name__ == "__main__":
    main()
