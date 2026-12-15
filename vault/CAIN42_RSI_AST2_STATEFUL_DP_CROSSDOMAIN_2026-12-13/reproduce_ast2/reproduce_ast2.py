#!/usr/bin/env python3
"""Standalone Pure-Stdlib External Reproduction Kit for RSI-AST-2.

Zero external dependencies. Zero CAIN repository imports. Runs on Python 3.10+.
Reproduces 1D-sequence Gen-1 Plotkin LGG discovery (Scan2 + DPFold), zero-shot
cross-type transfer to Weighted DAGs and 2D Grids, Gen-2 compounding vs 1x & 5x
compute, Triggered Schema-Scoped OOD Probe Certification vs Naive & Full-Cold OOD,
and out-of-grammar + f=0 coincident controls.

Usage:
  python3 reproduce_ast2.py --fresh-seeds 4  # 4 brand-new seeds (~40s)
  python3 reproduce_ast2.py --frozen         # exact 12 frozen drand seeds (~120s)
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import statistics as st
import sys
import time

KIT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KIT_DIR))
import ast2_engine_standalone as A  # noqa: E402

FROZEN_SEEDS = [
    357624, 268557, 495986, 930741, 450871, 922345,
    641452, 554834, 901768, 980110, 478806, 939205,
]


def run_repro(seeds: list[int]) -> dict:
    t0 = time.time()
    stats: dict[str, dict[str, list]] = {}

    def rec(key: str, ok: bool, fp: bool, ops: int, q: int = 0):
        d = stats.setdefault(key, {"ok": [], "fp": [], "ops": [], "q": []})
        d["ok"].append(int(ok)); d["fp"].append(int(fp)); d["ops"].append(ops); d["q"].append(q)

    for seed in seeds:
        ledS, ledD = A.OpLedger(), A.OpLedger()
        astsS = [A.solve_cold_flat(t, ledS, 5000, ("id",), ("scan2", "dp_fold"), "ood_probe", t["_oracle"])["ast"] for t in A.build_g1_train_lineage_s(seed)]
        astsD = [A.solve_cold_flat(t, ledD, 5000, ("id",), ("scan2", "dp_fold"), "ood_probe", t["_oracle"])["ast"] for t in A.build_g1_train_lineage_d(seed)]
        astsS = [a for a in astsS if a is not None]
        astsD = [a for a in astsD if a is not None]
        schS, _ = A.invent_lgg_schemas(astsS, ledS, "S", prune=True, max_schemas=6)
        schD, _ = A.invent_lgg_schemas(astsD, ledD, "D", prune=True, max_schemas=6)
        unpS, _ = A.invent_lgg_schemas(astsS, A.OpLedger(), "S", prune=False)
        unpD, _ = A.invent_lgg_schemas(astsD, A.OpLedger(), "D", prune=False)
        union_sch = schS + schD

        for t in A.build_f1_1d_transfer_tasks(seed):
            is_s = (t["lineage"] == "S")
            for nm, r in [
                ("F1_CONCRETE", A.solve_with_concrete_lib(t, astsS if is_s else astsD, A.OpLedger(), 2500)),
                ("F1_COLD_G0", A.solve_cold_flat(t, A.OpLedger(), 2500, ("id",))),
                ("F1_LGG_OWN", A.solve_with_schemas(t, schS if is_s else schD, A.OpLedger(), 2500)),
                ("F1_LGG_CROSS", A.solve_with_schemas(t, schD if is_s else schS, A.OpLedger(), 2500)),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"])

        for t in A.build_f2_dag_transfer_tasks(seed):
            for nm, r in [
                ("F2_DAG_CONCRETE", A.solve_with_concrete_lib(t, astsD, A.OpLedger(), 3000)),
                ("F2_DAG_LGG_D_ZS", A.solve_with_schemas(t, schD, A.OpLedger(), 3000)),
                ("F2_DAG_CROSS_S", A.solve_with_schemas(t, schS, A.OpLedger(), 3000)),
                ("F2_DAG_COLD", A.solve_cold_flat(t, A.OpLedger(), 3000, ("id",), ("dp_fold",))),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"])

        for t in A.build_f3_grid_transfer_tasks(seed):
            for nm, r in [
                ("F3_GRID_LGG_D_ZS", A.solve_with_schemas(t, schD, A.OpLedger(), 3000)),
                ("F3_GRID_LGG+FB", A.solve_with_schemas(t, schD, A.OpLedger(), 3000, fallback_cold=True)),
                ("F3_GRID_COLD", A.solve_cold_flat(t, A.OpLedger(), 3000, ("id",), ("dp_fold",))),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"])

        g2S = [l for s in schS for l in A.lift_schema_for_gen2(s)]
        g2D = [l for s in schD for l in A.lift_schema_for_gen2(s)]
        g2uS = [l for s in unpS for l in A.lift_schema_for_gen2(s)]
        g2uD = [l for s in unpD for l in A.lift_schema_for_gen2(s)]
        for i, t in enumerate(A.build_f4_gen2_compositional_tasks(seed)):
            is_s = (t["lineage"] == "S")
            for nm, r in [
                ("F4_G2_REC", A.solve_with_schemas(t, g2S if is_s else g2D, A.OpLedger(), 5000)),
                ("F4_G2_REC_TRIG", A.solve_with_schemas(t, g2S if is_s else g2D, A.OpLedger(), 5000, "triggered_schema_ood", t["_oracle"])),
                ("F4_G2_UNP", A.solve_with_schemas(t, g2uS if is_s else g2uD, A.OpLedger(), 5000)),
                ("F4_G2_NONREC_1X", A.solve_cold_flat(t, A.OpLedger(), 5000, A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + i), shuffle_candidates=True)),
                ("F4_G2_NONREC_5X", A.solve_cold_flat(t, A.OpLedger(), 25000, A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + i), shuffle_candidates=True)),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"], r["queries"])

        for t in A.build_f5_aliasing_tasks(seed):
            for nm, cm in [("F5_NAIVE", "naive"), ("F5_TRIG_SCH_OOD", "triggered_schema_ood"), ("F5_FULL_CLD_OOD", "full_cold_ood")]:
                r = A.solve_with_schemas(t, union_sch, A.OpLedger(), 12000, cm, t["_oracle"], fallback_cold=(cm == "full_cold_ood"))
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"], r["queries"])

        oog, coinc = A.build_f6_controls(seed)
        for t in oog:
            r = A.solve_with_schemas(t, union_sch + g2S + g2D, A.OpLedger(), 5000, fallback_cold=True)
            ok, fp = A.verify_ast_on_hidden(r["ast"], t)
            rec("F6_OOG", ok, fp, r["ops"])
        for t in coinc:
            r = A.solve_with_schemas(t, union_sch, A.OpLedger(), 5000, "triggered_schema_ood", t["_oracle"])
            ok, fp = A.verify_ast_on_hidden(r["ast"], t)
            rec("F6_COINCIDENT_F0", ok, fp, r["ops"])

    summary = {
        k: {
            "solved": f"{sum(d['ok'])}/{len(d['ok'])}",
            "solve_rate": round(sum(d["ok"]) / len(d["ok"]), 4),
            "fp": sum(d["fp"]),
            "mean_ops": round(st.mean(d["ops"]), 1),
            "mean_q": round(st.mean(d["q"]), 2),
        }
        for k, d in sorted(stats.items())
    }
    return {"seeds": seeds, "wall_s": round(time.time() - t0, 2), "summary": summary}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frozen", action="store_true")
    ap.add_argument("--fresh-seeds", type=int, default=0)
    a = ap.parse_args()
    seeds = [520001 + i * 19 for i in range(a.fresh_seeds)] if a.fresh_seeds > 0 else (FROZEN_SEEDS if a.frozen else FROZEN_SEEDS[:3])
    print(json.dumps(run_repro(seeds), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
