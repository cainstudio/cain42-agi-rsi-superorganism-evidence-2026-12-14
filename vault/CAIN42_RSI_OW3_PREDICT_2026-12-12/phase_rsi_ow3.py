"""RSI-OW-3 - predict before you probe: a frozen risk model and a
risk-calibrated validation budget for open-world identification.

OW-2 showed that a fixed 10-probe validation gate detects 92% of far novelty
but only 40% of near-miss novelty, and that detection is associated with
identification depth k (rho=+0.50, post hoc).  OW-3 turns that into a
prospective, falsifiable model:

    P(false accept) ~ P(singleton after k probes) * (1 - q)^k

where q is the exception frequency, k the number of identification queries,
and P(singleton) the probability that closed-world identification stops with
a singleton at all (a capped, undecided run cannot false-accept).  All terms
are measured on development seeds only, then frozen before fresh confirmatory
seeds are drawn.

A risk-calibrated policy uses the prediction with a safety floor:
  p0_pol = max(p0_M1, 0.20)
  - if p0_pol <= R_STAR: accept without extra probes (model-certified);
  - else required m = ceil(ln(R_STAR / p0_pol) / ln(1 - q));
  - if m > 80: output CERTIFY_IMPOSSIBLE (do not pretend to certify);
  - else validate on the first m of a nested 80-probe fresh battery.

Design
------
Development seeds: 7301..7308 (fixed, used only to derive predictions).
Confirmatory: 16 fresh drand seeds.
NEAR atoms: 12 new rare-exception primitives, 4 low-q, 4 mid-q, 4 high-q,
with DISTINCT exception conditions rotated across the selected parents.

Design audit (pre-data): identification depth in this substrate is bimodal:
70 catalog atoms identify in 1.0-2.5 queries under the sum readout (and under
the full-list readout), while 33 never identify because the readout collapses
them.  There is no genuinely deep identifiable stratum, so the original
depth-stratified test is infeasible and is NOT run.  The OW-2 depth association
was confounded with unidentifiability.  OW-3 therefore tests the risk model
across exception frequency, where the substrate does provide variation.
See DESIGN_AUDIT.md.

IN atoms: 4 calibrated catalog atoms (calibration check).

Arms: PASSIVE, RANDOM, ACTIVE, VAL5, VAL10, VAL20, VAL40, ADAPTIVE, REUSE5.
Validation batteries are NESTED: VALk uses the first k of one 80-probe list,
so accept(VAL40) => accept(VAL20) => accept(VAL10) => accept(VAL5) exactly.

Frozen gates
------------
  C0  IN ACTIVE success@10 >= 0.95
  H1  analytic model calibrated: MAE(p0_M1, observed ACTIVE false-accept) <= 0.10
      and Spearman >= 0.5 across the 12 NEAR atoms
  H2  ADAPTIVE false-accept <= 0.15, CERTIFY_IMPOSSIBLE <= 0.30, and mean
      queries < VAL40 mean queries
  H3  nested monotonicity holds in 100% of cases and aggregate false-accept is
      non-increasing VAL5 >= VAL10 >= VAL20 >= VAL40
  H4  ADAPTIVE mean queries <= 0.85 x VAL40 mean queries
  H5  IN VAL40 success@10 >= ACTIVE - 0.05
  H6  comparison: MAE(empirical dev risk M2) <= MAE(analytic M1)

Verdicts
--------
  CALIBRATION_FAILED
  MODEL_NOT_CALIBRATED
  MODEL_CALIBRATED_ADAPTIVE_WORKS
  MODEL_CALIBRATED_ADAPTIVE_INSUFFICIENT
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

OUT = REPO / "CAIN42_RSI_OW3_PREDICT_2026-12-12"
OUT.mkdir(exist_ok=True)
PRE = OUT / "OW3_PREREGISTRATION.json"
TSA = OUT / "OW3_TSA.json"
RES = OUT / "OW3_RESULTS.json"
RAW = OUT / "OW3_RAW_ROWS.jsonl"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
CODE_FILES = ("cain/meta_evo_v9/atom_dsl.py", "cain/meta_evo_v9/generational_atoms.py",
              "cain/meta_evo_v9/phase_rsi_ow1.py", "cain/meta_evo_v9/phase_rsi_ow3.py")

N_SEEDS = 16
DEV_SEEDS = (7301, 7302, 7303, 7304, 7305, 7306, 7307, 7308)
N_NEAR = 12
N_IN = 4
POOL_N = 200
CAP = 20
K1 = 10
R_STAR = 0.15
MAX_VAL = 80
MIN_VAL = 5
P_FLOOR = 0.20
CAL_SEED = 99991
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "VAL20", "VAL40",
        "ADAPTIVE", "REUSE5")
NAMES = ow1.NAMES
CAT = ow1.CAT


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


# ------------------------------------------------------------- near family 3
def conds3():
    out = []
    for v in sorted(set(ow1.POOL)):
        out.append((f"second=={v}", (lambda x, _v=v: len(x) > 1 and x[1] == _v)))
        out.append((f"second=={v}&len4", (lambda x, _v=v: len(x) == 4 and x[1] == _v)))
        out.append((f"first=={v}&len3", (lambda x, _v=v: len(x) == 3 and x[0] == _v)))
    return out


CONDS3 = conds3()


def q_on(cond, pool):
    return sum(1 for x in pool if cond(x)) / len(pool)


def make_near(parent_fn, cond, delta):
    def fn(xs):
        out = parent_fn(xs)
        return [v + delta for v in out] if cond(xs) else out
    return fn


def parent_profile(parent, dev_pools, dev_preds):
    """Return [(k, singleton_flag)] for the parent on each development pool."""
    prof = []
    for pool, pred in zip(dev_pools, dev_preds):
        tv = truth_vector(CAT[parent], pool)
        st1, _, used, _ = ow1.identify(pred, tv, "ACTIVE", 0)
        prof.append((len(used), 1 if st1 == "singleton" else 0))
    return prof


def policy_m(p0, q):
    p0 = max(p0, P_FLOOR)
    if p0 <= R_STAR:
        return 0
    req = math.ceil(math.log(R_STAR / p0) / math.log(1 - q))
    if req > MAX_VAL:
        return None
    return max(MIN_VAL, req)


def assign_one(parent, prof, idx, used_conds, cal, cal_sigs, dev_pools,
               confirm_pools, confirm_sigs):
    p = CAT[parent]
    order = CONDS3[idx % len(CONDS3):] + CONDS3[:idx % len(CONDS3)]
    deltas = (1, -1, 3)
    deltas = deltas[idx % 3:] + deltas[:idx % 3]
    for cond_name, cond in order:
        if cond_name in used_conds:
            continue
        q_cal = q_on(cond, cal)
        if not (0.03 <= q_cal <= 0.08):
            continue
        for delta in deltas:
            fn = make_near(p, cond, delta)
            if signature(fn, cal) in cal_sigs:
                continue
            if not all(signature(fn, pool) not in confirm_sigs[i]
                       for i, pool in enumerate(confirm_pools)):
                continue
            qs = [q_on(cond, pool) for pool in dev_pools]
            if not all(0.015 <= q <= 0.12 for q in qs):
                continue
            p0 = st.fmean(single * (1 - q) ** k for q, (k, single) in zip(qs, prof))
            q_dev = st.fmean(qs)
            k_dev = st.fmean(k for k, _ in prof)
            single_rate = st.fmean(single for _, single in prof)
            return {"atom": f"NEAR3:{parent}|{cond_name}|d{delta}",
                    "parent": parent, "condition": cond_name, "delta": delta,
                    "q_cal": round(q_cal, 4), "q_dev": round(q_dev, 4),
                    "k_dev": round(k_dev, 3),
                    "single_rate_dev": round(single_rate, 4),
                    "p0_M1": round(p0, 6),
                    "m_adaptive": policy_m(p0, q_dev)}, cond_name
    return None, None


# ------------------------------------------------------------------ validation
def apply_validation(stage1, candle, used, truth_vals, pred, seed, atom, arm, m_adaptive):
    if arm in ("PASSIVE", "RANDOM", "ACTIVE"):
        return ("accept" if stage1 == "singleton" else "no_decision"), [], 0
    if stage1 != "singleton":
        return "no_decision", [], 0
    used_mask = np.zeros(pred.shape[0], dtype=bool)
    used_mask[used] = True
    if arm == "REUSE5":
        rng = random.Random(f"ow3|reuse|{seed}|{atom}")
        probes = ow1._sample(rng, used_mask, 5)
    else:
        rng = random.Random(f"ow3|val|{seed}|{atom}")
        probes = ow1._sample(rng, ~used_mask, MAX_VAL)
        if arm == "ADAPTIVE":
            if m_adaptive is None:
                return "certify_impossible", [], 0
            probes = probes[:m_adaptive]
        else:
            probes = probes[:int(arm[3:])]
    bad = sum(int(truth_vals[q] != pred[q, candle]) for q in probes)
    return ("accept" if bad == 0 else "abstain"), probes, bad


def run_atom(pred, truth_vals, truth_idx, seed, atom, world, m_adaptive):
    base = {}
    for mode in ("PASSIVE", "RANDOM", "ACTIVE"):
        st1, candle, used, lookups = ow1.identify(pred, truth_vals, mode, seed)
        base[mode] = (st1, candle, used, lookups)
    rows = []
    for arm in ARMS:
        src = "ACTIVE" if (arm.startswith("VAL") or arm in ("ADAPTIVE", "REUSE5")) else arm
        st1, candle, used, lookups = base[src]
        decision, probes, bad = apply_validation(st1, candle, used, truth_vals,
                                                  pred, seed, atom, arm, m_adaptive)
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
                     "m_adaptive": m_adaptive})
    return rows


# ---------------------------------------------------------------- statistics
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 6), round((c + h) / d, 6)]


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return 0.0 if den == 0 else num / den


# ------------------------------------------------------------------- prereg
def preregister():
    dr = get_drand_beacon()
    if dr.get("source") != "drand_public_latest":
        raise SystemExit("REFUSING non-drand beacon")
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_SEEDS:
        s = (int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big")
             % 90000 + 4600000)
        if s not in seeds:
            seeds.append(s)
        i += 1
    confirm_pools = [make_pool(s) for s in seeds]
    confirm_sigs = [{signature(CAT[a], pool) for a in NAMES} for pool in confirm_pools]
    dev_pools = [make_pool(s) for s in DEV_SEEDS]
    dev_preds = [pred_matrix(p) for p in dev_pools]
    cal = make_pool(CAL_SEED, 400)
    cal_sigs = {signature(CAT[a], cal) for a in NAMES}
    parents = sorted(NAMES, key=lambda n: hashlib.sha256(f"ow3p|{n}".encode()).hexdigest())
    profs = {p: parent_profile(p, dev_pools, dev_preds) for p in parents}
    identifiable = [p for p in parents
                    if st.fmean(single for _, single in profs[p]) >= 0.75]
    used_conds, cands = set(), []
    for i, parent in enumerate(identifiable):
        rec, cond = assign_one(parent, profs[parent], i, used_conds, cal, cal_sigs,
                               dev_pools, confirm_pools, confirm_sigs)
        if rec is not None:
            cands.append(rec)
            used_conds.add(cond)
    if len(cands) < N_NEAR:
        raise RuntimeError(f"only {len(cands)} identifiable near-miss candidates")
    cands.sort(key=lambda r: r["q_dev"])
    low = cands[:4]
    high = cands[-4:]
    mid = [c for c in cands[4:-4]][:4]
    if len(mid) < 4:
        raise RuntimeError("not enough mid-q candidates")
    for c in low:
        c["stratum"] = "low_q"
    for c in mid:
        c["stratum"] = "mid_q"
    for c in high:
        c["stratum"] = "high_q"
    near = low + mid + high
    if len({n["parent"] for n in near}) < N_NEAR:
        raise RuntimeError("duplicate parents in selection")
    if len({n["condition"] for n in near}) < N_NEAR:
        raise RuntimeError("duplicate conditions in selection")

    # M2 empirical development risk + checks
    for n in near:
        cond = dict(CONDS3)[n["condition"]]
        fn = make_near(CAT[n["parent"]], cond, n["delta"])
        hits = 0
        for pool, pred in zip(dev_pools, dev_preds):
            st1, _, _, _ = ow1.identify(pred, truth_vector(fn, pool), "ACTIVE", 0)
            hits += int(st1 == "singleton")
        n["p0_M2"] = round(hits / len(dev_pools), 6)

    # IN atoms
    cal_pred = pred_matrix(cal)
    ordered = sorted(ow1.G2, key=lambda n: hashlib.sha256(f"ow3in|{n}".encode()).hexdigest())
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
        "schema": "cain42.rsi_ow3.predict.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "study_id": "RSI-OW-3-PREDICT-BEFORE-PROBE",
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
        "R_STAR": R_STAR,
        "MAX_VAL": MAX_VAL,
        "MIN_VAL": MIN_VAL,
        "P_FLOOR": P_FLOOR,
        "arms": list(ARMS),
        "model": ("P(false accept) ~ P(singleton after k) * (1-q)^k; q, k and the "
                  "singleton indicator are measured on development seeds only. The "
                  "policy uses p0_pol = max(p0_M1, P_FLOOR)."),
        "adaptive_rule": ("m=0 if p0_pol<=R_STAR; else ceil(ln(R_STAR/p0_pol)/ln(1-q)); "
                          "certify_impossible if m>MAX_VAL; else max(MIN_VAL,m)."),
        "design": ("12 new rare-exception primitives (second-element / length / "
                   "first-or-last conditions, delta in {1,-1,3}), 4 low-q, 4 mid-q "
                   "and 4 high-q with distinct conditions rotated across parents; "
                   "nested 80-probe validation battery; ADAPTIVE uses the frozen m. "
                   "Depth stratification was audited and is infeasible in this "
                   "substrate (see DESIGN_AUDIT.md)."),
        "hypotheses": {
            "C0_calibration": "IN ACTIVE success@10 >= 0.95",
            "H1_calibration": "MAE(p0_M1, observed ACTIVE false-accept) <= 0.10 and Spearman >= 0.5",
            "H2_adaptive": "ADAPTIVE false-accept <= 0.15, certify_impossible <= 0.30, mean queries < VAL40",
            "H3_nested": "accept(VAL40)=>VAL20=>VAL10=>VAL5 in 100% of cases and aggregate false-accept non-increasing",
            "H4_efficiency": "ADAPTIVE mean queries <= 0.85 x VAL40",
            "H5_non_inferiority": "IN VAL40 success@10 >= ACTIVE - 0.05",
            "H6_model_comparison": "MAE(p0_M2 empirical dev, observed) <= MAE(p0_M1, observed)",
        },
        "primary_endpoint": "H1_calibration",
        "secondary_endpoints": ["C0_calibration", "H2_adaptive", "H3_nested",
                                "H4_efficiency", "H5_non_inferiority", "H6_model_comparison"],
        "statistics": {"unit": "(seed, atom)", "seeds": N_SEEDS,
                       "near_atoms": N_NEAR, "observations_per_arm": N_SEEDS * N_NEAR},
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
    near_fns = {}
    for n in pre["near_atoms"]:
        cond = dict(CONDS3)[n["condition"]]
        near_fns[n["atom"]] = make_near(CAT[n["parent"]], cond, n["delta"])
    meta = {n["atom"]: n for n in pre["near_atoms"]}
    t0 = time.perf_counter()
    rows = []
    precompute = 0
    for seed in pre["seeds"]:
        pool = make_pool(seed)
        pred = pred_matrix(pool)
        precompute += pred.size
        for atom in pre["in_world_atoms"]:
            rows.extend(run_atom(pred, truth_vector(CAT[atom], pool), NAMES.index(atom),
                                 seed, atom, "IN", MAX_VAL))
        for atom, fn in near_fns.items():
            rows.extend(run_atom(pred, truth_vector(fn, pool), None, seed, atom,
                                 "NEAR", meta[atom]["m_adaptive"]))
    elapsed = time.perf_counter() - t0
    with RAW.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")

    metrics = {}
    for world in ("IN", "NEAR"):
        metrics[world] = {}
        for arm in ARMS:
            sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
            n = len(sel)
            acc = sum(1 for r in sel if r["accept"])
            metrics[world][arm] = {
                "n": n, "accept_rate": round(acc / n, 6),
                "accept_wilson95": wilson(acc, n),
                "success_at_10": round(sum(1 for r in sel if r["success_at_10"]) / n, 6),
                "certify_impossible_rate": round(
                    sum(1 for r in sel if r["decision"] == "certify_impossible") / n, 6),
                "mean_queries": round(st.fmean(r["queries"] for r in sel), 4),
                "mean_ident_queries": round(st.fmean(r["ident_queries"] for r in sel), 4),
                "mean_designer_lookups": round(st.fmean(r["designer_lookups"] for r in sel), 1),
                "stage1": {k: sum(1 for r in sel if r["stage1"] == k)
                           for k in ("singleton", "empty", "cap")},
                "decisions": {k: sum(1 for r in sel if r["decision"] == k)
                              for k in ("accept", "abstain", "no_decision", "certify_impossible")},
            }

    obs, pred_m1, pred_m2 = [], [], []
    for n in pre["near_atoms"]:
        sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
               and r["arm"] == "ACTIVE"]
        obs.append(sum(1 for r in sel if r["accept"]) / len(sel))
        pred_m1.append(n["p0_M1"])
        pred_m2.append(n["p0_M2"])
    mae1 = st.fmean(abs(a - b) for a, b in zip(pred_m1, obs))
    mae2 = st.fmean(abs(a - b) for a, b in zip(pred_m2, obs))
    rho1 = spearman(pred_m1, obs)

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    mono = all(
        (not idx[k + ("VAL40",)]["accept"] or idx[k + ("VAL20",)]["accept"])
        and (not idx[k + ("VAL20",)]["accept"] or idx[k + ("VAL10",)]["accept"])
        and (not idx[k + ("VAL10",)]["accept"] or idx[k + ("VAL5",)]["accept"])
        for k in keys)
    agg = [metrics["NEAR"][a]["accept_rate"] for a in ("VAL5", "VAL10", "VAL20", "VAL40")]
    agg_mono = all(agg[i] >= agg[i + 1] for i in range(3))

    checks = {
        "C0_calibration": metrics["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_calibration": (mae1 <= 0.10 and rho1 >= 0.5),
        "H2_adaptive": (metrics["NEAR"]["ADAPTIVE"]["accept_rate"] <= 0.15 and
                        metrics["NEAR"]["ADAPTIVE"]["certify_impossible_rate"] <= 0.30 and
                        metrics["NEAR"]["ADAPTIVE"]["mean_queries"] <
                        metrics["NEAR"]["VAL40"]["mean_queries"]),
        "H3_nested": (mono and agg_mono),
        "H4_efficiency": (metrics["NEAR"]["ADAPTIVE"]["mean_queries"] <=
                          0.85 * metrics["NEAR"]["VAL40"]["mean_queries"]),
        "H5_non_inferiority": (metrics["IN"]["VAL40"]["success_at_10"] >=
                               metrics["IN"]["ACTIVE"]["success_at_10"] - 0.05),
        "H6_model_comparison": mae2 <= mae1,
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_calibration"]:
        verdict = "MODEL_NOT_CALIBRATED"
    elif checks["H2_adaptive"] and checks["H4_efficiency"]:
        verdict = "MODEL_CALIBRATED_ADAPTIVE_WORKS"
    else:
        verdict = "MODEL_CALIBRATED_ADAPTIVE_INSUFFICIENT"

    payload = {
        "schema": "cain42.rsi_ow3.predict.results.v1",
        "status_line": STATUS,
        "study_id": pre["study_id"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "preregistration_sha256": sha(PRE),
        "rfc3161": tsa,
        "verdict": verdict,
        "checks": checks,
        "calibration": {
            "mae_M1": round(mae1, 6), "mae_M2": round(mae2, 6),
            "spearman_M1": round(rho1, 6),
            "per_atom": [{"atom": n["atom"], "stratum": n["stratum"],
                          "p0_M1": n["p0_M1"], "p0_M2": n["p0_M2"],
                          "observed": round(o, 6), "k_dev": n["k_dev"],
                          "q_dev": n["q_dev"], "single_rate_dev": n["single_rate_dev"],
                          "m_adaptive": n["m_adaptive"]}
                         for n, o in zip(pre["near_atoms"], obs)],
        },
        "nested": {"per_case_monotone": mono, "aggregate_monotone": agg_mono,
                   "aggregate": dict(zip(("VAL5", "VAL10", "VAL20", "VAL40"), agg))},
        "metrics": metrics,
        "compute": {
            "wall_seconds": round(elapsed, 2),
            "identifications": len(pre["seeds"]) * (N_IN + N_NEAR),
            "precompute_atom_evals_total": precompute,
            "precompute_atom_evals_per_pool": precompute // len(pre["seeds"]),
            "note": ("queries are observations; designer_lookups are internal candidate x "
                     "probe comparisons; precompute is an additional real cost."),
        },
        "standing_status": STATUS,
        "external_replications": 0,
    }
    RES.write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps({"verdict": verdict, "checks": checks,
                      "mae_M1": round(mae1, 4), "mae_M2": round(mae2, 4),
                      "rho": round(rho1, 3),
                      "near": {a: {"acc": metrics["NEAR"][a]["accept_rate"],
                                   "cert": metrics["NEAR"][a]["certify_impossible_rate"],
                                   "q": metrics["NEAR"][a]["mean_queries"]}
                               for a in ("ACTIVE", "VAL10", "VAL20", "VAL40", "ADAPTIVE")},
                      "in": {a: metrics["IN"][a]["success_at_10"]
                             for a in ("ACTIVE", "VAL40")},
                      "wall_s": payload["compute"]["wall_seconds"]}, indent=1))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "preregister":
        sys.exit(preregister())
    if cmd == "run":
        sys.exit(run())
    raise SystemExit("usage: phase_rsi_ow3.py [preregister|run]")
