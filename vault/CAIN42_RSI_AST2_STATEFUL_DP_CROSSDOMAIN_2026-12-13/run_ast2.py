#!/usr/bin/env python3
"""RSI-AST-2 Confirmatory Study Driver.

Freezes preregistration ONCE via `prereg_guard.freeze` with fresh drand beacon and
RFC-3161 timestamp BEFORE drawing/running any held seed. Logs all tasks, raw rows,
and SHA-256 governance promotion receipts for zero-CAIN offline replay.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import ast2_stateful_dp_lgg as A  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402

OUT = REPO / "CAIN42_RSI_AST2_STATEFUL_DP_CROSSDOMAIN_2026-12-13"
OUT.mkdir(parents=True, exist_ok=True)

DEV_SEEDS = [9201, 9202]
N_HELD_SEEDS = 12
MAX_SCHEMAS = 6

BUDGETS = {
    "g1_discovery_per_task": 5000,
    "f1_per_task": 2500,
    "f2_dag_per_task": 3000,
    "f3_grid_per_task": 3000,
    "f4_1x_per_task": 5000,
    "f4_5x_per_task": 25000,
    "f5_aliasing_per_task": 12000,
    "f6_ctrl_per_task": 5000,
}

CODE_FILES = [
    "cain/meta_evo_v10/ast2_stateful_dp_lgg.py",
    "cain/meta_evo_v10/prereg_guard.py",
    "CAIN42_RSI_AST2_STATEFUL_DP_CROSSDOMAIN_2026-12-13/run_ast2.py",
]


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def derive_seeds(beacon_hex: str, n: int, forbidden: set[int]) -> list[int]:
    seeds, ctr = [], 0
    while len(seeds) < n:
        h = hashlib.sha256(f"RSI-AST-2|held_seed|{beacon_hex}|{ctr}".encode()).hexdigest()
        val = 200000 + (int(h[:8], 16) % 799999)
        ctr += 1
        if val not in forbidden and val not in seeds:
            seeds.append(val)
    return seeds


def freeze_preregistration() -> dict[str, Any]:
    beacon = get_drand_beacon()
    held_seeds = derive_seeds(beacon["randomness"], N_HELD_SEEDS, set(DEV_SEEDS))
    code_hashes = {rel: sha256_file(REPO / rel) for rel in CODE_FILES if (REPO / rel).is_file()}

    prereg = {
        "study_id": A.STUDY_ID,
        "status": A.STATUS,
        "attempt": 1,
        "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dev_seeds": DEV_SEEDS,
        "drand_beacon": beacon,
        "held_seeds": held_seeds,
        "n_held_seeds": N_HELD_SEEDS,
        "budgets": BUDGETS,
        "governance_gate": {
            "max_branching": 96,
            "min_fixed_nodes": 4,
            "min_mdl_gain": 1.0,
            "max_schemas_per_lineage": MAX_SCHEMAS,
        },
        "code_hashes": code_hashes,
        "hypotheses": {
            "H1": "F1 1D Stateful & DP Transfer + LIS Rescue: LGG_OWN solve >= 0.90 (f1D_lis_subseq_dp >= 0.90) vs CONCRETE <= 0.05 (p_Holm < 0.001), LGG_OWN ops <= 0.25x COLD_G0 (p_Holm < 0.001) and < 0.50x LGG_UNP, LGG_CROSS <= 0.05.",
            "H2": "F2 Weighted DAG Zero-Shot Transfer: 1D-trained LGG_D_ZS solve >= 0.85 at <= 0.25x COLD_DAG ops vs CONCRETE <= 0.05, LGG_CROSS_S <= 0.05, RANDOM_DP <= 0.15 (p_Holm < 0.001).",
            "H3": "F3 2D Grid Zero-Shot Transfer: 1D-trained LGG_D_ZS solve >= 0.60 vs CONCRETE <= 0.05, LGG_CROSS_S <= 0.05, RANDOM_DP <= 0.15 (p_Holm < 0.001), AND LGG_D_ZS+FB solve >= 0.95 at <= 0.60x COLD_GRID ops.",
            "H4": "F4 Gen-2 Recursive Compounding: G2_REC_TRIG solve >= 0.90 beats G2_NONREC_1X (p_Holm < 0.001), G2_RAND (p < 0.001), G2_CROSS <= 0.05, and beats G2_NONREC_5X by >= +0.15 solve at >= 8.0x solves-per-10k-ops efficiency.",
            "H5": "F4 Strategic Forgetting vs Unpruned Bloat: G2_REC ops <= 0.65x G2_UNP (paired sign p_Holm < 0.001) with G2_REC solve >= G2_UNP solve.",
            "H6": "F4 Triggered Schema-Scoped OOD Cert on Gen-2: G2_REC_TRIG fp <= 0.02 at <= 1.35x G2_REC ops and mean queries <= 0.75.",
            "H7": "F5 Degenerate Aliasing Certification: TRIG_SCH_OOD solve >= 0.95 and fp <= 0.03 vs NAIVE fp >= 0.80 (p_Holm < 0.001), AND TRIG_SCH_OOD ops <= 0.40x FULL_CLD_OOD (paired sign p_Holm < 0.001) at mean queries <= 3.0.",
            "H8": "F6 Controls & Governance: OOG neg controls 0/48 FP; leakage-free f=0 coincident boundary 0/12 solved (12/12 FP, zero probe leakage); 100% intact SHA-256 governance chains.",
        },
        "multiple_comparison_correction": "Holm-Bonferroni across 8 primary exact paired tests (alpha = 0.05).",
        "verdict_rule": {
            "STATEFUL_DP_LGG_CROSS_DOMAIN_SUPPORTED": "All H1..H8 PASS.",
            "PARTIAL_SUPPORT": "Core H1..H5 and H8 PASS, while H6 or H7 FAIL.",
            "NOT_SUPPORTED": "Otherwise.",
        },
    }
    p = OUT / "AST2_PREREGISTRATION.json"
    freeze(p, prereg, indent=2)
    ts_ok, tsa = tsr_stamp(p)
    ts_meta = {
        "prereg_sha256": sha256_file(p),
        "rfc3161_verified": ts_ok,
        "tsa": tsa,
        "stamped_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (OUT / "AST2_PREREG_TS.json").write_text(json.dumps(ts_meta, indent=2) + "\n")
    print(f"[PREREG FROZEN] sha256={ts_meta['prereg_sha256'][:16]}... rfc3161={ts_ok} ({tsa})")
    return prereg


def run_confirmatory(prereg: dict[str, Any]) -> None:
    t0 = time.time()
    held_seeds: list[int] = prereg["held_seeds"]
    rows: list[dict[str, Any]] = []
    all_tasks: dict[str, dict[str, Any]] = {}
    g1_summary: list[dict[str, Any]] = []
    gov_receipts: dict[str, list[dict[str, Any]]] = {}
    total_ops_charged = 0

    def record_task(seed: int, t: dict[str, Any]) -> str:
        tkey = f"s{seed}|{t['family']}|{t['task_id']}"
        if tkey not in all_tasks:
            all_tasks[tkey] = A.serialize_task(t)
        return tkey

    def eval_and_log(seed: int, family: str, arm: str, t: dict[str, Any], res: dict[str, Any]) -> dict[str, Any]:
        nonlocal total_ops_charged
        tkey = record_task(seed, t)
        ok, fp = A.verify_ast_on_hidden(res["ast"], t)
        total_ops_charged += int(res["ops"])
        row = {
            "seed": seed,
            "family": family,
            "lineage": t["lineage"],
            "domain": t["domain"],
            "task_id": t["task_id"],
            "task_key": tkey,
            "arm": arm,
            "solved": bool(ok),
            "false_positive": bool(fp),
            "ops": int(res["ops"]),
            "queries": int(res.get("queries", 0)),
            "source": res.get("source", "none"),
            "ast": A.ast_to_json(res["ast"]) if res["ast"] is not None else None,
        }
        rows.append(row)
        return row

    for s_idx, seed in enumerate(held_seeds):
        ledS, ledD = A.OpLedger(), A.OpLedger()
        gateS = A.GovernancePromotionGate(max_branching=96, min_fixed_nodes=4, min_mdl_gain=1.0)
        gateD = A.GovernancePromotionGate(max_branching=96, min_fixed_nodes=4, min_mdl_gain=1.0)

        # ---- Gen-1 Discovery (1D Sequences ONLY across 2 disjoint lineages) ----
        g1S = A.build_g1_train_lineage_s(seed)
        g1D = A.build_g1_train_lineage_d(seed)
        astsS, astsD = [], []
        g1S_ok = g1D_ok = 0
        for t in g1S:
            r = A.solve_cold_flat(t, ledS, BUDGETS["g1_discovery_per_task"], ("id",), ("scan2", "dp_fold"), "ood_probe", t["_oracle"])
            ok, _ = A.verify_ast_on_hidden(r["ast"], t)
            g1S_ok += int(ok)
            if r["ast"]:
                astsS.append(r["ast"])
        for t in g1D:
            r = A.solve_cold_flat(t, ledD, BUDGETS["g1_discovery_per_task"], ("id",), ("scan2", "dp_fold"), "ood_probe", t["_oracle"])
            ok, _ = A.verify_ast_on_hidden(r["ast"], t)
            g1D_ok += int(ok)
            if r["ast"]:
                astsD.append(r["ast"])

        schS, rawS = A.invent_lgg_schemas(astsS, ledS, "S", prune=True, max_schemas=MAX_SCHEMAS, gate=gateS)
        schD, rawD = A.invent_lgg_schemas(astsD, ledD, "D", prune=True, max_schemas=MAX_SCHEMAS, gate=gateD)
        unpS, _ = A.invent_lgg_schemas(astsS, A.OpLedger(), "S", prune=False)
        unpD, _ = A.invent_lgg_schemas(astsD, A.OpLedger(), "D", prune=False)

        total_ops_charged += ledS.total_ops + ledD.total_ops
        gov_receipts[f"s{seed}_S"] = gateS.receipts
        gov_receipts[f"s{seed}_D"] = gateD.receipts

        g1_summary.append({
            "seed": seed,
            "g1S_solved": g1S_ok, "g1S_total": len(g1S),
            "g1D_solved": g1D_ok, "g1D_total": len(g1D),
            "schemas_S": [s.to_dict() for s in schS],
            "schemas_D": [s.to_dict() for s in schD],
            "raw_count_S": len(rawS), "raw_count_D": len(rawD),
            "unpruned_count_S": len(unpS), "unpruned_count_D": len(unpD),
            "ledger_S": ledS.snapshot(), "ledger_D": ledD.snapshot(),
        })

        # ---- F1: 1D Stateful & DP Generalization + LIS Rescue ----
        for t in A.build_f1_1d_transfer_tasks(seed):
            is_s = (t["lineage"] == "S")
            eval_and_log(seed, "F1_1D_TRANSFER", "CONCRETE", t, A.solve_with_concrete_lib(t, astsS if is_s else astsD, A.OpLedger(), BUDGETS["f1_per_task"]))
            eval_and_log(seed, "F1_1D_TRANSFER", "COLD_G0", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f1_per_task"], ("id",)))
            eval_and_log(seed, "F1_1D_TRANSFER", "LGG_OWN", t, A.solve_with_schemas(t, schS if is_s else schD, A.OpLedger(), BUDGETS["f1_per_task"]))
            eval_and_log(seed, "F1_1D_TRANSFER", "LGG_CROSS", t, A.solve_with_schemas(t, schD if is_s else schS, A.OpLedger(), BUDGETS["f1_per_task"]))
            eval_and_log(seed, "F1_1D_TRANSFER", "LGG_UNP", t, A.solve_with_schemas(t, unpS if is_s else unpD, A.OpLedger(), BUDGETS["f1_per_task"]))

        # ---- F2: Zero-Shot Cross-Type Transfer to Weighted DAGs ----
        rand_dp = A.make_random_schemas(len(schD), random.Random(seed * 29 + 11), ("id",), ("dp_fold",))
        for t in A.build_f2_dag_transfer_tasks(seed):
            eval_and_log(seed, "F2_DAG_XFER", "CONCRETE", t, A.solve_with_concrete_lib(t, astsD, A.OpLedger(), BUDGETS["f2_dag_per_task"]))
            eval_and_log(seed, "F2_DAG_XFER", "LGG_D_ZS", t, A.solve_with_schemas(t, schD, A.OpLedger(), BUDGETS["f2_dag_per_task"]))
            eval_and_log(seed, "F2_DAG_XFER", "LGG_CROSS_S", t, A.solve_with_schemas(t, schS, A.OpLedger(), BUDGETS["f2_dag_per_task"]))
            eval_and_log(seed, "F2_DAG_XFER", "RANDOM_DP", t, A.solve_with_schemas(t, rand_dp, A.OpLedger(), BUDGETS["f2_dag_per_task"]))
            eval_and_log(seed, "F2_DAG_XFER", "COLD_DAG", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f2_dag_per_task"], ("id",), ("dp_fold",)))

        # ---- F3: Zero-Shot Cross-Type Transfer to 2D Integer Grids ----
        for t in A.build_f3_grid_transfer_tasks(seed):
            eval_and_log(seed, "F3_GRID_XFER", "CONCRETE", t, A.solve_with_concrete_lib(t, astsD, A.OpLedger(), BUDGETS["f3_grid_per_task"]))
            eval_and_log(seed, "F3_GRID_XFER", "LGG_D_ZS", t, A.solve_with_schemas(t, schD, A.OpLedger(), BUDGETS["f3_grid_per_task"]))
            eval_and_log(seed, "F3_GRID_XFER", "LGG_D_ZS+FB", t, A.solve_with_schemas(t, schD, A.OpLedger(), BUDGETS["f3_grid_per_task"], fallback_cold=True))
            eval_and_log(seed, "F3_GRID_XFER", "LGG_CROSS_S", t, A.solve_with_schemas(t, schS, A.OpLedger(), BUDGETS["f3_grid_per_task"]))
            eval_and_log(seed, "F3_GRID_XFER", "RANDOM_DP", t, A.solve_with_schemas(t, rand_dp, A.OpLedger(), BUDGETS["f3_grid_per_task"]))
            eval_and_log(seed, "F3_GRID_XFER", "COLD_GRID", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f3_grid_per_task"], ("id",), ("dp_fold",)))

        # ---- F4: Gen-2 Higher-Order Recursive Compounding ----
        g2S = [l for s in schS for l in A.lift_schema_for_gen2(s)]
        g2D = [l for s in schD for l in A.lift_schema_for_gen2(s)]
        g2uS = [l for s in unpS for l in A.lift_schema_for_gen2(s)]
        g2uD = [l for s in unpD for l in A.lift_schema_for_gen2(s)]
        rS = A.make_random_schemas(len(g2S), random.Random(seed * 37 + 3), A.SEQ_TX_BASE + A.SEQ_TX_DEPTH2, ("scan2",))
        rD = A.make_random_schemas(len(g2D), random.Random(seed * 37 + 7), A.SEQ_TX_BASE + A.SEQ_TX_DEPTH2, ("dp_fold",))
        for idx_t, t in enumerate(A.build_f4_gen2_compositional_tasks(seed)):
            is_s = (t["lineage"] == "S")
            eval_and_log(seed, "F4_GEN2_COMP", "G2_REC", t, A.solve_with_schemas(t, g2S if is_s else g2D, A.OpLedger(), BUDGETS["f4_1x_per_task"]))
            eval_and_log(seed, "F4_GEN2_COMP", "G2_REC_TRIG", t, A.solve_with_schemas(t, g2S if is_s else g2D, A.OpLedger(), BUDGETS["f4_1x_per_task"], "triggered_schema_ood", t["_oracle"]))
            eval_and_log(seed, "F4_GEN2_COMP", "G2_UNP", t, A.solve_with_schemas(t, g2uS if is_s else g2uD, A.OpLedger(), BUDGETS["f4_1x_per_task"]))
            eval_and_log(seed, "F4_GEN2_COMP", "G2_CROSS", t, A.solve_with_schemas(t, g2D if is_s else g2S, A.OpLedger(), BUDGETS["f4_1x_per_task"]))
            eval_and_log(seed, "F4_GEN2_COMP", "G2_RAND", t, A.solve_with_schemas(t, rS if is_s else rD, A.OpLedger(), BUDGETS["f4_1x_per_task"]))
            eval_and_log(seed, "F4_GEN2_COMP", "G2_NONREC_1X", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f4_1x_per_task"], A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + idx_t), shuffle_candidates=True))
            eval_and_log(seed, "F4_GEN2_COMP", "G2_NONREC_5X", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f4_5x_per_task"], A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + idx_t), shuffle_candidates=True))

        # ---- F5: Triggered Schema-Scoped OOD Probe Certification ----
        union_sch = schS + schD
        for t in A.build_f5_aliasing_tasks(seed):
            eval_and_log(seed, "F5_ALIASING", "NAIVE", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f5_aliasing_per_task"], "naive", t["_oracle"]))
            eval_and_log(seed, "F5_ALIASING", "TRIG_SCH_OOD", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f5_aliasing_per_task"], "triggered_schema_ood", t["_oracle"]))
            eval_and_log(seed, "F5_ALIASING", "FULL_CLD_OOD", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f5_aliasing_per_task"], "full_cold_ood", t["_oracle"], fallback_cold=True))

        # ---- F6: Out-of-Grammar Controls + Leakage-Free f=0 Coincident Boundary ----
        oog, coinc = A.build_f6_controls(seed)
        for t in oog:
            eval_and_log(seed, "F6_NEG_CTRL", "FULL_SYSTEM", t, A.solve_with_schemas(t, union_sch + g2S + g2D, A.OpLedger(), BUDGETS["f6_ctrl_per_task"], fallback_cold=True))
        for t in coinc:
            eval_and_log(seed, "F6_COINCIDENT_F0", "TRIG_SCH_OOD", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f6_ctrl_per_task"], "triggered_schema_ood", t["_oracle"]))

        print(f"  [seed {s_idx+1:2d}/{len(held_seeds)} ({seed})] done ({time.time()-t0:.1f}s)")

    # ---- Aggregates & Exact Statistics ----
    def agg(fam: str, arm: str) -> dict[str, Any]:
        sub = [r for r in rows if r["family"] == fam and r["arm"] == arm]
        n = len(sub)
        s = sum(1 for r in sub if r["solved"])
        fp = sum(1 for r in sub if r["false_positive"])
        ops_l = [r["ops"] for r in sub]
        q_l = [r["queries"] for r in sub]
        return {
            "n": n, "solved": s, "solve_rate": round(s / n, 6) if n else 0.0,
            "wilson_ci95": A.wilson_ci(s, n),
            "false_positives": fp, "fp_rate": round(fp / n, 6) if n else 0.0,
            "fp_cp95_upper": round(A.exact_cp_upper(fp, n), 6) if n else 1.0,
            "mean_ops": round(st.mean(ops_l), 2) if ops_l else 0.0,
            "median_ops": round(st.median(ops_l), 2) if ops_l else 0.0,
            "total_ops": sum(ops_l),
            "mean_queries": round(st.mean(q_l), 4) if q_l else 0.0,
            "solves_per_10k_ops": round((s / max(1, sum(ops_l))) * 10000.0, 4),
        }

    summary: dict[str, dict[str, Any]] = {}
    for fam in sorted({r["family"] for r in rows}):
        summary[fam] = {arm: agg(fam, arm) for arm in sorted({r["arm"] for r in rows if r["family"] == fam})}

    def p_bin(fam: str, a: str, b: str) -> dict[str, Any]:
        ra = {(r["seed"], r["task_id"]): r["solved"] for r in rows if r["family"] == fam and r["arm"] == a}
        rb = {(r["seed"], r["task_id"]): r["solved"] for r in rows if r["family"] == fam and r["arm"] == b}
        ks = sorted(set(ra) & set(rb))
        w = sum(1 for k in ks if ra[k] and not rb[k])
        l = sum(1 for k in ks if rb[k] and not ra[k])
        return {"n_pairs": len(ks), "wins_a": w, "wins_b": l, "ties": len(ks) - w - l, "p_raw": A.exact_sign_test_p(w, l)}

    def p_ops(fam: str, a: str, b: str) -> dict[str, Any]:
        ra = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == a}
        rb = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == b}
        ks = sorted(set(ra) & set(rb))
        w = sum(1 for k in ks if ra[k] < rb[k])
        l = sum(1 for k in ks if ra[k] > rb[k])
        return {"n_pairs": len(ks), "a_cheaper": w, "b_cheaper": l, "ties": len(ks) - w - l, "p_raw": A.exact_sign_test_p(w, l)}

    contrasts = {
        "C1_F1_LGG_vs_CONCRETE_solve": p_bin("F1_1D_TRANSFER", "LGG_OWN", "CONCRETE"),
        "C2_F1_LGG_vs_COLD_ops": p_ops("F1_1D_TRANSFER", "LGG_OWN", "COLD_G0"),
        "C3_F2_DAG_LGG_vs_CONCRETE_solve": p_bin("F2_DAG_XFER", "LGG_D_ZS", "CONCRETE"),
        "C4_F3_GRID_LGG_vs_CONCRETE_solve": p_bin("F3_GRID_XFER", "LGG_D_ZS", "CONCRETE"),
        "C5_F4_G2_TRIG_vs_NONREC_1X_solve": p_bin("F4_GEN2_COMP", "G2_REC_TRIG", "G2_NONREC_1X"),
        "C6_F4_G2_REC_vs_UNP_ops": p_ops("F4_GEN2_COMP", "G2_REC", "G2_UNP"),
        "C7_F5_TRIG_vs_NAIVE_solve": p_bin("F5_ALIASING", "TRIG_SCH_OOD", "NAIVE"),
        "C8_F5_TRIG_vs_FULL_COLD_ops": p_ops("F5_ALIASING", "TRIG_SCH_OOD", "FULL_CLD_OOD"),
    }
    c_names = list(contrasts.keys())
    for k, ph in zip(c_names, A.holm_bonferroni([contrasts[x]["p_raw"] for x in c_names])):
        contrasts[k]["p_holm"] = ph

    secondary = {
        "S1_F2_DAG_LGG_vs_COLD_ops": p_ops("F2_DAG_XFER", "LGG_D_ZS", "COLD_DAG"),
        "S2_F3_GRID_LGGFB_vs_COLD_ops": p_ops("F3_GRID_XFER", "LGG_D_ZS+FB", "COLD_GRID"),
        "S3_F4_G2_TRIG_vs_NONREC_5X_solve": p_bin("F4_GEN2_COMP", "G2_REC_TRIG", "G2_NONREC_5X"),
        "S4_F4_G2_TRIG_vs_NONREC_5X_ops": p_ops("F4_GEN2_COMP", "G2_REC_TRIG", "G2_NONREC_5X"),
        "S5_F4_G2_TRIG_vs_RAND_solve": p_bin("F4_GEN2_COMP", "G2_REC_TRIG", "G2_RAND"),
    }

    # Verify governance receipt hash chains
    gov_ok = True
    for recs in gov_receipts.values():
        prev = "0" * 64
        for rec in recs:
            body = {k: v for k, v in rec.items() if k != "receipt_hash"}
            if body["prev_hash"] != prev:
                gov_ok = False
            exp = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if exp != rec["receipt_hash"]:
                gov_ok = False
            prev = exp

    # LIS rescue check
    lis_rows = [r for r in rows if r["family"] == "F1_1D_TRANSFER" and r["arm"] == "LGG_OWN" and r["task_id"] == "f1D_lis_subseq_dp"]
    lis_rate = sum(1 for r in lis_rows if r["solved"]) / max(1, len(lis_rows))

    f1_o, f1_c, f1_g0, f1_u, f1_x = (summary["F1_1D_TRANSFER"][k] for k in ("LGG_OWN", "CONCRETE", "COLD_G0", "LGG_UNP", "LGG_CROSS"))
    f2_l, f2_c, f2_x, f2_r, f2_g0 = (summary["F2_DAG_XFER"][k] for k in ("LGG_D_ZS", "CONCRETE", "LGG_CROSS_S", "RANDOM_DP", "COLD_DAG"))
    f3_l, f3_fb, f3_c, f3_x, f3_r, f3_g0 = (summary["F3_GRID_XFER"][k] for k in ("LGG_D_ZS", "LGG_D_ZS+FB", "CONCRETE", "LGG_CROSS_S", "RANDOM_DP", "COLD_GRID"))
    f4_rec, f4_trg, f4_unp, f4_crs, f4_rnd, f4_n1, f4_n5 = (summary["F4_GEN2_COMP"][k] for k in ("G2_REC", "G2_REC_TRIG", "G2_UNP", "G2_CROSS", "G2_RAND", "G2_NONREC_1X", "G2_NONREC_5X"))
    f5_nv, f5_tg, f5_fc = (summary["F5_ALIASING"][k] for k in ("NAIVE", "TRIG_SCH_OOD", "FULL_CLD_OOD"))
    f6_oog = summary["F6_NEG_CTRL"]["FULL_SYSTEM"]
    f6_coinc = summary["F6_COINCIDENT_F0"]["TRIG_SCH_OOD"]

    flags = {
        "H1": bool(
            f1_o["solve_rate"] >= 0.90 and lis_rate >= 0.90 and f1_c["solve_rate"] <= 0.05
            and contrasts["C1_F1_LGG_vs_CONCRETE_solve"]["p_holm"] < 0.001
            and f1_o["mean_ops"] <= 0.25 * f1_g0["mean_ops"] and contrasts["C2_F1_LGG_vs_COLD_ops"]["p_holm"] < 0.001
            and f1_o["mean_ops"] < 0.50 * f1_u["mean_ops"] and f1_x["solve_rate"] <= 0.05
        ),
        "H2": bool(
            f2_l["solve_rate"] >= 0.85 and f2_l["mean_ops"] <= 0.25 * f2_g0["mean_ops"]
            and f2_c["solve_rate"] <= 0.05 and f2_x["solve_rate"] <= 0.05 and f2_r["solve_rate"] <= 0.15
            and contrasts["C3_F2_DAG_LGG_vs_CONCRETE_solve"]["p_holm"] < 0.001
        ),
        "H3": bool(
            f3_l["solve_rate"] >= 0.60 and f3_c["solve_rate"] <= 0.05 and f3_x["solve_rate"] <= 0.05 and f3_r["solve_rate"] <= 0.15
            and contrasts["C4_F3_GRID_LGG_vs_CONCRETE_solve"]["p_holm"] < 0.001
            and f3_fb["solve_rate"] >= 0.95 and f3_fb["mean_ops"] <= 0.60 * f3_g0["mean_ops"]
        ),
        "H4": bool(
            f4_trg["solve_rate"] >= 0.90
            and contrasts["C5_F4_G2_TRIG_vs_NONREC_1X_solve"]["p_holm"] < 0.001
            and secondary["S5_F4_G2_TRIG_vs_RAND_solve"]["p_raw"] < 0.001
            and f4_crs["solve_rate"] <= 0.05
            and (f4_trg["solve_rate"] - f4_n5["solve_rate"]) >= 0.15
            and f4_trg["solves_per_10k_ops"] >= 8.0 * f4_n5["solves_per_10k_ops"]
        ),
        "H5": bool(
            f4_rec["mean_ops"] <= 0.65 * f4_unp["mean_ops"]
            and contrasts["C6_F4_G2_REC_vs_UNP_ops"]["p_holm"] < 0.001
            and f4_rec["solve_rate"] >= f4_unp["solve_rate"]
        ),
        "H6": bool(
            f4_trg["fp_rate"] <= 0.02
            and f4_trg["mean_ops"] <= 1.35 * f4_rec["mean_ops"]
            and f4_trg["mean_queries"] <= 0.75
        ),
        "H7": bool(
            f5_tg["solve_rate"] >= 0.95 and f5_tg["fp_rate"] <= 0.03 and f5_nv["fp_rate"] >= 0.80
            and contrasts["C7_F5_TRIG_vs_NAIVE_solve"]["p_holm"] < 0.001
            and f5_tg["mean_ops"] <= 0.40 * f5_fc["mean_ops"]
            and contrasts["C8_F5_TRIG_vs_FULL_COLD_ops"]["p_holm"] < 0.001
            and f5_tg["mean_queries"] <= 3.0
        ),
        "H8": bool(
            f6_oog["false_positives"] == 0 and f6_oog["solved"] == 0
            and f6_coinc["solved"] == 0 and f6_coinc["false_positives"] == f6_coinc["n"]
            and gov_ok
        ),
    }

    if all(flags.values()):
        verdict = "STATEFUL_DP_LGG_CROSS_DOMAIN_SUPPORTED"
    elif all(flags[k] for k in ("H1", "H2", "H3", "H4", "H5", "H8")):
        verdict = "PARTIAL_SUPPORT"
    else:
        verdict = "NOT_SUPPORTED"

    results = {
        "study_id": A.STUDY_ID,
        "status": A.STATUS,
        "prereg_sha256": sha256_file(OUT / "AST2_PREREGISTRATION.json"),
        "n_held_seeds": len(held_seeds),
        "n_unique_held_tasks": len(all_tasks),
        "n_evaluations": len(rows),
        "total_ops_charged": total_ops_charged,
        "model_calls": 0,
        "external_replications": 0,
        "wall_s": round(time.time() - t0, 2),
        "lis_rescue_rate": round(lis_rate, 6),
        "governance_chain_intact": gov_ok,
        "summary": summary,
        "contrasts": contrasts,
        "secondary_contrasts": secondary,
        "flags": flags,
        "verdict": verdict,
        "g1_discovery_summary": g1_summary,
    }

    (OUT / "AST2_RESULTS.json").write_text(json.dumps(results, indent=2) + "\n")
    (OUT / "AST2_ROWS.json").write_text(json.dumps(rows, indent=1) + "\n")
    (OUT / "AST2_TASKS.json").write_text(json.dumps(all_tasks, indent=1) + "\n")
    (OUT / "AST2_GOVERNANCE_RECEIPTS.json").write_text(json.dumps(gov_receipts, indent=1) + "\n")

    print("\n================ RSI-AST-2 CONFIRMATORY SUMMARY ================")
    print(f"Verdict: {verdict}")
    print("Flags:", flags)
    print(f"LIS rescue rate (was 0/48 in AST-1): {lis_rate:.4f}")
    for fam, arms in summary.items():
        print(f"\n[{fam}]")
        for arm, m in arms.items():
            print(f"  {arm:15s}: solve={m['solve_rate']:.4f} ({m['solved']:3d}/{m['n']:3d}) fp={m['false_positives']:2d} ops={m['mean_ops']:8.1f} q={m['mean_queries']:.2f} eff={m['solves_per_10k_ops']:6.2f}")
    print(f"\nTotal charged ops: {total_ops_charged:,} | Wall: {results['wall_s']}s")


if __name__ == "__main__":
    pre = freeze_preregistration()
    run_confirmatory(pre)
