#!/usr/bin/env python3
"""RSI-AST-1 Confirmatory Study Driver.

Strictly enforces:
  1. Freeze preregistration ONCE via `prereg_guard.freeze` with fresh drand beacon
     and RFC-3161 Sectigo/DigiCert timestamp BEFORE drawing/running any held seed.
  2. Code hashes recorded in preregistration before execution.
  3. Zero access to `hidden_eval` by any solver, inventor, certifier, or meta-controller.
  4. Honest op ledger accounting for every evaluation, LGG call, probe, query, and meta-update.
  5. Complete raw task + row + governance receipt logging for zero-CAIN offline replay.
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
from cain.meta_evo_v10 import ast1_algorithmic_lgg as A  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402

OUT = REPO / "CAIN42_RSI_AST1_ALGORITHMIC_SCHEMA_2026-12-13"
OUT.mkdir(parents=True, exist_ok=True)

DEV_SEEDS = [9101, 9102]
N_HELD_SEEDS = 12

BUDGETS = {
    "g1_discovery_per_task": 6000,
    "f1_per_task": 2500,
    "f2_ho11_per_task": 3500,
    "f3_1x_per_task": 4000,
    "f3_5x_per_task": 20000,
    "f4_aliasing_per_task": 12000,
    "f5_neg_ctrl_per_task": 5000,
    "f6_stream_per_task": 6000,
}

CODE_FILES = [
    "cain/meta_evo_v10/ast1_algorithmic_lgg.py",
    "cain/meta_evo_v10/prereg_guard.py",
    "cain/meta_evo_v7/constraint_family.py",
    "CAIN42_RSI_AST1_ALGORITHMIC_SCHEMA_2026-12-13/run_ast1.py",
]


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def derive_seeds(beacon_hex: str, n: int, forbidden: set[int]) -> list[int]:
    seeds = []
    ctr = 0
    while len(seeds) < n:
        h = hashlib.sha256(f"RSI-AST-1|held_seed|{beacon_hex}|{ctr}".encode()).hexdigest()
        val = 100000 + (int(h[:8], 16) % 899999)
        ctr += 1
        if val not in forbidden and val not in seeds:
            seeds.append(val)
    return seeds


def freeze_preregistration() -> tuple[dict[str, Any], pathlib.Path]:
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
            "max_schemas_per_lineage": 8,
        },
        "code_hashes": code_hashes,
        "hypotheses": {
            "H1": "F1 Transfer: LGG_OWN solve >= 0.80 vs CONCRETE_LIB <= 0.05 (p_Holm < 0.001) AND LGG_OWN ops <= 0.60x COLD_FLAT_G0 AND <= 0.40x LGG_UNPRUNED (paired sign p_Holm < 0.001).",
            "H2": "Causal Lineage Specificity: LGG_CROSS solve <= 0.10 on F1 and <= 0.05 on F3, strictly below own-lineage (p_Holm < 0.001).",
            "H3": "Standing HO-11 Fifth Family Zero-Shot Bridge (F2): HO11_LGG_ONLY solve >= 0.55 vs HO11_CONCRETE <= 0.05 (p_Holm < 0.001) AND HO11_LGG+FB solve >= 0.75 at mean ops < HO11_COLD_G0.",
            "H4": "Gen-2 Higher-Order Recursive Compounding (F3): G2_RECURSIVE solve >= 0.70 strictly beats G2_NONREC_1X and G2_RANDOM (p_Holm < 0.001) AND achieves >= 3.0x solve-per-op efficiency vs G2_NONREC_5X with non-inferior solve (G2_RECURSIVE >= G2_NONREC_5X - 0.05).",
            "H5": "Strategic Forgetting vs Complexity Bloat (F3): G2_RECURSIVE beats G2_UNPRUNED on solve by >= +0.30 (p_Holm < 0.001) AND at lower mean ops.",
            "H6": "Structural OOD Probe Certification (F4): ood_probe solve >= 0.90, fp <= 0.05 vs naive fp >= 0.40 (p_Holm < 0.001), mean queries <= 3.0.",
            "H7": "Negative Control Soundness & Governance Chain: F5 neg_ctrl fp == 0/48 AND 100% intact governance receipt hash chains.",
            "H8": "Third-Order Online Adaptive Meta-Search (F6): META_ADAPTIVE non-inferior solve (>= STATIC_LGG - 0.01) at mean ops <= 0.93x STATIC_LGG (paired sign p_Holm < 0.05) AND mean ops < RANDOM_ORDER_LGG.",
        },
        "multiple_comparison_correction": "Holm-Bonferroni across 8 primary exact paired tests (alpha = 0.05).",
        "verdict_rule": {
            "ALGORITHMIC_LGG_SCHEMA_RECURSION_SUPPORTED": "All H1..H8 PASS.",
            "PARTIAL_SUPPORT": "Core H1..H7 PASS, H8 FAIL.",
            "NOT_SUPPORTED": "Any of H1..H7 FAIL.",
        },
    }
    prereg_path = OUT / "AST1_PREREGISTRATION.json"
    freeze(prereg_path, prereg, indent=2)
    ts_ok, tsa = tsr_stamp(prereg_path)
    ts_meta = {
        "prereg_sha256": sha256_file(prereg_path),
        "rfc3161_verified": ts_ok,
        "tsa": tsa,
        "stamped_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (OUT / "AST1_PREREG_TS.json").write_text(json.dumps(ts_meta, indent=2) + "\n")
    print(f"[PREREG FROZEN] sha256={ts_meta['prereg_sha256'][:16]}... rfc3161={ts_ok} ({tsa})")
    return prereg, prereg_path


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
        ledA, ledB = A.OpLedger(), A.OpLedger()
        gateA = A.GovernancePromotionGate(max_branching=96, min_fixed_nodes=4, min_mdl_gain=1.0)
        gateB = A.GovernancePromotionGate(max_branching=96, min_fixed_nodes=4, min_mdl_gain=1.0)

        # ---- Gen-1 Discovery (Lineages A & B, strictly disjoint from F1..F6) ----
        g1A = A.build_g1_train_lineage_a(seed)
        g1B = A.build_g1_train_lineage_b(seed)
        astsA: list[tuple] = []
        astsB: list[tuple] = []
        g1A_ok = g1B_ok = 0
        for t in g1A:
            r = A.solve_cold_flat(t, ledA, BUDGETS["g1_discovery_per_task"], ("id",), True, "ood_probe", t["_oracle"])
            ok, _fp = A.verify_ast_on_hidden(r["ast"], t)
            g1A_ok += int(ok)
            if r["ast"] is not None:
                astsA.append(r["ast"])
        for t in g1B:
            r = A.solve_cold_flat(t, ledB, BUDGETS["g1_discovery_per_task"], ("id",), True, "ood_probe", t["_oracle"])
            ok, _fp = A.verify_ast_on_hidden(r["ast"], t)
            g1B_ok += int(ok)
            if r["ast"] is not None:
                astsB.append(r["ast"])

        schA, rawA = A.invent_lgg_schemas(astsA, ledA, "A", prune=True, max_branching=96, max_schemas=8, gate=gateA)
        schB, rawB = A.invent_lgg_schemas(astsB, ledB, "B", prune=True, max_branching=96, max_schemas=8, gate=gateB)
        unpA, _ = A.invent_lgg_schemas(astsA, A.OpLedger(), "A", prune=False)
        unpB, _ = A.invent_lgg_schemas(astsB, A.OpLedger(), "B", prune=False)

        total_ops_charged += ledA.total_ops + ledB.total_ops
        gov_receipts[f"s{seed}_A"] = gateA.receipts
        gov_receipts[f"s{seed}_B"] = gateB.receipts

        g1_summary.append({
            "seed": seed,
            "g1A_solved": g1A_ok, "g1A_total": len(g1A),
            "g1B_solved": g1B_ok, "g1B_total": len(g1B),
            "schemas_A": [s.to_dict() for s in schA],
            "schemas_B": [s.to_dict() for s in schB],
            "raw_count_A": len(rawA), "raw_count_B": len(rawB),
            "unpruned_count_A": len(unpA), "unpruned_count_B": len(unpB),
            "ledger_A": ledA.snapshot(),
            "ledger_B": ledB.snapshot(),
        })

        # ---- F1: Unseen Parameter-Substituted Transfer ----
        f1 = A.build_f1_transfer_tasks(seed)
        for t in f1:
            own_asts = astsA if t["lineage"] == "A" else astsB
            own_sch = schA if t["lineage"] == "A" else schB
            cross_sch = schB if t["lineage"] == "A" else schA
            unp_sch = unpA if t["lineage"] == "A" else unpB
            eval_and_log(seed, "F1_TRANSFER", "CONCRETE_LIB", t, A.solve_with_concrete_lib(t, own_asts, A.OpLedger(), BUDGETS["f1_per_task"]))
            eval_and_log(seed, "F1_TRANSFER", "COLD_FLAT_G0", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f1_per_task"], ("id",)))
            eval_and_log(seed, "F1_TRANSFER", "LGG_OWN", t, A.solve_with_schemas(t, own_sch, A.OpLedger(), BUDGETS["f1_per_task"]))
            eval_and_log(seed, "F1_TRANSFER", "LGG_CROSS", t, A.solve_with_schemas(t, cross_sch, A.OpLedger(), BUDGETS["f1_per_task"]))
            eval_and_log(seed, "F1_TRANSFER", "LGG_UNPRUNED", t, A.solve_with_schemas(t, unp_sch, A.OpLedger(), BUDGETS["f1_per_task"]))

        # ---- F2: Pre-Existing HO-11 Fifth Family Zero-Shot Bridge ----
        f2 = A.build_f2_ho11_tasks(seed)
        union_sch = schA + schB
        for t in f2:
            eval_and_log(seed, "F2_HO11_BRIDGE", "HO11_CONCRETE", t, A.solve_with_concrete_lib(t, astsA + astsB, A.OpLedger(), BUDGETS["f2_ho11_per_task"]))
            eval_and_log(seed, "F2_HO11_BRIDGE", "HO11_LGG_ONLY", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f2_ho11_per_task"], fallback_cold=False))
            eval_and_log(seed, "F2_HO11_BRIDGE", "HO11_LGG+FB", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f2_ho11_per_task"], fallback_cold=True))
            eval_and_log(seed, "F2_HO11_BRIDGE", "HO11_COLD_G0", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f2_ho11_per_task"], ("id",)))

        # ---- F3: Gen-2 Higher-Order Recursive Compositional Tasks ----
        f3 = A.build_f3_gen2_compositional_tasks(seed)
        g2A = [l for s in schA for l in A.lift_schema_for_gen2(s)]
        g2B = [l for s in schB for l in A.lift_schema_for_gen2(s)]
        g2_unpA = [l for s in unpA for l in A.lift_schema_for_gen2(s)]
        g2_unpB = [l for s in unpB for l in A.lift_schema_for_gen2(s)]
        rand_g2_A = A.make_random_schemas(len(g2A), random.Random(seed * 31 + 7), A.SEQ_TX_BASE + A.SEQ_TX_DEPTH2)
        rand_g2_B = A.make_random_schemas(len(g2B), random.Random(seed * 31 + 13), A.SEQ_TX_BASE + A.SEQ_TX_DEPTH2)

        for idx_t, t in enumerate(f3):
            is_a = (t["lineage"] == "A")
            eval_and_log(seed, "F3_GEN2_COMP", "G2_RECURSIVE", t, A.solve_with_schemas(t, g2A if is_a else g2B, A.OpLedger(), BUDGETS["f3_1x_per_task"]))
            eval_and_log(seed, "F3_GEN2_COMP", "G2_UNPRUNED", t, A.solve_with_schemas(t, g2_unpA if is_a else g2_unpB, A.OpLedger(), BUDGETS["f3_1x_per_task"]))
            eval_and_log(seed, "F3_GEN2_COMP", "G2_CROSS", t, A.solve_with_schemas(t, g2B if is_a else g2A, A.OpLedger(), BUDGETS["f3_1x_per_task"]))
            eval_and_log(seed, "F3_GEN2_COMP", "G2_RANDOM", t, A.solve_with_schemas(t, rand_g2_A if is_a else rand_g2_B, A.OpLedger(), BUDGETS["f3_1x_per_task"]))
            eval_and_log(seed, "F3_GEN2_COMP", "G2_NONREC_1X", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f3_1x_per_task"], A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + idx_t), shuffle_candidates=True))
            eval_and_log(seed, "F3_GEN2_COMP", "G2_NONREC_5X", t, A.solve_cold_flat(t, A.OpLedger(), BUDGETS["f3_5x_per_task"], A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + idx_t), shuffle_candidates=True))

        # ---- F4: Adversarial Degenerate-Distribution Aliasing ----
        f4 = A.build_f4_aliasing_tasks(seed)
        for t in f4:
            eval_and_log(seed, "F4_ALIASING", "NAIVE_CERT", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f4_aliasing_per_task"], fallback_cold=True, certify_mode="naive", oracle=t["_oracle"]))
            eval_and_log(seed, "F4_ALIASING", "OOD_PROBE_CERT", t, A.solve_with_schemas(t, union_sch, A.OpLedger(), BUDGETS["f4_aliasing_per_task"], fallback_cold=True, certify_mode="ood_probe", oracle=t["_oracle"]))

        # ---- F5: Out-of-Grammar Negative Controls ----
        f5 = A.build_f5_negative_controls(seed)
        for t in f5:
            eval_and_log(seed, "F5_NEG_CTRL", "FULL_SYSTEM", t, A.solve_with_schemas(t, union_sch + g2A + g2B, A.OpLedger(), BUDGETS["f5_neg_ctrl_per_task"], fallback_cold=True))

        # ---- F6: Non-Stationary 4-Block Regime Shift Stream ----
        f6 = A.build_f6_nonstationary_stream(seed)
        g2_d1_A = [l for s in schA for l in A.lift_schema_for_gen2(s, tx_pool=A.SEQ_TX_BASE)]
        g2_d1_B = [l for s in schB for l in A.lift_schema_for_gen2(s, tx_pool=A.SEQ_TX_BASE)]
        all_sch = schA + schB + g2_d1_A + g2_d1_B
        rand_order_rng = random.Random(seed * 53 + 19)
        ctrl = A.AdaptiveMetaSchemaController(all_sch)
        for t in f6:
            eval_and_log(seed, "F6_NONSTATIONARY", "STATIC_LGG", t, A.solve_with_schemas(t, all_sch, A.OpLedger(), BUDGETS["f6_stream_per_task"]))
            shuf = list(all_sch)
            rand_order_rng.shuffle(shuf)
            eval_and_log(seed, "F6_NONSTATIONARY", "RANDOM_ORDER_LGG", t, A.solve_with_schemas(t, shuf, A.OpLedger(), BUDGETS["f6_stream_per_task"]))
            eval_and_log(seed, "F6_NONSTATIONARY", "META_ADAPTIVE", t, ctrl.solve_and_update(t, A.OpLedger(), BUDGETS["f6_stream_per_task"]))

        print(f"  [seed {s_idx+1:2d}/{len(held_seeds)} ({seed})] done ({time.time()-t0:.1f}s)")

    # ---- Aggregate & Statistical Analysis ----
    def agg(family: str, arm: str) -> dict[str, Any]:
        sub = [r for r in rows if r["family"] == family and r["arm"] == arm]
        n = len(sub)
        s = sum(1 for r in sub if r["solved"])
        fp = sum(1 for r in sub if r["false_positive"])
        ops_l = [r["ops"] for r in sub]
        q_l = [r["queries"] for r in sub]
        mean_ops = st.mean(ops_l) if ops_l else 0.0
        return {
            "n": n,
            "solved": s,
            "solve_rate": round(s / n, 6) if n else 0.0,
            "wilson_ci95": A.wilson_ci(s, n),
            "false_positives": fp,
            "fp_rate": round(fp / n, 6) if n else 0.0,
            "fp_cp95_upper": round(A.exact_cp_upper(fp, n), 6) if n else 1.0,
            "mean_ops": round(mean_ops, 2),
            "median_ops": round(st.median(ops_l), 2) if ops_l else 0.0,
            "total_ops": sum(ops_l),
            "mean_queries": round(st.mean(q_l), 4) if q_l else 0.0,
            "solves_per_10k_ops": round((s / max(1, sum(ops_l))) * 10000.0, 4),
        }

    summary: dict[str, dict[str, Any]] = {}
    for fam in sorted({r["family"] for r in rows}):
        summary[fam] = {}
        for arm in sorted({r["arm"] for r in rows if r["family"] == fam}):
            summary[fam][arm] = agg(fam, arm)

    # Paired exact tests (8 primary preregistered contrasts for Holm-Bonferroni)
    def paired_binary(fam: str, arm_a: str, arm_b: str, key: str = "solved") -> dict[str, Any]:
        ra = {(r["seed"], r["task_id"]): r[key] for r in rows if r["family"] == fam and r["arm"] == arm_a}
        rb = {(r["seed"], r["task_id"]): r[key] for r in rows if r["family"] == fam and r["arm"] == arm_b}
        keys = sorted(set(ra) & set(rb))
        w = sum(1 for k in keys if ra[k] and not rb[k])
        l = sum(1 for k in keys if rb[k] and not ra[k])
        t_both = sum(1 for k in keys if ra[k] == rb[k])
        return {"n_pairs": len(keys), "wins_a": w, "wins_b": l, "ties": t_both, "p_raw": A.exact_sign_test_p(w, l)}

    def paired_ops_less(fam: str, arm_a: str, arm_b: str) -> dict[str, Any]:
        ra = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == arm_a}
        rb = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == arm_b}
        keys = sorted(set(ra) & set(rb))
        w = sum(1 for k in keys if ra[k] < rb[k])
        l = sum(1 for k in keys if ra[k] > rb[k])
        t_eq = sum(1 for k in keys if ra[k] == rb[k])
        return {"n_pairs": len(keys), "a_cheaper": w, "b_cheaper": l, "ties": t_eq, "p_raw": A.exact_sign_test_p(w, l)}

    contrasts = {
        "C1_F1_LGG_vs_CONCRETE_solve": paired_binary("F1_TRANSFER", "LGG_OWN", "CONCRETE_LIB", "solved"),
        "C2_F1_LGG_vs_COLD_ops": paired_ops_less("F1_TRANSFER", "LGG_OWN", "COLD_FLAT_G0"),
        "C3_F1_LGG_vs_CROSS_solve": paired_binary("F1_TRANSFER", "LGG_OWN", "LGG_CROSS", "solved"),
        "C4_F2_HO11_LGG_ONLY_vs_CONCRETE_solve": paired_binary("F2_HO11_BRIDGE", "HO11_LGG_ONLY", "HO11_CONCRETE", "solved"),
        "C5_F3_G2_REC_vs_NONREC_1X_solve": paired_binary("F3_GEN2_COMP", "G2_RECURSIVE", "G2_NONREC_1X", "solved"),
        "C6_F3_G2_REC_vs_UNPRUNED_solve": paired_binary("F3_GEN2_COMP", "G2_RECURSIVE", "G2_UNPRUNED", "solved"),
        "C7_F4_OOD_vs_NAIVE_solve": paired_binary("F4_ALIASING", "OOD_PROBE_CERT", "NAIVE_CERT", "solved"),
        "C8_F6_META_vs_STATIC_ops": paired_ops_less("F6_NONSTATIONARY", "META_ADAPTIVE", "STATIC_LGG"),
    }
    c_names = list(contrasts.keys())
    p_holm_list = A.holm_bonferroni([contrasts[k]["p_raw"] for k in c_names])
    for k, ph in zip(c_names, p_holm_list):
        contrasts[k]["p_holm"] = ph

    # Secondary diagnostic contrasts
    secondary = {
        "S1_F1_LGG_vs_UNPRUNED_ops": paired_ops_less("F1_TRANSFER", "LGG_OWN", "LGG_UNPRUNED"),
        "S2_F3_G2_REC_vs_RANDOM_solve": paired_binary("F3_GEN2_COMP", "G2_RECURSIVE", "G2_RANDOM", "solved"),
        "S3_F3_G2_REC_vs_CROSS_solve": paired_binary("F3_GEN2_COMP", "G2_RECURSIVE", "G2_CROSS", "solved"),
        "S4_F3_G2_REC_vs_NONREC_5X_ops": paired_ops_less("F3_GEN2_COMP", "G2_RECURSIVE", "G2_NONREC_5X"),
        "S5_F6_META_vs_RANDOM_ORDER_ops": paired_ops_less("F6_NONSTATIONARY", "META_ADAPTIVE", "RANDOM_ORDER_LGG"),
    }

    # Verify governance receipt chains
    gov_chain_ok = True
    for _gk, recs in gov_receipts.items():
        prev = "0" * 64
        for rec in recs:
            body = {k: v for k, v in rec.items() if k != "receipt_hash"}
            if body["prev_hash"] != prev:
                gov_chain_ok = False
            expected = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if expected != rec["receipt_hash"]:
                gov_chain_ok = False
            prev = expected

    # Evaluate preregistered H1..H8 flags
    f1_lgg = summary["F1_TRANSFER"]["LGG_OWN"]
    f1_con = summary["F1_TRANSFER"]["CONCRETE_LIB"]
    f1_cold = summary["F1_TRANSFER"]["COLD_FLAT_G0"]
    f1_unp = summary["F1_TRANSFER"]["LGG_UNPRUNED"]
    f1_crs = summary["F1_TRANSFER"]["LGG_CROSS"]

    f2_lgg = summary["F2_HO11_BRIDGE"]["HO11_LGG_ONLY"]
    f2_fb = summary["F2_HO11_BRIDGE"]["HO11_LGG+FB"]
    f2_con = summary["F2_HO11_BRIDGE"]["HO11_CONCRETE"]
    f2_cold = summary["F2_HO11_BRIDGE"]["HO11_COLD_G0"]

    f3_rec = summary["F3_GEN2_COMP"]["G2_RECURSIVE"]
    f3_unp = summary["F3_GEN2_COMP"]["G2_UNPRUNED"]
    f3_crs = summary["F3_GEN2_COMP"]["G2_CROSS"]
    f3_rnd = summary["F3_GEN2_COMP"]["G2_RANDOM"]
    f3_n1 = summary["F3_GEN2_COMP"]["G2_NONREC_1X"]
    f3_n5 = summary["F3_GEN2_COMP"]["G2_NONREC_5X"]

    f4_nv = summary["F4_ALIASING"]["NAIVE_CERT"]
    f4_od = summary["F4_ALIASING"]["OOD_PROBE_CERT"]

    f5_ctrl = summary["F5_NEG_CTRL"]["FULL_SYSTEM"]

    f6_st = summary["F6_NONSTATIONARY"]["STATIC_LGG"]
    f6_rn = summary["F6_NONSTATIONARY"]["RANDOM_ORDER_LGG"]
    f6_mt = summary["F6_NONSTATIONARY"]["META_ADAPTIVE"]

    flags = {
        "H1": bool(
            f1_lgg["solve_rate"] >= 0.80
            and f1_con["solve_rate"] <= 0.05
            and contrasts["C1_F1_LGG_vs_CONCRETE_solve"]["p_holm"] < 0.001
            and f1_lgg["mean_ops"] <= 0.60 * f1_cold["mean_ops"]
            and f1_lgg["mean_ops"] <= 0.40 * f1_unp["mean_ops"]
            and contrasts["C2_F1_LGG_vs_COLD_ops"]["p_holm"] < 0.001
        ),
        "H2": bool(
            f1_crs["solve_rate"] <= 0.10
            and f3_crs["solve_rate"] <= 0.05
            and contrasts["C3_F1_LGG_vs_CROSS_solve"]["p_holm"] < 0.001
        ),
        "H3": bool(
            f2_lgg["solve_rate"] >= 0.55
            and f2_con["solve_rate"] <= 0.05
            and contrasts["C4_F2_HO11_LGG_ONLY_vs_CONCRETE_solve"]["p_holm"] < 0.001
            and f2_fb["solve_rate"] >= 0.75
            and f2_fb["mean_ops"] < f2_cold["mean_ops"]
        ),
        "H4": bool(
            f3_rec["solve_rate"] >= 0.70
            and contrasts["C5_F3_G2_REC_vs_NONREC_1X_solve"]["p_holm"] < 0.001
            and secondary["S2_F3_G2_REC_vs_RANDOM_solve"]["p_raw"] < 0.001
            and f3_rec["solves_per_10k_ops"] >= 3.0 * f3_n5["solves_per_10k_ops"]
            and f3_rec["solve_rate"] >= f3_n5["solve_rate"] - 0.05
        ),
        "H5": bool(
            (f3_rec["solve_rate"] - f3_unp["solve_rate"]) >= 0.30
            and contrasts["C6_F3_G2_REC_vs_UNPRUNED_solve"]["p_holm"] < 0.001
            and f3_rec["mean_ops"] < f3_unp["mean_ops"]
        ),
        "H6": bool(
            f4_od["solve_rate"] >= 0.90
            and f4_od["fp_rate"] <= 0.05
            and f4_nv["fp_rate"] >= 0.40
            and contrasts["C7_F4_OOD_vs_NAIVE_solve"]["p_holm"] < 0.001
            and f4_od["mean_queries"] <= 3.0
        ),
        "H7": bool(
            f5_ctrl["false_positives"] == 0
            and f5_ctrl["solved"] == 0
            and gov_chain_ok
        ),
        "H8": bool(
            f6_mt["solve_rate"] >= f6_st["solve_rate"] - 0.01
            and f6_mt["mean_ops"] <= 0.93 * f6_st["mean_ops"]
            and contrasts["C8_F6_META_vs_STATIC_ops"]["p_holm"] < 0.05
            and f6_mt["mean_ops"] < f6_rn["mean_ops"]
        ),
    }

    if all(flags.values()):
        verdict = "ALGORITHMIC_LGG_SCHEMA_RECURSION_SUPPORTED"
    elif all(flags[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")):
        verdict = "PARTIAL_SUPPORT"
    else:
        verdict = "NOT_SUPPORTED"

    # Per-task breakdown on F2 HO-11
    ho11_by_task: dict[str, dict[str, Any]] = {}
    for tid in sorted({r["task_id"] for r in rows if r["family"] == "F2_HO11_BRIDGE"}):
        ho11_by_task[tid] = {}
        for arm in ("HO11_CONCRETE", "HO11_LGG_ONLY", "HO11_LGG+FB", "HO11_COLD_G0"):
            sub = [r for r in rows if r["family"] == "F2_HO11_BRIDGE" and r["task_id"] == tid and r["arm"] == arm]
            ho11_by_task[tid][arm] = {
                "solved": sum(1 for r in sub if r["solved"]),
                "fp": sum(1 for r in sub if r["false_positive"]),
                "n": len(sub),
                "mean_ops": round(st.mean(r["ops"] for r in sub), 1),
            }

    results = {
        "study_id": A.STUDY_ID,
        "status": A.STATUS,
        "prereg_sha256": sha256_file(OUT / "AST1_PREREGISTRATION.json"),
        "n_held_seeds": len(held_seeds),
        "n_unique_held_tasks": len(all_tasks),
        "n_evaluations": len(rows),
        "total_ops_charged": total_ops_charged,
        "model_calls": 0,
        "external_replications": 0,
        "wall_s": round(time.time() - t0, 2),
        "governance_chain_intact": gov_chain_ok,
        "summary": summary,
        "ho11_by_task": ho11_by_task,
        "contrasts": contrasts,
        "secondary_contrasts": secondary,
        "flags": flags,
        "verdict": verdict,
        "g1_discovery_summary": g1_summary,
    }

    (OUT / "AST1_RESULTS.json").write_text(json.dumps(results, indent=2) + "\n")
    (OUT / "AST1_ROWS.json").write_text(json.dumps(rows, indent=1) + "\n")
    (OUT / "AST1_TASKS.json").write_text(json.dumps(all_tasks, indent=1) + "\n")
    (OUT / "AST1_GOVERNANCE_RECEIPTS.json").write_text(json.dumps(gov_receipts, indent=1) + "\n")

    print("\n================ CONFIRMATORY SUMMARY ================")
    print(f"Verdict: {verdict}")
    print("Flags:", flags)
    for fam, arms in summary.items():
        print(f"\n[{fam}]")
        for arm, m in arms.items():
            print(f"  {arm:18s}: solve={m['solve_rate']:.4f} ({m['solved']:3d}/{m['n']:3d}) fp={m['false_positives']:2d} ops={m['mean_ops']:8.1f} q={m['mean_queries']:.2f} eff={m['solves_per_10k_ops']:6.2f}")
    print(f"\nTotal charged ops: {total_ops_charged:,} | Wall: {results['wall_s']}s")


if __name__ == "__main__":
    pre, _ = freeze_preregistration()
    run_confirmatory(pre)
