"""Corrective compute accounting for RSI-HO-17.

The HO-17 arm totals (`meta_ops`, `held_ops`) do NOT include the pair-screening
evaluations that L_PAIRSEARCH performs before the meta-loop. Those evaluations
are real engine work. This script re-runs the *deterministic* screen for every
seed and records its exact op cost, so the total can be reported honestly.

Nothing in RSI_HO17_RESULTS.json is altered; this is an additive record.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4
from cain.meta_evo_v4.empty_lib_engine_v4 import M0_EL_WEAK, EL_LEVER_CATALOG
from cain.meta_evo_v5.lodo_meta_evolver_v5 import eval_mech_v5_crn
from cain.meta_evo_v9.compositional_family import build_tasks
import itertools

OUT = REPO / "CAIN42_RSI_HO17_LEARNED_BUNDLES_2026-12-12"
RES = OUT / "RSI_HO17_RESULTS.json"
LEVERS = list(EL_LEVER_CATALOG)
PAIRS = list(itertools.combinations(LEVERS, 2))


def main():
    d = json.loads(RES.read_text())
    seeds = d["seeds"]
    rows = []
    ev = IndependentBlindedEvaluatorV4()
    for seed in seeds:
        bid = ev.blind_arm_id("HO17_SCREENOPS")
        probes = build_tasks(seed)[:12]
        ops = 0
        er = eval_mech_v5_crn(dict(M0_EL_WEAK), probes, 850, seed + 1, "ho17_base", ev, bid)
        ops += er["total_ops"]
        for l1, l2 in PAIRS:
            m = dict(M0_EL_WEAK)
            m[l1] = True
            m[l2] = True
            er = eval_mech_v5_crn(m, probes, 850, seed + 2, f"ho17|{l1}|{l2}", ev, bid)
            ops += er["total_ops"]
        rows.append({"seed": seed, "screen_evals": 1 + len(PAIRS), "screen_ops": ops})
    total = sum(r["screen_ops"] for r in rows)
    out = {
        "schema": "cain42.rsi_ho17.screen_ops_correction.v1",
        "study_id": d["study_id"],
        "note": "Additive correction: HO-17 arm totals exclude pair-screening ops. "
                "This record restores the measured screening cost.",
        "pairs_screened_per_seed": len(PAIRS),
        "probes_per_eval": 12,
        "per_seed": rows,
        "screen_ops_total": total,
        "screen_ops_mean_per_seed": round(total / len(rows), 1),
        "code_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
    }
    (OUT / "RSI_HO17_SCREEN_OPS.json").write_text(json.dumps(out, indent=1) + "\n")
    print("seeds", len(rows), "pairs", len(PAIRS),
          "screen_ops_total", total, "mean/seed", round(total / len(rows), 1))


if __name__ == "__main__":
    main()
