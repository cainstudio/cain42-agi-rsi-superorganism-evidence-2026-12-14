"""RSI-OW-5 - calibrate with uncertainty: a UCB certification policy.

OW-4's point estimate of observability improved prediction (MAE 0.192 -> 0.132)
but missed absolute calibration (0.132 > 0.05) and its adaptive policy was safe
mainly by refusing 33% of atoms.  OW-5 tests whether an uncertainty-aware
estimate fixes this:

  1. Estimate the per-probe detection probability p_det directly from
     development validation batteries (8 seeds x 80 probes per atom), instead
     of deriving it from q*o on condition probes.
  2. Form Wilson bounds: p0_ucb and p_det_lcb.
  3. Certify only when residual_ucb(m) = p0_ucb * (1-p_det_lcb)^m <= 0.15.

Arms: ACTIVE, VAL10/20/40, ADAPT_UCB (the proposal), ADAPT_POINT (same rule
with point estimates), REUSE5, PASSIVE, RANDOM.  Validation batteries are
nested 80-probe lists.

Frozen gates
------------
  C0  IN ACTIVE success@10 >= 0.95
  H1  point model calibrated: MAE over atom x {ACTIVE,VAL10,VAL20,VAL40} <= 0.05
  H2  UCB coverage: observed residual <= residual_ucb in >= 90% of
      atom x {VAL10,VAL20,VAL40} cells
  H3  ADAPT_UCB false-accept <= 0.15, refuse <= 0.40, mean queries <= VAL40
  H4  UCB not worse than point policy: accept(UCB) <= accept(POINT)+0.02 and
      mean queries(UCB) <= mean queries(POINT)+5.0
  H5  nested monotonicity 100% and aggregate VAL10>=VAL20>=VAL40
  H6  IN VAL40 success@10 >= ACTIVE - 0.05

Verdicts
--------
  CALIBRATION_FAILED
  POINT_MODEL_MISCALIBRATED
  UCB_COVERAGE_FAILS
  UCB_ADAPTIVE_WORKS
  UCB_ADAPTIVE_INSUFFICIENT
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
from cain.meta_evo_v9 import phase_rsi_ow1 as ow1  # noqa: E402

OUT = REPO / "CAIN42_RSI_OW5_UCB_2026-12-12"
OUT.mkdir(exist_ok=True)
PRE = OUT / "OW5_PREREGISTRATION.json"
TSA = OUT / "OW5_TSA.json"
RES = OUT / "OW5_RESULTS.json"
RAW = OUT / "OW5_RAW_ROWS.jsonl"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
CODE_FILES = ("cain/meta_evo_v9/atom_dsl.py", "cain/meta_evo_v9/generational_atoms.py",
              "cain/meta_evo_v9/phase_rsi_ow1.py", "cain/meta_evo_v9/phase_rsi_ow5.py")

N_SEEDS = 16
DEV_SEEDS = (7501, 7502, 7503, 7504, 7505, 7506, 7507, 7508)
N_NEAR = 12
N_IN = 4
POOL_N = 200
CAP = 20
K1 = 10
TARGET = 0.15
MAX_VAL = 80
MIN_VAL = 5
DEV_BATTERY = 80
Z = 1.959963984540054
CAL_SEED = 99991
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL10", "VAL20", "VAL40",
        "ADAPT_UCB", "ADAPT_POINT", "REUSE5")
NAMES = ow1.NAMES
CAT = ow1.CAT
VIS = (("always", lambda x: True),
       ("len4", lambda x: len(x) == 4),
       ("len4_pos", lambda x: len(x) == 4 and x[0] > 0))


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def make_pool(seed, n=POOL_N):
    return ow1.make_pool(seed, n)


def pred_matrix(pool):
    return ow1.pred_matrix(pool)


def truth_vector(fn, pool):
    return ow1.truth_vector(fn, pool)


def signature(fn, pool):
    return ow1.signature(fn, pool)


# ------------------------------------------------------------- near family 5
def conds5():
    out = []
    for v in sorted(set(ow1.POOL)):
        out.append((f"penult=={v}", (lambda x, _v=v: len(x) > 1 and x[-2] == _v)))
        out.append((f"third=={v}", (lambda x, _v=v: len(x) > 2 and x[2] == _v)))
    for r in range(7):
        out.append((f"sum7=={r}", (lambda x, _r=r: sum(x) % 7 == _r)))
    return out


CONDS5 = conds5()


def q_on(cond, pool):
    return sum(1 for x in pool if cond(x)) / len(pool)


def make_near(parent_fn, cond, vis, delta):
    def fn(xs):
        out = parent_fn(xs)
        return [v + delta for v in out] if (cond(xs) and vis(xs)) else out
    return fn


def wilson(k, n, z=Z):
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - h) / d), min(1.0, (c + h) / d)


def m_for(p0, pdet, target=TARGET, cap=MAX_VAL, lo=MIN_VAL):
    if pdet <= 0:
        return None
    for m in range(lo, cap + 1):
        if p0 * (1 - pdet) ** m <= target:
            return m
    return None


def profile_atom(fn, name, cond, dev_pools, dev_preds, parent):
    singles, nprobe, ndis = 0, 0, 0
    candle_parent = []
    for ds, (pool, pred) in enumerate(zip(dev_pools, dev_preds)):
        tv = truth_vector(fn, pool)
        st1, candle, used, _ = ow1.identify(pred, tv, "ACTIVE", ds)
        if st1 == "singleton":
            candle_parent.append(1 if NAMES[candle] == parent else 0)
            singles += 1
            mask = np.zeros(pred.shape[0], dtype=bool)
            mask[used] = True
            rng = random.Random(f"ow5|dev|{name}|{ds}")
            probes = ow1._sample(rng, ~mask, DEV_BATTERY)
            for q in probes:
                nprobe += 1
                ndis += int(tv[q] != pred[q, candle])
        else:
            candle_parent.append(0)
    p0 = singles / len(dev_pools)
    p0_ucb = wilson(singles, len(dev_pools))[1]
    pdet = ndis / nprobe if nprobe else 0.0
    pdet_lcb = wilson(ndis, nprobe)[0] if nprobe else 0.0
    return {
        "atom": name, "parent": parent, "q_dev": round(st.fmean(
            q_on(cond, p) for p in dev_pools), 4),
        "p0_mean": round(p0, 6), "p0_ucb": round(p0_ucb, 6),
        "pdet_mean": round(pdet, 6), "pdet_lcb": round(pdet_lcb, 6),
        "n_dev_probes": nprobe, "n_dev_disagree": ndis,
        "candle_parent_rate": round(st.fmean(candle_parent), 4) if candle_parent else 0.0,
        "m_ucb": m_for(p0_ucb, pdet_lcb),
        "m_point": m_for(p0, pdet),
        "ucb5": round(p0_ucb * (1 - pdet_lcb) ** 5, 6),
        "point5": round(p0 * (1 - pdet) ** 5, 6),
    }


def assign_one(parent, idx, used_conds, used_parents, cal, cal_sigs, dev_pools,
               dev_preds, confirm_pools, confirm_sigs):
    if parent in used_parents:
        return None, None
    p = CAT[parent]
    vis = VIS[idx % len(VIS)][1]
    order = CONDS5[idx % len(CONDS5):] + CONDS5[:idx % len(CONDS5)]
    deltas = (1, -1, 3)
    deltas = deltas[idx % 3:] + deltas[:idx % 3]
    for cond_name, cond in order:
        if cond_name in used_conds:
            continue
        q_cal = q_on(cond, cal)
        if not (0.02 <= q_cal <= 0.15):
            continue
        for delta in deltas:
            fn = make_near(p, cond, vis, delta)
            if signature(fn, cal) in cal_sigs:
                continue
            if not all(signature(fn, pool) not in confirm_sigs[i]
                       for i, pool in enumerate(confirm_pools)):
                continue
            if not all(0.015 <= q_on(cond, pool) <= 0.15 for pool in dev_pools):
                continue
            name = f"NEAR5:{parent}|{cond_name}|d{delta}"
            rec = profile_atom(fn, name, cond, dev_pools, dev_preds, parent)
            if rec["candle_parent_rate"] < 1.0 or rec["pdet_mean"] <= 0:
                continue
            rec.update({"condition": cond_name, "delta": delta,
                        "vis": VIS[idx % len(VIS)][0]})
            return rec, cond_name
    return None, None


# ------------------------------------------------------------------ validation
def apply_validation(stage1, candle, used, truth_vals, pred, seed, atom, arm,
                     m_ucb, m_point):
    if arm in ("PASSIVE", "RANDOM", "ACTIVE"):
        return ("accept" if stage1 == "singleton" else "no_decision"), [], 0
    if stage1 != "singleton":
        return "no_decision", [], 0
    used_mask = np.zeros(pred.shape[0], dtype=bool)
    used_mask[used] = True
    if arm == "REUSE5":
        rng = random.Random(f"ow5|reuse|{seed}|{atom}")
        probes = ow1._sample(rng, used_mask, 5)
    else:
        rng = random.Random(f"ow5|val|{seed}|{atom}")
        probes = ow1._sample(rng, ~used_mask, MAX_VAL)
        if arm == "ADAPT_UCB":
            if m_ucb is None:
                return "certify_impossible", [], 0
            probes = probes[:m_ucb]
        elif arm == "ADAPT_POINT":
            if m_point is None:
                return "certify_impossible", [], 0
            probes = probes[:m_point]
        else:
            probes = probes[:int(arm[3:])]
    bad = sum(int(truth_vals[q] != pred[q, candle]) for q in probes)
    return ("accept" if bad == 0 else "abstain"), probes, bad


def run_atom(pred, truth_vals, truth_idx, seed, atom, world, mu, mp):
    base = {}
    for mode in ("PASSIVE", "RANDOM", "ACTIVE"):
        st1, candle, used, lookups = ow1.identify(pred, truth_vals, mode, seed)
        base[mode] = (st1, candle, used, lookups)
    rows = []
    for arm in ARMS:
        src = "ACTIVE" if (arm.startswith("VAL") or arm.startswith("ADAPT") or
                           arm == "REUSE5") else arm
        st1, candle, used, lookups = base[src]
        decision, probes, bad = apply_validation(st1, candle, used, truth_vals,
                                                  pred, seed, atom, arm, mu, mp)
        accept = decision == "accept"
        correct = accept and truth_idx is not None and candle == truth_idx
        rows.append({"world": world, "seed": seed, "atom": atom, "arm": arm,
                     "stage1": st1,
                     "candle": NAMES[candle] if candle is not None else None,
                     "queries": len(used) + len(probes),
                     "ident_queries": len(used),
                     "validation_queries": len(probes),
                     "validation_disagreements": bad,
                     "decision": decision, "accept": accept,
                     "correct_accept": bool(correct),
                     "success_at_10": bool(correct and len(used) <= K1),
                     "designer_lookups": lookups,
                     "m_ucb": mu, "m_point": mp})
    return rows


# ---------------------------------------------------------------- statistics
def rates(rows, world, arm):
    sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
    n = len(sel)
    return {"n": n,
            "accept_rate": sum(r["accept"] for r in sel) / n,
            "success_at_10": sum(r["success_at_10"] for r in sel) / n,
            "certify": sum(r["decision"] == "certify_impossible" for r in sel) / n,
            "mean_queries": st.fmean(r["queries"] for r in sel)}


# ------------------------------------------------------------------- prereg
def preregister():
    dr = get_drand_beacon()
    if dr.get("source") != "drand_public_latest":
        raise SystemExit("REFUSING non-drand beacon")
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_SEEDS:
        s = (int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big")
             % 90000 + 4800000)
        if s not in seeds:
            seeds.append(s)
        i += 1
    confirm_pools = [make_pool(s) for s in seeds]
    confirm_sigs = [{signature(CAT[a], pool) for a in NAMES} for pool in confirm_pools]
    dev_pools = [make_pool(s) for s in DEV_SEEDS]
    dev_preds = [pred_matrix(p) for p in dev_pools]
    cal = make_pool(CAL_SEED, 400)
    cal_sigs = {signature(CAT[a], cal) for a in NAMES}
    parents = sorted(NAMES, key=lambda n: hashlib.sha256(f"ow5p|{n}".encode()).hexdigest())

    used_conds, used_parents, cands = set(), set(), []
    for idx, parent in enumerate(parents):
        rec, cond = assign_one(parent, idx, used_conds, used_parents, cal, cal_sigs,
                               dev_pools, dev_preds, confirm_pools, confirm_sigs)
        if rec is None:
            continue
        cands.append(rec)
        used_conds.add(cond)
        used_parents.add(parent)
    if len(cands) < N_NEAR:
        raise RuntimeError(f"only {len(cands)} candidates")
    cands.sort(key=lambda r: r["pdet_mean"])
    low, high = cands[:4], cands[-4:]
    mid = cands[4:-4][:4]
    if len(mid) < 4:
        raise RuntimeError("not enough mid-pdet candidates")
    for c in low:
        c["stratum"] = "low_pdet"
    for c in mid:
        c["stratum"] = "mid_pdet"
    for c in high:
        c["stratum"] = "high_pdet"
    near = low + mid + high
    if len({n["condition"] for n in near}) < N_NEAR:
        raise RuntimeError("duplicate conditions")

    cal_pred = pred_matrix(cal)
    ordered = sorted(ow1.G2, key=lambda n: hashlib.sha256(f"ow5in|{n}".encode()).hexdigest())
    in_world = []
    for name in ordered:
        idx = NAMES.index(name)
        st1, candle, used, _ = ow1.identify(cal_pred, truth_vector(CAT[name], cal), "ACTIVE", 0)
        if st1 == "singleton" and candle == idx and len(used) <= K1:
            in_world.append(name)
        if len(in_world) >= N_IN:
            break
    if len(in_world) < N_IN:
        raise RuntimeError("not enough in-world atoms")

    pre = {
        "schema": "cain42.rsi_ow5.ucb.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "study_id": "RSI-OW-5-UCB-CALIBRATION",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "drand_beacon": dr,
        "seeds": seeds,
        "dev_seeds": list(DEV_SEEDS),
        "in_world_atoms": in_world,
        "near_atoms": near,
        "catalog_size": len(NAMES),
        "pool_size": POOL_N,
        "cap": CAP,
        "K1": K1,
        "TARGET": TARGET,
        "MAX_VAL": MAX_VAL,
        "MIN_VAL": MIN_VAL,
        "DEV_BATTERY": DEV_BATTERY,
        "arms": list(ARMS),
        "model": ("p_det estimated directly from 8 x 80 development probes per atom; "
                  "Wilson bounds p0_ucb, p_det_lcb; residual_ucb(m)=p0_ucb*(1-p_det_lcb)^m."),
        "adaptive_rule": ("ADAPT_UCB: smallest m in [5,80] with residual_ucb(m)<=0.15, "
                          "else CERTIFY_IMPOSSIBLE. ADAPT_POINT uses the point estimates."),
        "design": ("12 new rare-exception primitives selected across measured p_det "
                   "(4 low, 4 mid, 4 high), distinct conditions, candle==parent on every "
                   "dev singleton; 16 fresh seeds; nested 80-probe battery; direct "
                   "dev-battery estimation instead of q*o."),
        "hypotheses": {
            "C0_calibration": "IN ACTIVE success@10 >= 0.95",
            "H1_point_calibration": "MAE(point, observed) over atom x {ACTIVE,VAL10,VAL20,VAL40} <= 0.05",
            "H2_ucb_coverage": "observed <= UCB in >= 90% of atom x {VAL10,VAL20,VAL40} cells",
            "H3_adaptive": "ADAPT_UCB accept <= 0.15, certify <= 0.40, mean queries <= VAL40",
            "H4_vs_point": "accept(UCB) <= accept(POINT)+0.02 and mean(UCB) <= mean(POINT)+5.0",
            "H5_nested": "accept(VAL40)=>VAL20=>VAL10 in 100% and aggregate non-increasing",
            "H6_non_inferiority": "IN VAL40 success@10 >= ACTIVE - 0.05",
        },
        "primary_endpoint": "H2_ucb_coverage",
        "secondary_endpoints": ["C0_calibration", "H1_point_calibration", "H3_adaptive",
                                "H4_vs_point", "H5_nested", "H6_non_inferiority"],
        "statistics": {"unit": "(seed, atom)", "seeds": N_SEEDS,
                       "near_atoms": len(near), "observations_per_arm": N_SEEDS * len(near)},
        "code_hashes": {f: sha(REPO / f) for f in CODE_FILES},
    }
    PRE.write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(PRE)
    TSA.write_text(json.dumps({"rfc3161_verified": ok, "rfc3161_tsa": tsa,
                               "stamped_file": PRE.name}, indent=1) + "\n")
    print(json.dumps({"seeds": seeds, "in": in_world, "near": near,
                      "rfc3161": ok}, indent=1))
    return 0


def load_frozen():
    pre = json.loads(PRE.read_text())
    bad = [f for f, h in pre["code_hashes"].items() if sha(REPO / f) != h]
    if bad:
        raise SystemExit(f"REFUSING: frozen code changed: {bad}")
    return pre


# ----------------------------------------------------------------------- run
def run():
    pre = load_frozen()
    tsa = json.loads(TSA.read_text())
    meta = {n["atom"]: n for n in pre["near_atoms"]}
    for n in pre["near_atoms"]:
        if "vis" not in n:
            raise SystemExit("preregistration missing vis field")
    t0 = time.perf_counter()
    rows = []
    precompute = 0
    for seed in pre["seeds"]:
        pool = make_pool(seed)
        pred = pred_matrix(pool)
        precompute += pred.size
        for atom in pre["in_world_atoms"]:
            rows.extend(run_atom(pred, truth_vector(CAT[atom], pool), NAMES.index(atom),
                                 seed, atom, "IN", MAX_VAL, MAX_VAL))
        for atom, n in meta.items():
            cond = dict(CONDS5)[n["condition"]]
            vis = dict(VIS)[n["vis"]]
            fn = make_near(CAT[n["parent"]], cond, vis, n["delta"])
            rows.extend(run_atom(pred, truth_vector(fn, pool), None, seed, atom,
                                 "NEAR", n["m_ucb"], n["m_point"]))
    elapsed = time.perf_counter() - t0
    with RAW.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")

    metrics = {w: {a: rates(rows, w, a) for a in ARMS} for w in ("IN", "NEAR")}
    doses = (("ACTIVE", 0), ("VAL10", 10), ("VAL20", 20), ("VAL40", 40))
    point_pred, ucb_pred, obs = [], [], []
    for n in pre["near_atoms"]:
        for arm, m in doses:
            sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
                   and r["arm"] == arm]
            o = sum(r["accept"] for r in sel) / len(sel)
            point_pred.append(n["p0_mean"] * (1 - n["pdet_mean"]) ** m)
            ucb_pred.append(n["p0_ucb"] * (1 - n["pdet_lcb"]) ** m)
            obs.append(o)
    mae = st.fmean(abs(a - b) for a, b in zip(point_pred, obs))
    cells = [(u, o) for (arm, _), u, o in zip(doses, ucb_pred, obs) if arm != "ACTIVE"]
    coverage = sum(1 for u, o in cells if o <= u) / len(cells)

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    mono = all(
        (not idx[k + ("VAL40",)]["accept"] or idx[k + ("VAL20",)]["accept"])
        and (not idx[k + ("VAL20",)]["accept"] or idx[k + ("VAL10",)]["accept"])
        for k in keys)
    agg = [metrics["NEAR"][a]["accept_rate"] for a in ("VAL10", "VAL20", "VAL40")]

    checks = {
        "C0_calibration": metrics["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_point_calibration": mae <= 0.05,
        "H2_ucb_coverage": coverage >= 0.90,
        "H3_adaptive": (metrics["NEAR"]["ADAPT_UCB"]["accept_rate"] <= 0.15 and
                        metrics["NEAR"]["ADAPT_UCB"]["certify"] <= 0.40 and
                        metrics["NEAR"]["ADAPT_UCB"]["mean_queries"] <=
                        metrics["NEAR"]["VAL40"]["mean_queries"]),
        "H4_vs_point": (metrics["NEAR"]["ADAPT_UCB"]["accept_rate"] <=
                        metrics["NEAR"]["ADAPT_POINT"]["accept_rate"] + 0.02 and
                        metrics["NEAR"]["ADAPT_UCB"]["mean_queries"] <=
                        metrics["NEAR"]["ADAPT_POINT"]["mean_queries"] + 5.0),
        "H5_nested": (mono and all(agg[i] >= agg[i + 1] for i in range(2))),
        "H6_non_inferiority": (metrics["IN"]["VAL40"]["success_at_10"] >=
                               metrics["IN"]["ACTIVE"]["success_at_10"] - 0.05),
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_point_calibration"]:
        verdict = "POINT_MODEL_MISCALIBRATED"
    elif not checks["H2_ucb_coverage"]:
        verdict = "UCB_COVERAGE_FAILS"
    elif checks["H3_adaptive"] and checks["H4_vs_point"]:
        verdict = "UCB_ADAPTIVE_WORKS"
    else:
        verdict = "UCB_ADAPTIVE_INSUFFICIENT"

    payload = {
        "schema": "cain42.rsi_ow5.ucb.results.v1",
        "status_line": STATUS,
        "study_id": pre["study_id"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "preregistration_sha256": sha(PRE),
        "rfc3161": tsa,
        "verdict": verdict,
        "checks": checks,
        "calibration": {"mae_point": round(mae, 6),
                        "ucb_coverage": round(coverage, 6),
                        "n_cells": len(cells)},
        "per_atom": [{"atom": n["atom"], "stratum": n["stratum"],
                      "p0_mean": n["p0_mean"], "p0_ucb": n["p0_ucb"],
                      "pdet_mean": n["pdet_mean"], "pdet_lcb": n["pdet_lcb"],
                      "m_ucb": n["m_ucb"], "m_point": n["m_point"]}
                     for n in pre["near_atoms"]],
        "metrics": metrics,
        "compute": {"wall_seconds": round(elapsed, 2),
                    "identifications": len(pre["seeds"]) * (N_IN + len(pre["near_atoms"])),
                    "precompute_atom_evals_total": precompute,
                    "precompute_atom_evals_per_pool": precompute // len(pre["seeds"]),
                    "note": "queries and designer lookups are separate costs"},
        "standing_status": STATUS,
        "external_replications": 0,
    }
    RES.write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps({"verdict": verdict, "checks": checks, "mae": round(mae, 4),
                      "coverage": round(coverage, 3),
                      "near": {a: {"acc": metrics["NEAR"][a]["accept_rate"],
                                   "cert": metrics["NEAR"][a]["certify"],
                                   "q": metrics["NEAR"][a]["mean_queries"]}
                               for a in ("ACTIVE", "VAL20", "VAL40",
                                         "ADAPT_UCB", "ADAPT_POINT")},
                      "wall_s": payload["compute"]["wall_seconds"]}, indent=1))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "preregister":
        sys.exit(preregister())
    if cmd == "run":
        sys.exit(run())
    raise SystemExit("usage: phase_rsi_ow5.py [preregister|run]")
