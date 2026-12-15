"""RSI-OW-1 - open-world identification: does active experiment design
manufacture confident false discoveries when the true primitive is absent
from the candidate catalog?

Background
----------
HO-21 and HO-22 established that entropy-maximising active probing identifies
a hidden primitive in far fewer queries than passive or random probing.  In
both studies the true primitive was *in* the candidate catalog.  A
self-improving system will regularly meet primitives that are not in its
inherited catalog.  Closed-world identification has no way to represent "none
of these", so the question is whether the adaptive policy's early stop turns
open-world novelty into a confident wrong assignment.

Design (frozen before confirmatory seeds are drawn)
---------------------------------------------------
Catalog: 103 list->list atoms (DSL_ATOMS + 32 strict-new Gen-2 constructs),
readout sum(atom(x)).  Pool: 200 integer-list probes per seed.

IN-WORLD truths: 8 catalog atoms calibrated as ACTIVE-separable on a
calibration pool (same rule as HO-21).
OUT-WORLD truths: 8 depth-3 base compositions absent from the catalog and
behaviourally distinct from every catalog atom on the calibration pool AND on
every confirmatory pool, so any accepted catalog identity is necessarily
wrong.

Arms (same observation budget, cap 20):
  PASSIVE      fixed probe order, stop on singleton/empty
  RANDOM       uniformly random probe each step, stop on singleton/empty
  ACTIVE       max-entropy probe each step, stop on singleton/empty
  VAL5         ACTIVE, then 5 FRESH probes; accept only if all agree
  VAL10        ACTIVE, then VAL5's 5 probes + 5 more; accept only if all agree
  REUSE5       ACTIVE, then 5 ALREADY-USED probes (instrument control)

Frozen hypotheses
-----------------
  C0 calibration: ACTIVE in-world success@10 >= 0.95
  H1 primary:     out-world false-accept(ACTIVE) - false-accept(PASSIVE) >= 0.15
                  (paired bootstrap 95% lower bound > 0 and McNemar p < 0.05)
  H2 repair:      out-world false-accept(VAL10) <= 0.60 x ACTIVE and <= 0.50
  H3 dose:        out-world accept(VAL10) < accept(VAL5) (>=1 case detected only
                  by the second validation block)
  H4 non-inferiority: in-world success@10(VAL10) >= ACTIVE - 0.05
  H5 overhead:    in-world mean queries(VAL10) <= ACTIVE + 10.5
  C1 instrument:  REUSE5 out-world accept rate equals ACTIVE rate
                  (|diff| <= 0.001); fresh information is what matters

Compute is reported honestly: queries (observations of the hidden system) and
designer work (candidate x probe lookups, plus amortised precompute) are
separate columns.  Active design is not free.

Verdicts
--------
  CALIBRATION_FAILED
  CLOSED_WORLD_ACTIVE_ROBUST                  (H1 falsified)
  OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_VALIDATION_RECOVERS
  OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_VALIDATION_INSUFFICIENT
  OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_NONINFERIORITY_FAILED
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import random
import statistics as st
import sys
import time

import numpy as np

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v9.atom_dsl import BASE_OPS, DSL_ATOMS, POOL  # noqa: E402
from cain.meta_evo_v9.generational_atoms import (  # noqa: E402
    REDUCERS,
    build_generation,
    strict_new,
)

OUT = REPO / "CAIN42_RSI_OW1_OPENWORLD_2026-12-12"
OUT.mkdir(exist_ok=True)
PRE = OUT / "OW1_PREREGISTRATION.json"
TSA = OUT / "OW1_TSA.json"
RES = OUT / "OW1_RESULTS.json"
RAW = OUT / "OW1_RAW_ROWS.jsonl"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
CODE_FILES = ("cain/meta_evo_v9/atom_dsl.py", "cain/meta_evo_v9/generational_atoms.py",
              "cain/meta_evo_v9/phase_rsi_ow1.py")

N_SEEDS = 16
N_IN = 8
N_OUT = 8
POOL_N = 200
CAP = 20
K1 = 10
CAL_SEED = 99991
SENT = -10**9
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "REUSE5")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- substrate
G2 = strict_new(DSL_ATOMS, build_generation(DSL_ATOMS, limit=40, seed=7))
CAT = {**DSL_ATOMS, **G2}
NAMES = sorted(CAT)
R = REDUCERS["sum"]


def atom_value(fn, x):
    try:
        return int(R(fn(x)))
    except Exception:
        return SENT


def make_pool(seed, n=POOL_N):
    rng = random.Random(seed)
    return [[rng.choice(POOL) for _ in range(rng.randint(3, 4))] for _ in range(n)]


def signature(fn, pool):
    return tuple(atom_value(fn, x) for x in pool)


def build_novel():
    """Depth-3 base compositions outside the catalog (candidate generators)."""
    novel = {}
    for f in BASE_OPS:
        for g in BASE_OPS:
            for h in BASE_OPS:
                if (f == "id" and g == "id") or (g == "id" and h == "id"):
                    continue
                name = f"{f}_o_{g}_o_{h}"
                if name in CAT:
                    continue
                ff, gg, hh = BASE_OPS[f], BASE_OPS[g], BASE_OPS[h]
                novel[name] = (lambda xs, _f=ff, _g=gg, _h=hh: _f(_g(_h(xs))))
    return novel


NOVEL = build_novel()


def pred_matrix(pool):
    return np.array([[atom_value(CAT[a], x) for a in NAMES] for x in pool], dtype=np.int64)


def truth_vector(fn, pool):
    return np.array([atom_value(fn, x) for x in pool], dtype=np.int64)


# ------------------------------------------------------------- identification
def _entropy(pred, q, C):
    _, cnt = np.unique(pred[q, C], return_counts=True)
    p = cnt / cnt.sum()
    return float(-(p * np.log(p + 1e-12)).sum())


def identify(pred, truth_vals, mode, seed, cap=CAP):
    """Return (stage1, candle, used_queries, designer_lookups).

    stage1 in {"singleton", "empty", "cap"}.
    candle is the surviving catalog index when stage1 == "singleton".
    """
    qcount = pred.shape[0]
    C = np.arange(pred.shape[1])
    rng = random.Random(seed)
    used = []
    used_mask = np.zeros(qcount, dtype=bool)
    lookups = 0
    stage1 = "cap"
    for step in range(cap):
        if mode == "PASSIVE":
            q = next(i for i in range(qcount) if not used_mask[i])
        elif mode == "RANDOM":
            q = rng.randrange(qcount)
        else:
            best, best_e = 0, -1.0
            for qi in range(qcount):
                if used_mask[qi]:
                    continue
                e = _entropy(pred, qi, C)
                lookups += int(len(C))
                if e > best_e:
                    best_e, best = e, qi
            q = best
        y = truth_vals[q]
        C = C[pred[q, C] == y]
        used.append(q)
        used_mask[q] = True
        if len(C) <= 1:
            stage1 = "singleton" if len(C) == 1 else "empty"
            break
    candle = int(C[0]) if stage1 == "singleton" else None
    return stage1, candle, used, lookups


def _sample(rng, pool_mask, m):
    idx = [i for i in range(len(pool_mask)) if pool_mask[i]]
    return rng.sample(idx, min(m, len(idx)))


def apply_validation(stage1, candle, used, truth_vals, pred, seed, atom, arm):
    """Return (decision, validation_probes, disagreements)."""
    if arm in ("PASSIVE", "RANDOM", "ACTIVE"):
        return ("accept" if stage1 == "singleton" else "no_decision"), [], 0
    if stage1 != "singleton":
        return "no_decision", [], 0
    used_mask = np.zeros(pred.shape[0], dtype=bool)
    used_mask[used] = True
    if arm == "REUSE5":
        rng = random.Random(f"ow1|reuse|{seed}|{atom}|5")
        probes = _sample(rng, used_mask, 5)
    elif arm == "VAL5":
        rng = random.Random(f"ow1|val|{seed}|{atom}|5")
        probes = _sample(rng, ~used_mask, 5)
    else:  # VAL10 = nested VAL5 probes + 5 fresh
        rng = random.Random(f"ow1|val|{seed}|{atom}|5")
        first = _sample(rng, ~used_mask, 5)
        rng2 = random.Random(f"ow1|val|{seed}|{atom}|10")
        mask = ~used_mask.copy()
        mask[first] = False
        extra = _sample(rng2, mask, 5)
        probes = first + extra
    bad = sum(int(truth_vals[q] != pred[q, candle]) for q in probes)
    return ("accept" if bad == 0 else "abstain"), probes, bad


def run_atom(pred, truth_vals, truth_idx, seed, atom, world):
    rows = []
    base = {}
    for mode in ("PASSIVE", "RANDOM", "ACTIVE"):
        st1, candle, used, lookups = identify(pred, truth_vals, mode, seed)
        base[mode] = (st1, candle, used, lookups)
    for arm in ARMS:
        src = "ACTIVE" if arm.startswith("VAL") or arm == "REUSE5" else arm
        st1, candle, used, lookups = base[src]
        decision, probes, bad = apply_validation(st1, candle, used, truth_vals,
                                                  pred, seed, atom, arm)
        accept = decision == "accept"
        correct = accept and truth_idx is not None and candle == truth_idx
        rows.append({
            "world": world, "seed": seed, "atom": atom, "arm": arm,
            "stage1": st1, "candle": (NAMES[candle] if candle is not None else None),
            "queries": len(used) + len(probes),
            "ident_queries": len(used),
            "validation_queries": len(probes),
            "validation_disagreements": bad,
            "decision": decision,
            "accept": accept,
            "correct_accept": bool(correct),
            "success_at_10": bool(correct and len(used) <= K1),
            "designer_lookups": lookups,
        })
    return rows


# --------------------------------------------------------------- statistics
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 6), round((c + h) / d, 6)]


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return round(min(1.0, 2 * tail), 6)


def boot_diff(pairs, reps=5000, seed=424242):
    rng = random.Random(seed)
    n = len(pairs)
    vals = []
    for _ in range(reps):
        s = sum(pairs[rng.randrange(n)] for _ in range(n)) / n
        vals.append(s)
    vals.sort()
    return [round(vals[int(0.025 * reps)], 6), round(vals[int(0.975 * reps) - 1], 6)]


def _paired(rows, arm_a, arm_b, world, field):
    idx = {}
    for r in rows:
        if r["world"] != world:
            continue
        idx[(r["seed"], r["atom"], r["arm"])] = r[field]
    keys = sorted({(r["seed"], r["atom"]) for r in rows
                   if r["world"] == world and r["arm"] == arm_a})
    a = [int(idx[(s, h, arm_a)]) for s, h in keys]
    b = [int(idx[(s, h, arm_b)]) for s, h in keys]
    return keys, a, b


# ---------------------------------------------------------------- prereg
def select_atoms(seeds, pools):
    cal = make_pool(CAL_SEED, 400)
    cat_sigs = {signature(CAT[a], cal) for a in NAMES}

    # IN-WORLD: HO-21 rule, ACTIVE-separable on the calibration pool.
    cal_pred = pred_matrix(cal)
    ordered = sorted(G2, key=lambda n: hashlib.sha256(f"ow1in|{n}".encode()).hexdigest())
    in_world = []
    for name in ordered:
        idx = NAMES.index(name)
        tv = truth_vector(CAT[name], cal)
        st1, candle, used, _ = identify(cal_pred, tv, "ACTIVE", 0)
        if st1 == "singleton" and candle == idx and len(used) <= K1:
            in_world.append(name)
        if len(in_world) >= N_IN:
            break
    if len(in_world) < N_IN:
        raise RuntimeError("not enough calibrated in-world atoms")

    # OUT-WORLD: distinct from the catalog on calibration AND every pool.
    def distinct_on(fn, pool, cat_sigs_local):
        return signature(fn, pool) not in cat_sigs_local

    pool_sigs = [{signature(CAT[a], pool) for a in NAMES} for pool in pools]
    out_world = []
    ordered_out = sorted(NOVEL, key=lambda n: hashlib.sha256(f"ow1out|{n}".encode()).hexdigest())
    for name in ordered_out:
        fn = NOVEL[name]
        if not distinct_on(fn, cal, cat_sigs):
            continue
        ok = True
        for pi, pool in enumerate(pools):
            if not distinct_on(fn, pool, pool_sigs[pi]):
                ok = False
                break
        if ok:
            out_world.append(name)
        if len(out_world) >= N_OUT:
            break
    if len(out_world) < N_OUT:
        raise RuntimeError("not enough globally distinct out-world atoms")
    return in_world, out_world


def preregister():
    dr = get_drand_beacon()
    if dr.get("source") != "drand_public_latest":
        raise SystemExit("REFUSING non-drand beacon")
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_SEEDS:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big")
        s = s % 90000 + 4400000
        if s not in seeds:
            seeds.append(s)
        i += 1
    pools = [make_pool(s) for s in seeds]
    in_world, out_world = select_atoms(seeds, pools)
    pre = {
        "schema": "cain42.rsi_ow1.openworld.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "study_id": "RSI-OW-1-OPEN-WORLD-IDENTIFICATION",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "drand_beacon": dr,
        "seeds": seeds,
        "in_world_atoms": in_world,
        "out_world_atoms": out_world,
        "catalog_size": len(NAMES),
        "pool_size": POOL_N,
        "cap": CAP,
        "K1": K1,
        "arms": list(ARMS),
        "design": ("catalog = 103 list->list atoms, readout sum(atom(x)); "
                   "in-world truths are calibrated catalog atoms; out-world truths are "
                   "depth-3 base compositions absent from the catalog and distinct from "
                   "every catalog atom on every confirmatory pool, so any accepted "
                   "catalog identity is wrong; arms share the observation budget and "
                   "the ACTIVE identification trajectory"),
        "hypotheses": {
            "C0_calibration": "ACTIVE in-world success@10 >= 0.95",
            "H1_primary": "out-world accept(ACTIVE) - accept(PASSIVE) >= 0.15, bootstrap 95% lower > 0, McNemar p < 0.05",
            "H2_repair": "out-world accept(VAL10) <= 0.60 x ACTIVE and <= 0.50",
            "H3_dose": "out-world accept(VAL10) < accept(VAL5) (second block detects >=1 new case)",
            "H4_non_inferiority": "in-world success@10(VAL10) >= ACTIVE - 0.05",
            "H5_overhead": "in-world mean queries(VAL10) <= ACTIVE + 10.5",
            "C1_instrument": "|out-world accept(REUSE5) - accept(ACTIVE)| <= 0.001",
        },
        "primary_endpoint": "H1_primary",
        "secondary_endpoints": ["C0_calibration", "H2_repair", "H3_dose",
                                "H4_non_inferiority", "H5_overhead", "C1_instrument"],
        "statistics": {
            "unit": "(seed, atom); 16 seeds x 8 atoms per world",
            "paired": True,
            "ci": "percentile bootstrap over paired differences, 5000 reps",
            "mcnemar": "exact two-sided binomial",
            "multiplicity": "primary H1; secondaries reported with Holm-adjusted p where applicable",
        },
        "selection_rule": ("IN: G2 atoms solved by ACTIVE on calibration pool (seed 99991) in <=10 queries, "
                           "hash order. OUT: depth-3 base compositions not behaviourally equal to any catalog "
                           "atom on calibration and all confirmatory pools, hash order. Selection is "
                           "identifiability-only and independent of arm outcomes."),
        "exploratory_pilot_disclosure": (
            "A non-preregistered pilot on one arbitrary pool (seed 7001, PILOT_RAW.json) "
            "gave: OUT-world singleton 3/8 PASSIVE, 5/8 RANDOM, 6/8 ACTIVE (ACTIVE mean "
            "2.375 queries); IN-world ACTIVE singleton 6/8; fresh-probe validation of the "
            "6 ACTIVE OUT singletons detected 4 and falsely accepted 2 (VAL5 and VAL10 "
            "identical on this small sample). It motivated H1 and the VAL arms; it is not "
            "part of the confirmatory sample. An earlier ad-hoc variant with a different "
            "validation sampling rule detected 3/6, showing the detection count is "
            "rule-dependent and must be frozen."),
        "code_hashes": {f: sha(REPO / f) for f in CODE_FILES},
    }
    PRE.write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(PRE)
    TSA.write_text(json.dumps({"rfc3161_verified": ok, "rfc3161_tsa": tsa,
                               "stamped_file": PRE.name}, indent=1) + "\n")
    print(json.dumps({"seeds": seeds, "in_world": in_world,
                      "out_world": out_world, "rfc3161": ok}, indent=1))
    return 0


def load_frozen():
    pre = json.loads(PRE.read_text())
    bad = [f for f, h in pre["code_hashes"].items() if sha(REPO / f) != h]
    if bad:
        raise SystemExit(f"REFUSING: frozen code changed: {bad}")
    return pre


# --------------------------------------------------------------------- run
def run():
    pre = load_frozen()
    tsa = json.loads(TSA.read_text())
    t0 = time.perf_counter()
    rows = []
    per_seed_atom_evals = 0
    for seed in pre["seeds"]:
        pool = make_pool(seed)
        pred = pred_matrix(pool)
        per_seed_atom_evals += pred.size
        for atom in pre["in_world_atoms"]:
            tv = truth_vector(CAT[atom], pool)
            rows.extend(run_atom(pred, tv, NAMES.index(atom), seed, atom, "IN"))
        for atom in pre["out_world_atoms"]:
            tv = truth_vector(NOVEL[atom], pool)
            rows.extend(run_atom(pred, tv, None, seed, atom, "OUT"))
    elapsed = time.perf_counter() - t0
    with RAW.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")

    def rate(world, arm, field="accept"):
        sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
        return sum(1 for r in sel if r[field]) / len(sel), len(sel)

    metrics = {}
    for world in ("IN", "OUT"):
        metrics[world] = {}
        for arm in ARMS:
            sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
            n = len(sel)
            accepts = sum(1 for r in sel if r["accept"])
            correct = sum(1 for r in sel if r["correct_accept"])
            success10 = sum(1 for r in sel if r["success_at_10"])
            metrics[world][arm] = {
                "n": n,
                "accept_rate": round(accepts / n, 6),
                "accept_wilson95": wilson(accepts, n),
                "correct_accept_rate": round(correct / n, 6),
                "success_at_10": round(success10 / n, 6),
                "mean_queries": round(st.fmean(r["queries"] for r in sel), 4),
                "mean_ident_queries": round(st.fmean(r["ident_queries"] for r in sel), 4),
                "mean_designer_lookups": round(st.fmean(r["designer_lookups"] for r in sel), 1),
                "stage1": {k: sum(1 for r in sel if r["stage1"] == k)
                           for k in ("singleton", "empty", "cap")},
                "decisions": {k: sum(1 for r in sel if r["decision"] == k)
                              for k in ("accept", "abstain", "no_decision")},
            }

    # paired tests
    keys, a, p = _paired(rows, "ACTIVE", "PASSIVE", "OUT", "accept")
    diffs = [x - y for x, y in zip(a, p)]
    ceil = sum(diffs) / len(diffs)
    ci = boot_diff(diffs)
    b = sum(1 for x, y in zip(a, p) if x == 1 and y == 0)
    c = sum(1 for x, y in zip(a, p) if x == 0 and y == 1)
    h1_p = mcnemar_exact(b, c)

    keys5, v5, v10 = _paired(rows, "VAL5", "VAL10", "OUT", "accept")
    gain = sum(1 for x, y in zip(v5, v10) if y == 0 and x == 1)
    loss = sum(1 for x, y in zip(v5, v10) if y == 1 and x == 0)

    ki, ai, vi10 = _paired(rows, "ACTIVE", "VAL10", "IN", "success_at_10")
    in_diff = sum(x - y for x, y in zip(vi10, ai)) / len(ai)
    in_ci = boot_diff([x - y for x, y in zip(vi10, ai)])

    q_act = st.fmean(r["queries"] for r in rows if r["world"] == "IN" and r["arm"] == "ACTIVE")
    q_val10 = st.fmean(r["queries"] for r in rows if r["world"] == "IN" and r["arm"] == "VAL10")

    checks = {
        "C0_calibration": metrics["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_primary": (ceil >= 0.15 and ci[0] > 0 and h1_p < 0.05),
        "H2_repair": (metrics["OUT"]["VAL10"]["accept_rate"] <= 0.60 * metrics["OUT"]["ACTIVE"]["accept_rate"]
                      and metrics["OUT"]["VAL10"]["accept_rate"] <= 0.50),
        "H3_dose": gain >= 1,
        "H4_non_inferiority": (metrics["IN"]["VAL10"]["success_at_10"] >=
                               metrics["IN"]["ACTIVE"]["success_at_10"] - 0.05),
        "H5_overhead": q_val10 <= q_act + 10.5,
        "C1_instrument": abs(metrics["OUT"]["REUSE5"]["accept_rate"] -
                             metrics["OUT"]["ACTIVE"]["accept_rate"]) <= 0.001,
    }

    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_primary"]:
        verdict = "CLOSED_WORLD_ACTIVE_ROBUST"
    elif not checks["H2_repair"]:
        verdict = "OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_VALIDATION_INSUFFICIENT"
    elif not checks["H4_non_inferiority"]:
        verdict = "OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_NONINFERIORITY_FAILED"
    else:
        verdict = "OPEN_WORLD_OVERCONFIDENCE_CONFIRMED_VALIDATION_RECOVERS"

    payload = {
        "schema": "cain42.rsi_ow1.openworld.results.v1",
        "status_line": STATUS,
        "study_id": pre["study_id"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "preregistration_sha256": sha(PRE),
        "rfc3161": tsa,
        "verdict": verdict,
        "primary": {
            "estimate_accept(ACTIVE)-accept(PASSIVE)_OUT": round(ceil, 6),
            "bootstrap95": ci,
            "mcnemar_b": b, "mcnemar_c": c, "mcnemar_p": h1_p,
        },
        "dose_response": {"VAL5_accept_OUT": metrics["OUT"]["VAL5"]["accept_rate"],
                          "VAL10_accept_OUT": metrics["OUT"]["VAL10"]["accept_rate"],
                          "second_block_new_detections": gain,
                          "reverse_cases": loss},
        "in_world_non_inferiority": {
            "estimate_success10(VAL10)-success10(ACTIVE)": round(in_diff, 6),
            "bootstrap95": in_ci,
            "ACTIVE": metrics["IN"]["ACTIVE"]["success_at_10"],
            "VAL10": metrics["IN"]["VAL10"]["success_at_10"],
        },
        "checks": checks,
        "metrics": metrics,
        "compute": {
            "wall_seconds": round(elapsed, 2),
            "identifications": len(pre["seeds"]) * (len(pre["in_world_atoms"]) + len(pre["out_world_atoms"])),
            "precompute_atom_evals_total": per_seed_atom_evals,
            "precompute_atom_evals_per_pool": per_seed_atom_evals // len(pre["seeds"]),
            "note": ("queries are observations of the hidden system; designer_lookups are "
                     "internal candidate x probe comparisons. ACTIVE trades internal compute "
                     "for queries; the precompute matrix is an additional real cost."),
        },
        "standing_status": STATUS,
        "external_replications": 0,
    }
    RES.write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps({"verdict": verdict, "checks": checks,
                      "H1": payload["primary"], "dose": payload["dose_response"],
                      "in_world": payload["in_world_non_inferiority"],
                      "wall_s": payload["compute"]["wall_seconds"]}, indent=1))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "preregister":
        sys.exit(preregister())
    if cmd == "run":
        sys.exit(run())
    raise SystemExit("usage: phase_rsi_ow1.py [preregister|run]")
