#!/usr/bin/env python3
"""One-command standalone external reproduction for FIRME AI CORPORATION RSI-RESID-2.

Zero external dependencies (Python 3.10+ stdlib only; no pip, no network, no LLM calls).
Runs cleanly under isolated mode: python3 -I reproduce_resid2.py [--quick] [--fresh-seed 20261214]

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
"""
from __future__ import annotations

import argparse, hashlib, json, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from cain.resid2 import STATUS, STUDY_ID
from cain.resid2.core import cp_upper, derive_seeds
from cain.resid2.meta_evolution import run_objective_d, run_objective_e
from cain.resid2.noise_residual import CalibratedNoiseBounds, run_objective_b
from cain.resid2.regime_intelligence import run_objective_a
from cain.resid2.typed_combinators import run_objective_c


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh-seed", type=int, default=None, help="Derive completely independent fresh seeds")
    ap.add_argument("--quick", action="store_true", help="Fast 4-seed smoke check (~30s instead of ~2min full run)")
    args = ap.parse_args()

    pre = json.loads((HERE / "RESID2_PREREGISTRATION.json").read_text())
    bounds = CalibratedNoiseBounds(**pre["frozen_calibrated_bounds"])
    if args.fresh_seed is not None:
        h = hashlib.sha256(f"fresh_resid2|{args.fresh_seed}".encode()).hexdigest()
        seeds = {
            "obj_a": derive_seeds(h, "obj_a", 12),
            "obj_b_dev": derive_seeds(h, "obj_b_dev", 1)[0],
            "obj_b": derive_seeds(h, "obj_b", 16),
            "obj_c_dev": derive_seeds(h, "obj_c_dev", 1)[0],
            "obj_c": derive_seeds(h, "obj_c", 12),
            "obj_d_dev_meta": derive_seeds(h, "obj_d_dev_meta", 4),
            "obj_d_dev_typed": derive_seeds(h, "obj_d_dev_typed", 1)[0],
            "obj_d": derive_seeds(h, "obj_d", 16),
            "obj_e_dev": derive_seeds(h, "obj_e_dev", 1)[0],
            "obj_e": derive_seeds(h, "obj_e", 12),
        }
        mode = f"FRESH_SEED({args.fresh_seed})"
    else:
        seeds = pre["seeds"]
        mode = "FROZEN_DRAND_SEEDS"

    if args.quick:
        for k in ("obj_a", "obj_b", "obj_c", "obj_d", "obj_e"):
            seeds[k] = seeds[k][:4]
        mode += "+QUICK4"

    t0 = time.time()
    ra = run_objective_a(seeds["obj_a"], capacity=pre["sample_plan"]["obj_a_capacity_K"])
    rb = run_objective_b(seeds["obj_b"], dev_seed=seeds["obj_b_dev"], bounds=bounds)
    rc = run_objective_c(seeds["obj_c"], dev_seed=seeds["obj_c_dev"])
    rd = run_objective_d(seeds["obj_d"], seeds["obj_d_dev_meta"], seeds["obj_d_dev_typed"], bounds=bounds)
    re = run_objective_e(seeds["obj_e"], rd["_phi_star_obj"], dev_seed=seeds["obj_e_dev"], bounds=bounds)
    elapsed = round(time.time() - t0, 2)

    b_unif = [r for r in rb["rows"] if r["arm"] == "NOISE_ROBUST_UNIFIED"]
    b_acc = sum(1 for r in b_unif if r["accepted"])
    b_fp = sum(1 for r in b_unif if r["fp"])
    c_rec = [r for r in rc["rows"] if r["arm"] == "TYPED_RESIDUAL_RECUR"]
    c_acc = sum(1 for r in c_rec if r["stages"] is not None)
    c_fp = sum(1 for r in c_rec if r["fp"])
    cp95 = round(cp_upper(b_fp + c_fp, b_acc + c_acc, 0.05), 6)

    print(f"RSI-RESID-2 STANDALONE REPRODUCTION [{mode}] in {elapsed}s")
    print(f"Status: {STATUS}")
    print(f"Obj A (all 9 regimes): COMP={ra['by_policy']['COMPOSITIONAL_REUSE']['mean_solve_all_9']} (false_sh={ra['by_policy']['COMPOSITIONAL_REUSE']['false_shift_rate_noshift']}) vs RESID1={ra['by_policy']['RESID1_ADAPTIVE']['mean_solve_all_9']} (false_sh={ra['by_policy']['RESID1_ADAPTIVE']['false_shift_rate_noshift']})")
    print(f"Obj B (noise/unseen): UNIFIED={sum(1 for r in b_unif if not r['is_trap'] and r['solved'])}/{sum(1 for r in b_unif if not r['is_trap'])} fp={b_fp} trap_acc={sum(1 for r in b_unif if r['is_trap'] and r['accepted'])}")
    print(f"Obj C (3 typed domains): FUNC={rc['by_domain']['FUNC_PIPE']['TYPED_RESIDUAL_RECUR']['solve_rate']} SEQ={rc['by_domain']['SEQ_XFORM']['TYPED_RESIDUAL_RECUR']['solve_rate']} TREE={rc['by_domain']['TREE_REWRITE']['TYPED_RESIDUAL_RECUR']['solve_rate']} fp={c_fp}")
    print(f"Obj D (7-phase stream): L3_META eff={rd['summary']['THIRD_ORDER_META']['mean_efficiency_score']} vs CM_L2={rd['summary']['COMPUTE_MATCHED_L2_ADAPT']['mean_efficiency_score']} vs HUMAN={rd['summary']['HUMAN_DESIGNED_META']['mean_efficiency_score']} vs FROZEN_L2={rd['summary']['FROZEN_RESID2_L2']['mean_efficiency_score']}")
    print(f"Obj E (Fresh L3): INHERITED={re['third_order_policy_inheritance_L3']['L3_INHERITED_PHI_STAR']['mean_efficiency_score']} vs COLD={re['third_order_policy_inheritance_L3']['L3_COLD_PHI_0']['mean_efficiency_score']} vs FROZEN_L2={re['third_order_policy_inheritance_L3']['L3_FROZEN_L2']['mean_efficiency_score']}")
    print(f"Soundness: fp={b_fp+c_fp}/{b_acc+c_acc} (CP95 upper={cp95})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
