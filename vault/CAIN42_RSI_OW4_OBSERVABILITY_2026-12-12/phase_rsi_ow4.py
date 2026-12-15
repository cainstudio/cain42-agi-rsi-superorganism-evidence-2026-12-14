"""RSI-OW-4 - model observability: why validation sometimes cannot see an anomaly.

OW-3 found that `P(false accept after m) ~ P(singleton)(1-q)^k` calibrates the
identification stage (MAE 0.044) but underestimates the post-validation
residual by 5-6 pp, because it assumes every exception probe is visible.  OW-4
manipulates observability directly and tests the corrected model:

    P(false accept after m) ~ P(singleton) * (1 - q*o)^k * (1 - q*o)^m

where q is the exception frequency and o = P(the anomaly is visible through the
parent | exception probe), estimated on development seeds.

Three observability classes (4 atoms each, distinct conditions):
  o=1.00   the perturbation always survives the parent
  o=0.50   it survives only for length-4 probes
  o=0.25   it survives only for length-4 probes whose first element is positive

Development seeds 7401..7408 estimate q, o, k and p0. Confirmatory seeds are
fresh drand draws. The adaptive policy targets residual 0.15 with the corrected
model and outputs CERTIFY_IMPOSSIBLE when the required budget exceeds 80.

Frozen gates
------------
  C0  IN ACTIVE success@10 >= 0.95
  H1  corrected model calibrated: MAE over (atom x {ACTIVE,VAL10,VAL20,VAL40})
      between predicted and observed false-accept <= 0.05
  H2  ADAPTIVE false-accept <= 0.15, CERTIFY_IMPOSSIBLE <= 0.40, and mean
      queries <= VAL40 mean queries (Pareto)
  H3  corrected model beats the no-observability model:
      MAE(M3) < MAE(M1)
  H4  nested monotonicity 100% and aggregate VAL5>=VAL10>=VAL20>=VAL40
  H5  IN VAL40 success@10 >= ACTIVE - 0.05
  H6  observability predicts detection: Spearman(o_dev, detection@VAL40) >= 0.6

Verdicts
--------
  CALIBRATION_FAILED
  OBSERVABILITY_MODEL_FAILS
  OBSERVABILITY_MODEL_WORKS_ADAPTIVE_WORKS
  OBSERVABILITY_MODEL_WORKS_ADAPTIVE_INSUFFICIENT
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

OUT = REPO / "CAIN42_RSI_OW4_OBSERVABILITY_2026-12-12"
OUT.mkdir(exist_ok=True)
PRE = OUT / "OW4_PREREGISTRATION.json"
TSA = OUT / "OW4_TSA.json"
RES = OUT / "OW4_RESULTS.json"
RAW = OUT / "OW4_RAW_ROWS.jsonl"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
CODE_FILES = ("cain/meta_evo_v9/atom_dsl.py", "cain/meta_evo_v9/generational_atoms.py",
              "cain/meta_evo_v9/phase_rsi_ow1.py", "cain/meta_evo_v9/phase_rsi_ow4.py")

N_SEEDS = 16
DEV_SEEDS = (7401, 7402, 7403, 7404, 7405, 7406, 7407, 7408)
N_PER_CLASS = 4
N_IN = 4
POOL_N = 200
CAP = 20
K1 = 10
R_STAR = 0.15
MAX_VAL = 80
MIN_VAL = 5
P_FLOOR = 0.20
CAL_SEED = 99991
CLASSES = (("o1", lambda x: True),
           ("o05", lambda x: len(x) == 4),
           ("o025", lambda x: len(x) == 4 and x[0] > 0))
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


# ------------------------------------------------------------- near family 4
def conds4():
    out = []
    for v in sorted(set(ow1.POOL)):
        out.append((f"first_or_last=={v}",
                    (lambda x, _v=v: len(x) > 0 and (x[0] == _v or x[-1] == _v))))
        out.append((f"second=={v}", (lambda x, _v=v: len(x) > 1 and x[1] == _v)))
        out.append((f"second=={v}&len4", (lambda x, _v=v: len(x) == 4 and x[1] == _v)))
    return out


CONDS4 = conds4()


def q_on(cond, pool):
    return sum(1 for x in pool if cond(x)) / len(pool)


def make_near(parent_fn, cond, vis, delta):
    def fn(xs):
        out = parent_fn(xs)
        return [v + delta for v in out] if (cond(xs) and vis(xs)) else out
    return fn


def policy_m(p0, qeff):
    p0 = max(p0, P_FLOOR)
    if p0 <= R_STAR:
        return 0
    if qeff <= 0:
        return None
    req = math.ceil(math.log(R_STAR / p0) / math.log(1 - qeff))
    if req > MAX_VAL:
        return None
    return max(MIN_VAL, req)


def profile_atom(fn, cand_name, cond, dev_pools, dev_preds, parent_name):
    """Run the near-miss on development seeds; estimate q, o, k, p0."""
    qs, os_, ks, singles, parent_ok = [], [], [], [], []
    for pool, pred in zip(dev_pools, dev_preds):
        q = q_on(cond, pool)
        tv = truth_vector(fn, pool)
        st1, candle, used, _ = ow1.identify(pred, tv, "ACTIVE", 0)
        k = len(used)
        if st1 == "singleton":
            parent_ok.append(1 if NAMES[candle] == parent_name else 0)
            cprobes = [x for i, x in enumerate(pool) if cond(x)]
            if cprobes:
                truth_vals = [ow1.atom_value(fn, x) for x in cprobes]
                cand_vals = [ow1.atom_value(CAT[NAMES[candle]], x) for x in cprobes]
                o = sum(1 for a, b in zip(truth_vals, cand_vals) if a != b) / len(cprobes)
            else:
                o = 0.0
            singles.append(1)
        else:
            o = 0.0
            singles.append(0)
        qs.append(q)
        os_.append(o)
        ks.append(k)
    q_dev = st.fmean(qs)
    o_dev = st.fmean(os_)
    k_dev = st.fmean(ks)
    single_rate = st.fmean(singles)
    qeff_s = [q * o for q, o in zip(qs, os_)]
    qeff = st.fmean(qeff_s)
    p0_m3 = st.fmean(s * (1 - qe) ** k for s, qe, k in zip(singles, qeff_s, ks))
    p0_m1 = st.fmean(s * (1 - q) ** k for s, q, k in zip(singles, qs, ks))
    return {"atom": cand_name, "q_dev": round(q_dev, 4), "o_dev": round(o_dev, 4),
            "k_dev": round(k_dev, 3), "single_rate_dev": round(single_rate, 4),
            "candle_parent_rate": round(st.fmean(parent_ok), 4) if parent_ok else 0.0,
            "qeff_dev": round(qeff, 4), "p0_M3": round(p0_m3, 6),
            "p0_M1": round(p0_m1, 6), "m_adaptive": policy_m(p0_m3, qeff)}


def assign_one(parent, idx, used_conds, used_parents, cal, cal_sigs, dev_pools,
               dev_preds, confirm_pools, confirm_sigs, cls_name, vis):
    if parent in used_parents:
        return None, None
    p = CAT[parent]
    order = CONDS4[idx % len(CONDS4):] + CONDS4[:idx % len(CONDS4)]
    deltas = (1, -1, 3)
    deltas = deltas[idx % 3:] + deltas[:idx % 3]
    for cond_name, cond in order:
        if cond_name in used_conds:
            continue
        q_cal = q_on(cond, cal)
        if not (0.02 <= q_cal <= 0.13):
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
            name = f"NEAR4:{cls_name}:{parent}|{cond_name}|d{delta}"
            rec = profile_atom(fn, name, cond, dev_pools, dev_preds, parent)
            if rec["qeff_dev"] <= 0 or rec["candle_parent_rate"] < 1.0:
                continue
            rec.update({"parent": parent, "condition": cond_name, "delta": delta,
                        "class": cls_name})
            return rec, cond_name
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
        rng = random.Random(f"ow4|reuse|{seed}|{atom}")
        probes = ow1._sample(rng, used_mask, 5)
    else:
        rng = random.Random(f"ow4|val|{seed}|{atom}")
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
             % 90000 + 4700000)
        if s not in seeds:
            seeds.append(s)
        i += 1
    confirm_pools = [make_pool(s) for s in seeds]
    confirm_sigs = [{signature(CAT[a], pool) for a in NAMES} for pool in confirm_pools]
    dev_pools = [make_pool(s) for s in DEV_SEEDS]
    dev_preds = [pred_matrix(p) for p in dev_pools]
    cal = make_pool(CAL_SEED, 400)
    cal_sigs = {signature(CAT[a], cal) for a in NAMES}
    parents = sorted(NAMES, key=lambda n: hashlib.sha256(f"ow4p|{n}".encode()).hexdigest())

    used_conds, used_parents, near = set(), set(), []
    for ci, (cls_name, vis) in enumerate(CLASSES):
        count = 0
        order = parents[ci * 7:] + parents[:ci * 7]
        for parent in order:
            if parent in used_parents:
                continue
            rec, cond = assign_one(parent, len(near), used_conds, used_parents, cal,
                                   cal_sigs, dev_pools, dev_preds, confirm_pools,
                                   confirm_sigs, cls_name, vis)
            if rec is None:
                continue
            near.append(rec)
            used_conds.add(cond)
            used_parents.add(parent)
            count += 1
            if count >= N_PER_CLASS:
                break
        if count < N_PER_CLASS:
            raise RuntimeError(f"only {count} atoms for class {cls_name}")

    cal_pred = pred_matrix(cal)
    ordered = sorted(ow1.G2, key=lambda n: hashlib.sha256(f"ow4in|{n}".encode()).hexdigest())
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
        "schema": "cain42.rsi_ow4.observability.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "study_id": "RSI-OW-4-OBSERVABILITY",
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
        "classes": [c for c, _ in CLASSES],
        "arms": list(ARMS),
        "model": ("P(false accept after m) ~ P(singleton) * (1-q*o)^k * (1-q*o)^m; "
                  "q, o, k and singleton are estimated on development seeds. "
                  "The policy uses p0_M3 and qeff = q*o with a floor of 0.20."),
        "adaptive_rule": ("m=0 if p0_pol<=R_STAR; else ceil(ln(R_STAR/p0_pol)/ln(1-qeff)); "
                          "certify_impossible if m>MAX_VAL or qeff<=0; else max(MIN_VAL,m)."),
        "design": ("12 new rare-exception primitives in three observability classes "
                   "(o=1.0, 0.5, 0.25), 4 each, distinct conditions; candidates are "
                   "accepted only if the development candle is the parent on every "
                   "singleton run, so o is the visibility manipulation and not a "
                   "candle-identity artifact; development seeds estimate q,o,k; 16 fresh "
                   "seeds; nested 80-probe validation battery."),
        "hypotheses": {
            "C0_calibration": "IN ACTIVE success@10 >= 0.95",
            "H1_calibration": "MAE(M3, observed) over atom x {ACTIVE,VAL10,VAL20,VAL40} <= 0.05",
            "H2_adaptive": "ADAPTIVE false-accept <= 0.15, certify_impossible <= 0.40, mean queries <= VAL40",
            "H3_model_gain": "MAE(M3) < MAE(M1) (no-observability model)",
            "H4_nested": "accept(VAL40)=>VAL20=>VAL10=>VAL5 in 100% of cases and aggregate non-increasing",
            "H5_non_inferiority": "IN VAL40 success@10 >= ACTIVE - 0.05",
            "H6_observability": "Spearman(o_dev, detection@VAL40) >= 0.6",
        },
        "primary_endpoint": "H1_calibration",
        "secondary_endpoints": ["C0_calibration", "H2_adaptive", "H3_model_gain",
                                "H4_nested", "H5_non_inferiority", "H6_observability"],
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
    near_fns = {}
    for n in pre["near_atoms"]:
        cond = dict(CONDS4)[n["condition"]]
        vis = dict(CLASSES)[n["class"]]
        near_fns[n["atom"]] = make_near(CAT[n["parent"]], cond, vis, n["delta"])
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

    # calibration over atom x dose
    doses = (("ACTIVE", 0), ("VAL10", 10), ("VAL20", 20), ("VAL40", 40))
    m3_pts, m1_pts, obs_pts = [], [], []
    for n in pre["near_atoms"]:
        for arm, m in doses:
            sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
                   and r["arm"] == arm]
            obs = sum(1 for r in sel if r["accept"]) / len(sel)
            m3_pts.append(n["p0_M3"] * (1 - n["qeff_dev"]) ** m)
            m1_pts.append(n["p0_M1"] * (1 - n["q_dev"]) ** m)
            obs_pts.append(obs)
    mae3 = st.fmean(abs(a - b) for a, b in zip(m3_pts, obs_pts))
    mae1 = st.fmean(abs(a - b) for a, b in zip(m1_pts, obs_pts))

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    keys = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    mono = all(
        (not idx[k + ("VAL40",)]["accept"] or idx[k + ("VAL20",)]["accept"])
        and (not idx[k + ("VAL20",)]["accept"] or idx[k + ("VAL10",)]["accept"])
        and (not idx[k + ("VAL10",)]["accept"] or idx[k + ("VAL5",)]["accept"])
        for k in keys)
    agg = [metrics["NEAR"][a]["accept_rate"] for a in ("VAL5", "VAL10", "VAL20", "VAL40")]
    agg_mono = all(agg[i] >= agg[i + 1] for i in range(3))

    # H6: observability vs detection at VAL40
    o_list, det_list = [], []
    for n in pre["near_atoms"]:
        sel = [r for r in rows if r["world"] == "NEAR" and r["atom"] == n["atom"]
               and r["arm"] == "VAL40"]
        o_list.append(n["o_dev"])
        det_list.append(1 - sum(1 for r in sel if r["accept"]) / len(sel))
    rho_o = spearman(o_list, det_list)

    checks = {
        "C0_calibration": metrics["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_calibration": mae3 <= 0.05,
        "H2_adaptive": (metrics["NEAR"]["ADAPTIVE"]["accept_rate"] <= 0.15 and
                        metrics["NEAR"]["ADAPTIVE"]["certify_impossible_rate"] <= 0.40 and
                        metrics["NEAR"]["ADAPTIVE"]["mean_queries"] <=
                        metrics["NEAR"]["VAL40"]["mean_queries"]),
        "H3_model_gain": mae3 < mae1,
        "H4_nested": (mono and agg_mono),
        "H5_non_inferiority": (metrics["IN"]["VAL40"]["success_at_10"] >=
                               metrics["IN"]["ACTIVE"]["success_at_10"] - 0.05),
        "H6_observability": rho_o >= 0.6,
    }
    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not (checks["H1_calibration"] and checks["H3_model_gain"]):
        verdict = "OBSERVABILITY_MODEL_FAILS"
    elif checks["H2_adaptive"]:
        verdict = "OBSERVABILITY_MODEL_WORKS_ADAPTIVE_WORKS"
    else:
        verdict = "OBSERVABILITY_MODEL_WORKS_ADAPTIVE_INSUFFICIENT"

    payload = {
        "schema": "cain42.rsi_ow4.observability.results.v1",
        "status_line": STATUS,
        "study_id": pre["study_id"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "preregistration_sha256": sha(PRE),
        "rfc3161": tsa,
        "verdict": verdict,
        "checks": checks,
        "calibration": {
            "mae_M3": round(mae3, 6), "mae_M1": round(mae1, 6),
            "n_points": len(obs_pts),
            "points": [{"atom": n["atom"], "class": n["class"], "m": m,
                        "p0_M3": n["p0_M3"], "qeff_dev": n["qeff_dev"],
                        "o_dev": n["o_dev"], "predicted": round(p, 6),
                        "observed": round(o, 6)}
                       for n, (arm, m), p, o in zip(pre["near_atoms"],
                                                    [d for _ in pre["near_atoms"] for d in doses],
                                                    m3_pts, obs_pts)],
        },
        "observability": {"spearman_o_detection": round(rho_o, 6),
                          "per_atom": [{"atom": n["atom"], "class": n["class"],
                                        "o_dev": n["o_dev"], "q_dev": n["q_dev"],
                                        "qeff_dev": n["qeff_dev"],
                                        "m_adaptive": n["m_adaptive"],
                                        "detection_VAL40": round(d, 4)}
                                       for n, d in zip(pre["near_atoms"], det_list)]},
        "nested": {"per_case_monotone": mono, "aggregate_monotone": agg_mono,
                   "aggregate": dict(zip(("VAL5", "VAL10", "VAL20", "VAL40"), agg))},
        "metrics": metrics,
        "compute": {
            "wall_seconds": round(elapsed, 2),
            "identifications": len(pre["seeds"]) * (N_IN + len(pre["near_atoms"])),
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
                      "mae_M3": round(mae3, 4), "mae_M1": round(mae1, 4),
                      "rho_o": round(rho_o, 3),
                      "near": {a: {"acc": metrics["NEAR"][a]["accept_rate"],
                                   "cert": metrics["NEAR"][a]["certify_impossible_rate"],
                                   "q": metrics["NEAR"][a]["mean_queries"]}
                               for a in ("ACTIVE", "VAL10", "VAL20", "VAL40", "ADAPTIVE")},
                      "wall_s": payload["compute"]["wall_seconds"]}, indent=1))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "preregister":
        sys.exit(preregister())
    if cmd == "run":
        sys.exit(run())
    raise SystemExit("usage: phase_rsi_ow4.py [preregister|run]")
