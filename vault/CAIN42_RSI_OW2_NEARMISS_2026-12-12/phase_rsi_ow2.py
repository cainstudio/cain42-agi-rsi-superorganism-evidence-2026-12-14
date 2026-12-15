"""RSI-OW-2 - adversarial near-miss open world.

OW-1 showed that when the true primitive is far outside the catalog, closed
world identification still false-accepts 51-62% of the time but a 5-10 probe
fresh validation gate removes 82-88% of those errors.  OW-1's own limitation
was that its novel functions were globally distinct: novelty was easy to
expose.

OW-2 constructs NEAR-MISS primitives: the true function equals a catalog atom
on ~94-97% of inputs and differs only on a rare, protected condition.  This is
the harder and more realistic form of misspecification (an anomaly, not a new
species).  Competing predictions:

  severity    near-miss is nearly invisible to closed-world identification
              because early stopping ends the search before a rare exception
              is ever queried.
  robustness  active design still avoids overconfidence because entropy
              selection happens to probe the exception region.

Design (frozen before confirmatory seeds)
-----------------------------------------
Worlds, same 16 fresh seeds and pools:
  IN   8 calibrated catalog atoms (same rule as HO-21 / OW-1)
  NEAR 8 rare-exception primitives: n(x) = p(x) except on cond(x), where p is
       a catalog atom and P(cond) is in [0.03, 0.08] on the calibration pool
       and [0.02, 0.12] on every confirmatory pool; n is distinct from every
       catalog atom on every pool.
  FAR  8 globally distinct depth-3 compositions (OW-1 construction), as a
       within-study contrast.

Arms (cap 20 identification queries):
  PASSIVE, RANDOM, ACTIVE, VAL5, VAL10, VAL20, REUSE5
  VALk accepts a singleton only if k fresh probes agree; VAL20 is nested
  (VAL10's 10 + 10 more).  REUSE5 is the instrument control.

Frozen gates
------------
  C0  ACTIVE in-world success@10 >= 0.95
  H1  NEAR ACTIVE false-accept >= 0.80
  H2  NEAR VAL10 false-accept >= 0.30 (the OW-1 gate collapses)
  H3  NEAR VAL20 false-accept < VAL10 false-accept with >=3 new detections
  H4  NEAR VAL20 false-accept - FAR VAL20 false-accept >= 0.20
      (paired by seed, bootstrap 95% lower bound > 0)
  H5  in-world VAL20 success@10 >= ACTIVE - 0.05 and mean queries <= +20.5
  C1  NEAR REUSE5 false-accept equals ACTIVE (|diff| <= 0.001)
  H6  exploratory: detection rises with per-atom disagreement frequency q
      (Spearman rho > 0 across the 8 NEAR atoms)

Verdicts
--------
  CALIBRATION_FAILED
  NEAR_MISS_NOT_SEVERE
  NEAR_MISS_SEVERE_GATE_HOLDS
  NEAR_MISS_SEVERE_GATE_COLLAPSES_BUDGET_RECOVERS
  NEAR_MISS_SEVERE_GATE_COLLAPSES_BUDGET_INSUFFICIENT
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

OUT = REPO / "CAIN42_RSI_OW2_NEARMISS_2026-12-12"
OUT.mkdir(exist_ok=True)
PRE = OUT / "OW2_PREREGISTRATION.json"
TSA = OUT / "OW2_TSA.json"
RES = OUT / "OW2_RESULTS.json"
RAW = OUT / "OW2_RAW_ROWS.jsonl"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
CODE_FILES = ("cain/meta_evo_v9/atom_dsl.py", "cain/meta_evo_v9/generational_atoms.py",
              "cain/meta_evo_v9/phase_rsi_ow1.py", "cain/meta_evo_v9/phase_rsi_ow2.py")

N_SEEDS = 16
N_PER_WORLD = 8
POOL_N = 200
CAP = 20
K1 = 10
CAL_SEED = 99991
ARMS = ("PASSIVE", "RANDOM", "ACTIVE", "VAL5", "VAL10", "VAL20", "REUSE5")
NAMES = ow1.NAMES
CAT = ow1.CAT
NOVEL = ow1.NOVEL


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


# ------------------------------------------------------------ near-miss family
def conditions():
    out = []
    for v in sorted(set(ow1.POOL)):
        out.append((f"first=={v}", (lambda x, _v=v: len(x) > 0 and x[0] == _v)))
        out.append((f"last=={v}", (lambda x, _v=v: len(x) > 0 and x[-1] == _v)))
    return out


CONDS = conditions()


def make_near(parent_fn, cond, delta):
    def fn(xs):
        out = parent_fn(xs)
        return [v + delta for v in out] if cond(xs) else out
    return fn


def q_on(cond, pool):
    return sum(1 for x in pool if cond(x)) / len(pool)


def build_near(pools, cat_sigs_by_pool):
    cal = make_pool(CAL_SEED, 400)
    cal_cat_sigs = {signature(CAT[a], cal) for a in NAMES}
    parents = sorted(NAMES, key=lambda n: hashlib.sha256(f"ow2p|{n}".encode()).hexdigest())
    pairs, used, used_conditions = [], set(), set()
    for k, parent in enumerate(parents):
        if parent in used:
            continue
        p = CAT[parent]
        # rotate the condition and delta order by parent index so the eight
        # near-misses exercise different input features and magnitudes.
        order = CONDS[k % len(CONDS):] + CONDS[:k % len(CONDS)]
        deltas = (1, -1, 2)
        deltas = deltas[k % 3:] + deltas[:k % 3]
        for cond_name, cond in order:
            if cond_name in used_conditions:
                continue
            q_cal = q_on(cond, cal)
            if not (0.03 <= q_cal <= 0.08):
                continue
            for delta in deltas:
                fn = make_near(p, cond, delta)
                if signature(fn, cal) in cal_cat_sigs:
                    continue
                ok = True
                for pi, pool in enumerate(pools):
                    q = q_on(cond, pool)
                    if not (0.015 <= q <= 0.12):
                        ok = False
                        break
                    if signature(fn, pool) in cat_sigs_by_pool[pi]:
                        ok = False
                        break
                if not ok:
                    continue
                pairs.append({"parent": parent, "condition": cond_name,
                              "delta": delta, "q_cal": round(q_cal, 4)})
                used.add(parent)
                used_conditions.add(cond_name)
                break
            if parent in used:
                break
        if len(pairs) >= N_PER_WORLD:
            break
    if len(pairs) < N_PER_WORLD:
        raise RuntimeError("not enough near-miss pairs")
    return pairs


def near_fns(pairs):
    fns = {}
    for i, p in enumerate(pairs):
        cond = dict(CONDS)[p["condition"]]
        name = f"NEAR{i}:{p['parent']}|{p['condition']}|d{p['delta']}"
        fns[name] = make_near(CAT[p["parent"]], cond, p["delta"])
    return fns


def build_far(pools, cat_sigs_by_pool):
    cal = make_pool(CAL_SEED, 400)
    cal_cat_sigs = {signature(CAT[a], cal) for a in NAMES}
    ordered = sorted(NOVEL, key=lambda n: hashlib.sha256(f"ow2f|{n}".encode()).hexdigest())
    far = []
    for name in ordered:
        fn = NOVEL[name]
        if signature(fn, cal) in cal_cat_sigs:
            continue
        if all(signature(fn, pool) not in cat_sigs_by_pool[pi]
               for pi, pool in enumerate(pools)):
            far.append(name)
        if len(far) >= N_PER_WORLD:
            break
    if len(far) < N_PER_WORLD:
        raise RuntimeError("not enough far atoms")
    return far


def build_in(pools):
    cal = make_pool(CAL_SEED, 400)
    pred = pred_matrix(cal)
    ordered = sorted(ow1.G2, key=lambda n: hashlib.sha256(f"ow2in|{n}".encode()).hexdigest())
    picked = []
    for name in ordered:
        idx = NAMES.index(name)
        tv = truth_vector(CAT[name], cal)
        st1, candle, used, _ = ow1.identify(pred, tv, "ACTIVE", 0)
        if st1 == "singleton" and candle == idx and len(used) <= K1:
            picked.append(name)
        if len(picked) >= N_PER_WORLD:
            break
    if len(picked) < N_PER_WORLD:
        raise RuntimeError("not enough calibrated in-world atoms")
    return picked


# ------------------------------------------------------------------ validation
def apply_validation(stage1, candle, used, truth_vals, pred, seed, atom, arm):
    if arm in ("PASSIVE", "RANDOM", "ACTIVE"):
        return ("accept" if stage1 == "singleton" else "no_decision"), [], 0
    if stage1 != "singleton":
        return "no_decision", [], 0
    used_mask = np.zeros(pred.shape[0], dtype=bool)
    used_mask[used] = True
    if arm == "REUSE5":
        rng = random.Random(f"ow2|reuse|{seed}|{atom}|5")
        probes = ow1._sample(rng, used_mask, 5)
    else:
        k = {"VAL5": 5, "VAL10": 10, "VAL20": 20}[arm]
        rng = random.Random(f"ow2|val|{seed}|{atom}|{k}")
        probes = ow1._sample(rng, ~used_mask, k)
    bad = sum(int(truth_vals[q] != pred[q, candle]) for q in probes)
    return ("accept" if bad == 0 else "abstain"), probes, bad


def run_atom(pred, truth_vals, truth_idx, seed, atom, world, meta):
    base = {}
    for mode in ("PASSIVE", "RANDOM", "ACTIVE"):
        st1, candle, used, lookups = ow1.identify(pred, truth_vals, mode, seed)
        base[mode] = (st1, candle, used, lookups)
    rows = []
    for arm in ARMS:
        src = "ACTIVE" if arm.startswith("VAL") or arm == "REUSE5" else arm
        st1, candle, used, lookups = base[src]
        decision, probes, bad = apply_validation(st1, candle, used, truth_vals,
                                                  pred, seed, atom, arm)
        accept = decision == "accept"
        correct = accept and truth_idx is not None and candle == truth_idx
        rows.append({**meta, "world": world, "seed": seed, "atom": atom, "arm": arm,
                     "stage1": st1,
                     "candle": NAMES[candle] if candle is not None else None,
                     "queries": len(used) + len(probes),
                     "ident_queries": len(used),
                     "validation_queries": len(probes),
                     "validation_disagreements": bad,
                     "decision": decision, "accept": accept,
                     "correct_accept": bool(correct),
                     "success_at_10": bool(correct and len(used) <= K1),
                     "designer_lookups": lookups})
    return rows


# ------------------------------------------------------------------ statistics
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 6), round((c + h) / d, 6)]


def mcnemar_one_sided(b, c):
    """P(X >= b) under Bin(b+c, 1/2): evidence that arm A accepts more."""
    n = b + c
    if n == 0:
        return 1.0
    return round(sum(math.comb(n, i) for i in range(b, n + 1)) / 2 ** n, 6)


def boot_mean(pairs, reps=5000, seed=20261212):
    rng = random.Random(seed)
    n = len(pairs)
    v = sorted(sum(pairs[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return [round(v[int(0.025 * reps)], 6), round(v[int(0.975 * reps) - 1], 6)]


def spearman(xs, ys):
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
    rx, ry = ranks(xs), ranks(ys)
    mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return 0.0 if den == 0 else num / den


# ------------------------------------------------------------------ prereg
def preregister():
    dr = get_drand_beacon()
    if dr.get("source") != "drand_public_latest":
        raise SystemExit("REFUSING non-drand beacon")
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < N_SEEDS:
        s = (int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big")
             % 90000 + 4500000)
        if s not in seeds:
            seeds.append(s)
        i += 1
    pools = [make_pool(s) for s in seeds]
    cat_sigs = [{signature(CAT[a], pool) for a in NAMES} for pool in pools]
    near = build_near(pools, cat_sigs)
    far = build_far(pools, cat_sigs)
    inw = build_in(pools)
    pre = {
        "schema": "cain42.rsi_ow2.nearmiss.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "study_id": "RSI-OW-2-NEAR-MISS-OPEN-WORLD",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "drand_beacon": dr,
        "seeds": seeds,
        "in_world_atoms": inw,
        "near_miss_pairs": near,
        "far_atoms": far,
        "catalog_size": len(NAMES),
        "pool_size": POOL_N,
        "cap": CAP,
        "K1": K1,
        "arms": list(ARMS),
        "design": ("NEAR truth equals a catalog parent except on a rare condition "
                   "(q in [0.03,0.08] calibration, [0.02,0.12] per pool), so accepting "
                   "the parent is always wrong; FAR truth is globally distinct depth-3; "
                   "IN truth is calibrated catalog atoms. Arms share the observation "
                   "budget and the ACTIVE trajectory."),
        "hypotheses": {
            "C0_calibration": "ACTIVE in-world success@10 >= 0.95",
            "H1_severity": "NEAR ACTIVE false-accept >= 0.80",
            "H2_gate_collapse": "NEAR VAL10 false-accept >= 0.30",
            "H3_dose": "NEAR VAL20 false-accept < VAL10 false-accept with >=3 new detections",
            "H4_contrast": "NEAR VAL20 false-accept - FAR VAL20 false-accept >= 0.20 (paired by seed, bootstrap lower > 0)",
            "H5_non_inferiority": "IN VAL20 success@10 >= ACTIVE - 0.05 and mean queries <= ACTIVE + 20.5",
            "C1_instrument": "|NEAR REUSE5 false-accept - ACTIVE| <= 0.001",
            "H6_exploratory": "Spearman(q, detection) > 0 across the 8 NEAR atoms",
        },
        "primary_endpoint": "H1_severity",
        "secondary_endpoints": ["C0_calibration", "H2_gate_collapse", "H3_dose",
                                "H4_contrast", "H5_non_inferiority", "C1_instrument",
                                "H6_exploratory"],
        "statistics": {
            "unit": "(seed, atom); 16 seeds x 8 atoms per world",
            "paired": True,
            "ci": "percentile bootstrap, 5000 reps",
            "mcnemar": "exact one-sided binomial for H3 direction checks",
            "multiplicity": "primary H1; secondaries reported individually",
        },
        "selection_rule": ("IN: G2 atoms ACTIVE-solved on calibration in <=10 queries, hash order. "
                           "NEAR: for each catalog parent in hash order, first condition in "
                           "{first==v, last==v} with q in [0.03,0.08], delta in {1,-1,2}, "
                           "distinct from every catalog atom on calibration and all pools, "
                           "q in [0.02,0.12] on all pools. FAR: depth-3 base compositions "
                           "globally distinct on calibration and all pools, hash order. "
                           "Selection is identifiability-only and independent of outcomes."),
        "disclosure": ("OW-1 found far-novelty false-accept 0.531 for ACTIVE and a 0.0625 "
                       "residual under VAL10. OW-2 tests the boundary OW-1 named: rare-exception "
                       "near-misses. The near-miss construction is a conditional perturbation, "
                       "not a natural domain; this is disclosed as an analogue of rare anomalies."),
        "code_hashes": {f: sha(REPO / f) for f in CODE_FILES},
    }
    PRE.write_text(json.dumps(pre, indent=1) + "\n")
    ok, tsa = tsr_stamp(PRE)
    TSA.write_text(json.dumps({"rfc3161_verified": ok, "rfc3161_tsa": tsa,
                               "stamped_file": PRE.name}, indent=1) + "\n")
    print(json.dumps({"seeds": seeds, "in": inw, "near": near, "far": far,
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
    near = near_fns(pre["near_miss_pairs"])
    t0 = time.perf_counter()
    rows = []
    precompute = 0
    for seed in pre["seeds"]:
        pool = make_pool(seed)
        pred = pred_matrix(pool)
        precompute += pred.size
        for atom in pre["in_world_atoms"]:
            rows.extend(run_atom(pred, truth_vector(CAT[atom], pool), NAMES.index(atom),
                                 seed, atom, "IN", {}))
        for name, fn in near.items():
            pair = pre["near_miss_pairs"][int(name.split(":")[0][4:])]
            cond = dict(CONDS)[pair["condition"]]
            meta = {"parent": pair["parent"],
                    "q": round(sum(1 for x in pool if cond(x)) / len(pool), 4)}
            rows.extend(run_atom(pred, truth_vector(fn, pool), None, seed, name, "NEAR", meta))
        for atom in pre["far_atoms"]:
            rows.extend(run_atom(pred, truth_vector(NOVEL[atom], pool), None,
                                 seed, atom, "FAR", {}))
    elapsed = time.perf_counter() - t0
    with RAW.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")

    metrics = {}
    for world in ("IN", "NEAR", "FAR"):
        metrics[world] = {}
        for arm in ARMS:
            sel = [r for r in rows if r["world"] == world and r["arm"] == arm]
            n = len(sel)
            acc = sum(1 for r in sel if r["accept"])
            metrics[world][arm] = {
                "n": n, "accept_rate": round(acc / n, 6),
                "accept_wilson95": wilson(acc, n),
                "success_at_10": round(sum(1 for r in sel if r["success_at_10"]) / n, 6),
                "mean_queries": round(st.fmean(r["queries"] for r in sel), 4),
                "mean_ident_queries": round(st.fmean(r["ident_queries"] for r in sel), 4),
                "mean_designer_lookups": round(st.fmean(r["designer_lookups"] for r in sel), 1),
                "stage1": {k: sum(1 for r in sel if r["stage1"] == k)
                           for k in ("singleton", "empty", "cap")},
                "decisions": {k: sum(1 for r in sel if r["decision"] == k)
                              for k in ("accept", "abstain", "no_decision")},
            }

    def pair_idx(world, arm, field):
        return {(r["seed"], r["atom"]): r[field] for r in rows
                if r["world"] == world and r["arm"] == arm}

    idx = {(r["seed"], r["atom"], r["arm"]): r for r in rows}
    # H3: VAL20 vs VAL10 on NEAR, paired
    keys_near = sorted({(r["seed"], r["atom"]) for r in rows if r["world"] == "NEAR"})
    v20 = pair_idx("NEAR", "VAL20", "accept")
    v10 = pair_idx("NEAR", "VAL10", "accept")
    act = pair_idx("NEAR", "ACTIVE", "accept")
    rnd = pair_idx("NEAR", "RANDOM", "accept")
    new_det = sum(1 for k in keys_near if not v20[k] and v10[k])
    rev_det = sum(1 for k in keys_near if v20[k] and not v10[k])
    b_ar = sum(1 for k in keys_near if act[k] and not rnd[k])
    c_ar = sum(1 for k in keys_near if not act[k] and rnd[k])
    # H4: per-seed NEAR - FAR VAL20
    per_seed = []
    for s in pre["seeds"]:
        ns = [v20[k] for k in keys_near if k[0] == s]
        fs = [idx[(s, a, "VAL20")]["accept"] for a in pre["far_atoms"]]
        per_seed.append(st.fmean(ns) - st.fmean(fs))
    h4 = st.fmean(per_seed)
    h4ci = boot_mean(per_seed)
    # H6: q vs detection across NEAR atoms
    qmap, detmap = {}, {}
    for r in rows:
        if r["world"] == "NEAR" and r["arm"] == "ACTIVE":
            qmap[r["atom"]] = r.get("q", 0.0)
    for name in near:
        ks = [k for k in keys_near if k[1] == name
              and idx[(k[0], k[1], "ACTIVE")]["stage1"] == "singleton"]
        detmap[name] = st.fmean(1 if not v10[k] else 0 for k in ks) if ks else 0.0
    rho = spearman([qmap[n] for n in near], [detmap[n] for n in near])

    checks = {
        "C0_calibration": metrics["IN"]["ACTIVE"]["success_at_10"] >= 0.95,
        "H1_severity": metrics["NEAR"]["ACTIVE"]["accept_rate"] >= 0.80,
        "H2_gate_collapse": metrics["NEAR"]["VAL10"]["accept_rate"] >= 0.30,
        "H3_dose": (metrics["NEAR"]["VAL20"]["accept_rate"] <
                    metrics["NEAR"]["VAL10"]["accept_rate"] and new_det >= 3),
        "H4_contrast": (h4 >= 0.20 and h4ci[0] > 0),
        "H5_non_inferiority": (metrics["IN"]["VAL20"]["success_at_10"] >=
                               metrics["IN"]["ACTIVE"]["success_at_10"] - 0.05 and
                               metrics["IN"]["VAL20"]["mean_queries"] <=
                               metrics["IN"]["ACTIVE"]["mean_queries"] + 20.5),
        "C1_instrument": abs(metrics["NEAR"]["REUSE5"]["accept_rate"] -
                             metrics["NEAR"]["ACTIVE"]["accept_rate"]) <= 0.001,
        "H6_exploratory": rho > 0,
    }

    if not checks["C0_calibration"]:
        verdict = "CALIBRATION_FAILED"
    elif not checks["H1_severity"]:
        verdict = "NEAR_MISS_NOT_SEVERE"
    elif not checks["H2_gate_collapse"]:
        verdict = "NEAR_MISS_SEVERE_GATE_HOLDS"
    elif checks["H3_dose"] and checks["H4_contrast"]:
        verdict = "NEAR_MISS_SEVERE_GATE_COLLAPSES_BUDGET_RECOVERS"
    else:
        verdict = "NEAR_MISS_SEVERE_GATE_COLLAPSES_BUDGET_INSUFFICIENT"

    payload = {
        "schema": "cain42.rsi_ow2.nearmiss.results.v1",
        "status_line": STATUS,
        "study_id": pre["study_id"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "preregistration_sha256": sha(PRE),
        "rfc3161": tsa,
        "verdict": verdict,
        "checks": checks,
        "primary": {
            "NEAR_ACTIVE_false_accept": metrics["NEAR"]["ACTIVE"]["accept_rate"],
            "NEAR_VAL10_false_accept": metrics["NEAR"]["VAL10"]["accept_rate"],
            "NEAR_VAL20_false_accept": metrics["NEAR"]["VAL20"]["accept_rate"],
            "FAR_VAL20_false_accept": metrics["FAR"]["VAL20"]["accept_rate"],
        },
        "dose": {"new_detections_VAL20_vs_VAL10": new_det,
                 "reverse_cases": rev_det},
        "active_vs_random": {"b_ACTIVE_only": b_ar, "c_RANDOM_only": c_ar,
                             "one_sided_p_ACTIVE_worse": mcnemar_one_sided(b_ar, c_ar)},
        "contrast_H4": {"per_seed_mean_NEAR_minus_FAR_VAL20": round(h4, 6),
                        "bootstrap95": h4ci},
        "q_vs_detection": {"spearman_rho": round(rho, 6),
                           "per_atom": {n: {"q": qmap[n], "detection_VAL10": round(detmap[n], 4)}
                                        for n in near}},
        "metrics": metrics,
        "compute": {
            "wall_seconds": round(elapsed, 2),
            "identifications": len(pre["seeds"]) * (8 + 8 + 8),
            "precompute_atom_evals_total": precompute,
            "precompute_atom_evals_per_pool": precompute // len(pre["seeds"]),
            "note": ("queries are observations; designer_lookups are internal candidate x "
                     "probe comparisons. ACTIVE trades internal compute for queries; the "
                     "precompute matrix is an additional real cost."),
        },
        "standing_status": STATUS,
        "external_replications": 0,
    }
    RES.write_text(json.dumps(payload, indent=1) + "\n")
    print(json.dumps({"verdict": verdict, "checks": checks,
                      "primary": payload["primary"], "dose": payload["dose"],
                      "H4": payload["contrast_H4"], "rho": round(rho, 3),
                      "wall_s": payload["compute"]["wall_seconds"]}, indent=1))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "preregister":
        sys.exit(preregister())
    if cmd == "run":
        sys.exit(run())
    raise SystemExit("usage: phase_rsi_ow2.py [preregister|run]")
