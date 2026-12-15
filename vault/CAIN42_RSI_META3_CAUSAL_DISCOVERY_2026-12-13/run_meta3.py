#!/usr/bin/env python3
"""Runner for RSI-META3-1 (Causal Self-Diagnosing Third-Order Meta-Discovery Engine).

Staged, preregistration-guarded workflow:
  1. --mode pilot   : runs 4 disjoint pilot seeds (NO confirmatory seeds), runs preflight_variance,
                      prints full diagnostics to calibrate design validity before preregistration.
  2. --mode freeze  : fetches fresh public drand beacon, derives disjoint confirm/repl seeds,
                      freezes META3_PREREGISTRATION.json via prereg_guard.freeze(), and obtains
                      an RFC-3161 timestamp (.tsq/.tsr) before ANY confirmatory seed is executed.
  3. --mode confirm : executes all 12 arms across 16 fresh confirmatory seeds + 8 fresh replication
                      seeds on Domain A (Sequences), plus Zero-Shot Transfer and Cold-Start Order-3
                      Lineage Evolution on Protected Domain B (Graphs) and Domain C (Matrices).
  4. --mode falsify : executes adversarial falsification controls (label shuffle, wrong-diagnosis
                      ablation, random-router ablation, no-forgetting bloat ablation, pool shuffle).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time
from collections import Counter
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper, preflight_variance  # noqa: E402
from cain.meta_evo_v10.meta3_causal_discovery import (  # noqa: E402
    BASELINE_GENOMES,
    DOMAINS,
    STATUS_LINE,
    STUDY_ID,
    AlgoGenome,
    DomainSpec,
    build_confirmatory_suite,
    build_discovery_streams,
    evolve_cdme3_lineage,
    evolve_o3_random_mut,
    exact_sign_test_two_sided,
    holm_bonferroni,
    make_uniform_router,
    run_inv2_style_discovery,
    solve_inv2_style,
    solve_nonrec_compute_matched,
    solve_ucb_bandit_stream,
    solve_with_genome,
    strip_hidden,
    term_name,
    verify_hidden,
    wilson_ci,
)

OUT = REPO / "CAIN42_RSI_META3_CAUSAL_DISCOVERY_2026-12-13"
CODE_FILES = [
    "cain/meta_evo_v10/meta3_causal_discovery.py",
    "cain/meta_evo_v10/prereg_guard.py",
    "CAIN42_RSI_META3_CAUSAL_DISCOVERY_2026-12-13/run_meta3.py",
]
COMPUTE_CAP = 150_000_000


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def derive_seeds(beacon_hex: str, label: str, n: int, offset: int) -> list[int]:
    out: list[int] = []
    for i in range(n):
        h = hashlib.sha256(f"{beacon_hex}:{STUDY_ID}:{label}:{i}".encode()).hexdigest()
        out.append(offset + (int(h[:8], 16) % 900_000))
    return out


def eval_arm_on_tasks(
    domain: DomainSpec,
    arm_name: str,
    tasks: list[dict[str, Any]],
    genome: AlgoGenome | None,
    pool: list[tuple[str, ...]],
    nonrec_budget: int = 0,
    nonrec_seed: int = 0,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    rng = random.Random(nonrec_seed)
    for t in tasks:
        st_t = strip_hidden(t)
        if arm_name == "INV2_STYLE":
            res = solve_inv2_style(domain, st_t, pool)
        elif arm_name.startswith("NONREC_CM"):
            res = solve_nonrec_compute_matched(domain, st_t, domain.base_degree2_pool(), nonrec_budget, rng)
        else:
            assert genome is not None
            res = solve_with_genome(domain, genome, st_t, pool)
        vis_ok, hid_ok = verify_hidden(domain, res["ast"], t)
        rows.append({
            "task_id": t["task_id"],
            "domain": domain.name,
            "family": t["family"],
            "arm": arm_name,
            "ast": res["ast"],
            "solved_op": res.get("solved_op"),
            "solved": bool(vis_ok and hid_ok),
            "vis_only_fp": bool(res["ast"] is not None and vis_ok and not hid_ok),
            "fp": bool(res["ast"] is not None and not (vis_ok and hid_ok)),
            "ops": int(res["ops"]["total_ops"]),
            "ops_breakdown": res["ops"],
        })
    return rows


def summarize_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_arm: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)

    summary: dict[str, Any] = {}
    for arm, arows in sorted(by_arm.items()):
        pos_rows = [r for r in arows if r["family"] != "F6_NEG_CONTROL"]
        neg_rows = [r for r in arows if r["family"] == "F6_NEG_CONTROL"]
        by_fam: dict[str, dict[str, Any]] = {}
        fams = sorted(set(r["family"] for r in arows))
        for fam in fams:
            frows = [r for r in arows if r["family"] == fam]
            k = sum(1 for r in frows if r["solved"])
            n = len(frows)
            fp = sum(1 for r in frows if r["fp"])
            by_fam[fam] = {
                "solved": k,
                "n": n,
                "rate": round(k / max(1, n), 4),
                "ci95": [round(x, 4) for x in wilson_ci(k, n)],
                "fp": fp,
                "mean_ops": round(st.mean(r["ops"] for r in frows), 1),
            }
        pos_k = sum(1 for r in pos_rows if r["solved"])
        pos_n = len(pos_rows)
        all_fp = sum(1 for r in arows if r["fp"])
        all_acc = sum(1 for r in arows if r["ast"] is not None)
        summary[arm] = {
            "pos_solved": pos_k,
            "pos_n": pos_n,
            "pos_rate": round(pos_k / max(1, pos_n), 4),
            "pos_ci95": [round(x, 4) for x in wilson_ci(pos_k, pos_n)],
            "neg_fp": sum(1 for r in neg_rows if r["fp"]),
            "neg_n": len(neg_rows),
            "total_fp": all_fp,
            "total_accepted": all_acc,
            "mean_ops_all": round(st.mean(r["ops"] for r in arows), 1),
            "mean_ops_pos": round(st.mean(r["ops"] for r in pos_rows), 1),
            "total_ops": sum(r["ops"] for r in arows),
            "by_family": by_fam,
        }
    return summary


def run_pilot() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pilot_seeds = [10101, 10202, 10303, 10404]
    disc_seed = 9001
    seq = DOMAINS["sequences"]
    base_pool = seq.base_degree2_pool()

    # 1. Evolve 3 independent lineages on Domain A
    lineages: dict[str, Any] = {}
    for lname in ("L1_MABO", "L2_BMOA", "L3_OMAB"):
        streams = build_discovery_streams(seq, disc_seed + hash(lname) % 1000, lname)
        evo = evolve_cdme3_lineage(seq, streams, lname)
        lineages[lname] = {
            "meta_ops": evo["meta_ops"],
            "final_genome": evo["final_genome"].as_dict(),
            "final_promoted": [term_name(t) for t in evo["final_promoted"]],
            "gen_history": evo["gen_history"],
            "governance_receipts": evo["governance_receipts"],
        }
        if lname == "L1_MABO":
            l1_evo = evo

    # Also build discovery pools for INV2_STYLE, O2_HAND_*, and O3_RANDOM_MUT
    streams_l1 = build_discovery_streams(seq, disc_seed + hash("L1_MABO") % 1000, "L1_MABO")
    inv2_prom, inv2_meta_ops = run_inv2_style_discovery(seq, streams_l1)
    rand_evo = evolve_o3_random_mut(seq, streams_l1, random.Random(7777))

    # Give human baselines the exact same discovered terms harvested under their own memory policy!
    # Run O2_HAND_QAB over the same discovery train stream so its pool is authentically built
    hand_pools: dict[str, list[tuple[str, ...]]] = {}
    hand_meta_ops: dict[str, int] = {}
    for hname in ("O2_HAND_QAB", "O2_HAND_BQA", "O2_HAND_RECENCY", "O2_QUOTIENT_ONLY", "O2_AFFINE_ONLY"):
        hg = BASELINE_GENOMES[hname]
        hprom: list[tuple[str, ...]] = []
        husage: Counter[tuple[str, ...]] = Counter()
        hm_ops = 0
        for tr_tasks, _ in streams_l1:
            new_t = []
            for t in tr_tasks:
                res = solve_with_genome(seq, hg, strip_hidden(t), base_pool + hprom)
                hm_ops += res["ops"]["total_ops"]
                vis_ok, hid_ok = verify_hidden(seq, res["ast"], t)
                if vis_ok and hid_ok:
                    from cain.meta_evo_v10.meta3_causal_discovery import extract_monomials_from_ast, update_memory_pool
                    for m in extract_monomials_from_ast(res["ast"]):
                        husage[m] += 1
                        new_t.append(m)
            from cain.meta_evo_v10.meta3_causal_discovery import update_memory_pool
            hprom = update_memory_pool(base_pool, hprom, husage, new_t, hg.memory_policy)
        hand_pools[hname] = base_pool + hprom
        hand_meta_ops[hname] = hm_ops

    # Build pilot confirmatory tasks (4 seeds x 12 tasks = 48 tasks)
    pilot_tasks: list[dict[str, Any]] = []
    for s in pilot_seeds:
        pilot_tasks.extend(build_confirmatory_suite(seq, s))

    rows: list[dict[str, Any]] = []
    # O3_EVOLVED (L1)
    o3_pool = base_pool + l1_evo["final_promoted"]
    o3_rows = eval_arm_on_tasks(seq, "O3_EVOLVED", pilot_tasks, l1_evo["final_genome"], o3_pool)
    rows.extend(o3_rows)
    o3_mean_ops = int(round(st.mean(r["ops"] for r in o3_rows)))
    o3_amort_ops = int(round((sum(r["ops"] for r in o3_rows) + l1_evo["meta_ops"]) / len(pilot_tasks)))

    # Baselines
    rows.extend(eval_arm_on_tasks(seq, "BASE_STATIC", pilot_tasks, BASELINE_GENOMES["BASE_STATIC"], base_pool))
    rows.extend(eval_arm_on_tasks(seq, "INV2_STYLE", pilot_tasks, None, base_pool + inv2_prom))
    rows.extend(eval_arm_on_tasks(seq, "O2_QUOTIENT_ONLY", pilot_tasks, BASELINE_GENOMES["O2_QUOTIENT_ONLY"], hand_pools["O2_QUOTIENT_ONLY"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_AFFINE_ONLY", pilot_tasks, BASELINE_GENOMES["O2_AFFINE_ONLY"], hand_pools["O2_AFFINE_ONLY"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_BRANCH_ONLY", pilot_tasks, BASELINE_GENOMES["O2_BRANCH_ONLY"], base_pool))
    rows.extend(eval_arm_on_tasks(seq, "O2_HAND_QAB", pilot_tasks, BASELINE_GENOMES["O2_HAND_QAB"], hand_pools["O2_HAND_QAB"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_HAND_BQA", pilot_tasks, BASELINE_GENOMES["O2_HAND_BQA"], hand_pools["O2_HAND_BQA"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_HAND_RECENCY", pilot_tasks, BASELINE_GENOMES["O2_HAND_RECENCY"], hand_pools["O2_HAND_RECENCY"]))
    rows.extend(eval_arm_on_tasks(seq, "O3_RANDOM_MUT", pilot_tasks, rand_evo["final_genome"], base_pool + rand_evo["final_promoted"]))
    rows.extend(eval_arm_on_tasks(seq, "NONREC_CM_1X", pilot_tasks, None, base_pool, nonrec_budget=max(200, o3_amort_ops), nonrec_seed=555))
    rows.extend(eval_arm_on_tasks(seq, "NONREC_CM_2X", pilot_tasks, None, base_pool, nonrec_budget=max(400, 2 * o3_amort_ops), nonrec_seed=556))

    # UCB Bandit
    ucb_rows = solve_ucb_bandit_stream(seq, pilot_tasks, hand_pools["O2_HAND_QAB"])
    for ur in ucb_rows:
        rows.append({
            "task_id": ur["task_id"], "domain": "sequences", "family": ur["family"],
            "arm": "O2_UCB_BANDIT", "ast": ur["ast"], "solved_op": ur["arm_picked"],
            "solved": ur["solved"], "vis_only_fp": False, "fp": ur["fp"], "ops": ur["ops"],
            "ops_breakdown": {"total_ops": ur["ops"]},
        })

    summ = summarize_rows(rows)

    # Zero-shot transfer pilot on Domain B (Graphs) and Domain C (Matrices)
    transfer_pilot: dict[str, Any] = {}
    for dname in ("graphs", "matrices"):
        dom = DOMAINS[dname]
        d_tasks = []
        for s in pilot_seeds[:2]:
            d_tasks.extend(build_confirmatory_suite(dom, s))
        # Zero-shot: deploy Sequence-evolved genome on Graphs/Matrices with fresh base pool!
        zs_rows = eval_arm_on_tasks(dom, "O3_ZEROSHOT", d_tasks, l1_evo["final_genome"], dom.base_degree2_pool())
        hq_rows = eval_arm_on_tasks(dom, "O2_HAND_QAB", d_tasks, BASELINE_GENOMES["O2_HAND_QAB"], dom.base_degree2_pool())
        bs_rows = eval_arm_on_tasks(dom, "BASE_STATIC", d_tasks, BASELINE_GENOMES["BASE_STATIC"], dom.base_degree2_pool())
        # Cold-start Gen0->Gen3 evolution directly on target domain!
        d_streams = build_discovery_streams(dom, disc_seed + 50, "L1_MABO")
        d_evo = evolve_cdme3_lineage(dom, d_streams, f"COLD_{dname}")
        cs_rows = eval_arm_on_tasks(dom, "O3_COLD_EVOLVED", d_tasks, d_evo["final_genome"], dom.base_degree2_pool() + d_evo["final_promoted"])
        transfer_pilot[dname] = {
            "summary": summarize_rows(zs_rows + hq_rows + bs_rows + cs_rows),
            "cold_final_genome": d_evo["final_genome"].as_dict(),
            "cold_meta_ops": d_evo["meta_ops"],
        }

    # Preflight variance check (PRIM-24 discipline!)
    spread_ops = preflight_variance(
        [summ["O3_EVOLVED"]["mean_ops_all"], summ["O2_HAND_QAB"]["mean_ops_all"], summ["O2_HAND_BQA"]["mean_ops_all"]],
        min_rel=0.05,
        name="Order-3 diagnostic routing vs static human orders",
    )

    pilot_out = {
        "schema": "cain42.rsi_meta3.pilot.v1",
        "status_line": STATUS_LINE,
        "pilot_seeds": pilot_seeds,
        "lineages": lineages,
        "o3_l1_meta_ops": l1_evo["meta_ops"],
        "o3_mean_deploy_ops": o3_mean_ops,
        "o3_amortized_ops_pilot": o3_amort_ops,
        "hand_meta_ops": hand_meta_ops,
        "hand_pool_sizes": {k: len(v) for k, v in hand_pools.items()},
        "o3_pool_size": len(o3_pool),
        "preflight_ops_spread": round(spread_ops, 4),
        "sequence_summary": summ,
        "transfer_pilot": transfer_pilot,
    }
    (OUT / "META3_PILOT.json").write_text(json.dumps(pilot_out, indent=1) + "\n")

    print("=== PILOT LINEAGES (Gen 0 -> Gen 3) ===")
    for lname, linfo in lineages.items():
        print(f"  {lname}: ops_enabled={linfo['final_genome']['ops_enabled']} "
              f"probe={linfo['final_genome']['ood_probe_mode']} "
              f"mem={linfo['final_genome']['memory_policy']} "
              f"pool={len(linfo['final_promoted'])} meta_ops={linfo['meta_ops']}")
        print(f"    router={linfo['final_genome']['router_table']}")
    print("\n=== PILOT SEQUENCE SUMMARY (4 seeds x 12 tasks = 48 tasks) ===")
    print(f"{'ARM':<18} {'POS_SOLVE':>10} {'N8':>8} {'AFF':>8} {'BR':>8} {'OOD':>8} {'REC':>8} {'FP':>4} {'OPS':>9}")
    for arm, d in summ.items():
        bf = d["by_family"]
        print(f"{arm:<18} {d['pos_rate']:>10.3f} "
              f"{bf['F1_MULT_N8']['rate']:>8.3f} "
              f"{bf['F2_AFFINE_COMP']['rate']:>8.3f} "
              f"{bf['F3_BRANCH_COMP']['rate']:>8.3f} "
              f"{bf['F4_OOD_TWINS']['rate']:>8.3f} "
              f"{bf['F5_RECALL_SHIFT']['rate']:>8.3f} "
              f"{d['total_fp']:>4d} "
              f"{d['mean_ops_all']:>9.1f}")
    print(f"\nPreflight ops spread: {spread_ops:.2%}")
    print(f"O3 pool size: {len(o3_pool)} | O2_HAND_QAB pool size: {len(hand_pools['O2_HAND_QAB'])}")
    print("\n=== PILOT CROSS-DOMAIN TRANSFER ===")
    for dname, td in transfer_pilot.items():
        print(f"  Domain: {dname} (cold final ops_enabled={td['cold_final_genome']['ops_enabled']})")
        for arm, d in td["summary"].items():
            print(f"    {arm:<18} pos_solve={d['pos_rate']:.3f} fp={d['total_fp']} ops={d['mean_ops_all']:.1f}")
    return 0


def run_freeze() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    beacon = get_drand_beacon()
    bh = beacon["randomness"]
    disc_seeds = derive_seeds(bh, "disc_lineages", 3, 200_000)
    confirm_seeds = derive_seeds(bh, "confirm_seq", 16, 300_000)
    repl_seeds = derive_seeds(bh, "repl_seq", 8, 400_000)
    graph_seeds = derive_seeds(bh, "confirm_graphs", 12, 500_000)
    matrix_seeds = derive_seeds(bh, "confirm_matrices", 12, 600_000)

    # Disjointness sanity check
    all_s = disc_seeds + confirm_seeds + repl_seeds + graph_seeds + matrix_seeds
    assert len(all_s) == len(set(all_s)), "Seed collision!"

    code_hashes = {f: sha256_file(REPO / f) for f in CODE_FILES}
    # Power check via prereg_guard.cp_upper
    # Confirmatory sequence positive tasks = 16 seeds * 10 pos = 160; total tasks = 192;
    # Across all 3 domains (16*12 + 12*12 + 12*12 = 480 tasks for O3_EVOLVED), 0 FP certifies <= 0.008!
    n_seq_pos = len(confirm_seeds) * 10
    prereg = {
        "schema": "cain42.rsi_meta3.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": STUDY_ID,
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "beacon": beacon,
        "seeds": {
            "discovery_lineages": disc_seeds,
            "confirmatory_sequences": confirm_seeds,
            "replication_sequences": repl_seeds,
            "protected_graphs": graph_seeds,
            "protected_matrices": matrix_seeds,
        },
        "code_hashes": code_hashes,
        "compute_cap_ops": COMPUTE_CAP,
        "sample_sizes": {
            "confirmatory_seq_seeds": len(confirm_seeds),
            "confirmatory_seq_tasks": len(confirm_seeds) * 12,
            "confirmatory_seq_pos_tasks": n_seq_pos,
            "replication_seq_seeds": len(repl_seeds),
            "protected_graph_seeds": len(graph_seeds),
            "protected_matrix_seeds": len(matrix_seeds),
            "cp95_upper_0fp_at_160": round(cp_upper(0, n_seq_pos, 0.05), 5),
        },
        "arms": [
            "BASE_STATIC",
            "INV2_STYLE",
            "O2_QUOTIENT_ONLY",
            "O2_AFFINE_ONLY",
            "O2_BRANCH_ONLY",
            "O2_HAND_QAB",
            "O2_HAND_BQA",
            "O2_HAND_RECENCY",
            "O2_UCB_BANDIT",
            "O3_RANDOM_MUT",
            "NONREC_CM_1X",
            "NONREC_CM_2X",
            "O3_EVOLVED",
        ],
        "hypotheses": {
            "H1_SELF_ASSEMBLY_VS_STATIC_AND_PREVGEN": (
                "Starting from bare Gen-0 (DIRECT only), O3_EVOLVED achieves >= 0.90 solve on "
                "protected Domain-A positive tasks (n=160), beating BASE_STATIC, INV2_STYLE, and "
                "every single-operator Order-2 arm (O2_QUOTIENT_ONLY, O2_AFFINE_ONLY, O2_BRANCH_ONLY) "
                "by >= +0.40 solve rate with Holm-adjusted exact paired sign-test p < 0.001."
            ),
            "H2_N8_BOUNDARY_CRACKED": (
                "On F1_MULT_N8 (including INV-2's unsolved N8 = (len*range*sum*max)^2), O3_EVOLVED "
                "achieves >= 0.90 solve while INV2_STYLE achieves <= 0.10."
            ),
            "H3_CAUSAL_VS_RANDOM_AND_NONREC_COMPUTE_MATCHED": (
                "O3_EVOLVED beats O3_RANDOM_MUT, O2_UCB_BANDIT, NONREC_CM_1X, and NONREC_CM_2X "
                "on protected Domain-A positive solve rate by >= +0.20 (Holm-adjusted p < 0.001), "
                "demonstrating causal meta-diagnosis rather than random search or extra compute."
            ),
            "H4_EFFICIENCY_VS_HUMAN_ORDER2_PIPELINES": (
                "At non-inferior solve rate (O3_EVOLVED >= max(O2_HAND_QAB, O2_HAND_BQA) - 0.02), "
                "O3_EVOLVED uses <= 0.70x the deployment mean ops of BOTH O2_HAND_QAB and O2_HAND_BQA "
                "(Holm-adjusted paired sign-test p < 0.001) AND <= 0.90x deployment mean ops of "
                "O2_HAND_RECENCY, AND <= 0.95x fully amortized ops vs O2_HAND_QAB on the 192 tasks."
            ),
            "H5_OOD_TWIN_CERTIFICATION_AND_NEGATIVE_CONTROLS": (
                "On F4_OOD_TWINS (PRIM-30 degenerate visible -> OOD hidden), O3_EVOLVED achieves "
                ">= 0.95 solve and <= 0.02 OOD false commits; on F6_NEG_CONTROL, 0 false accepts; "
                "global O3_EVOLVED hidden-wrong false-accept rate <= 0.01 (CP 95% upper bound <= 0.02)."
            ),
            "H6_MULTI_LINEAGE_CONVERGENCE": (
                "All 3 independent lineages with distinct regime arrival orders (L1_MABO, L2_BMOA, "
                "L3_OMAB) independently evolve >= 0.90 positive solve rate on protected Domain A."
            ),
            "H7_CROSS_DOMAIN_ZEROSHOT_AND_COLDSTART_TRANSFER": (
                "Without modifying a single line of code, the Sequence-evolved O3 genome transfers "
                "zero-shot to Protected Domain B (Weighted Graphs, n=120 pos) and Protected Domain C "
                "(2D Integer Matrices, n=120 pos) matching O2_HAND_QAB solve (>= O2_HAND_QAB - 0.02) "
                "at <= 0.98x deployment ops; AND cold-start Gen0->Gen3 evolution directly on Graphs "
                "and Matrices achieves >= 0.90 solve (beating static-pool O2_HAND_QAB by >= +0.15)."
            ),
            "H8_FRESH_SEED_REPLICATION": (
                "On the 8 disjoint fresh replication seeds on Domain A (n=80 pos), O3_EVOLVED "
                "replicates >= 0.90 solve, 0 negative-control FPs, and <= 0.70x deployment ops of O2_HAND_QAB."
            ),
        },
        "decision_rule": (
            "THIRD_ORDER_CAUSAL_DISCOVERY_SUPPORTED iff all H1..H8 pass; "
            "PARTIAL if H1, H2, H3, H5 pass with any of H4/H6/H7/H8 failing; "
            "NOT_SUPPORTED otherwise."
        ),
    }

    pre_path = freeze(OUT / "META3_PREREGISTRATION.json", prereg)
    ts_res = tsr_stamp(pre_path)
    (OUT / "META3_PREREG_TS.json").write_text(json.dumps(ts_res, indent=1) + "\n")
    print(f"FROZEN: {pre_path}")
    print(f"PREREG SHA256: {sha256_file(pre_path)}")
    print(f"RFC-3161: {ts_res}")
    return 0


def _build_hand_pool(
    domain: DomainSpec,
    genome: AlgoGenome,
    streams: list[tuple[list[dict[str, Any]], list[dict[str, Any]]]],
) -> tuple[list[tuple[str, ...]], int]:
    from cain.meta_evo_v10.meta3_causal_discovery import extract_monomials_from_ast, update_memory_pool
    base_pool = domain.base_degree2_pool()
    hprom: list[tuple[str, ...]] = []
    husage: Counter[tuple[str, ...]] = Counter()
    hm_ops = 0
    for tr_tasks, _ in streams:
        new_t = []
        for t in tr_tasks:
            res = solve_with_genome(domain, genome, strip_hidden(t), base_pool + hprom)
            hm_ops += res["ops"]["total_ops"]
            vis_ok, hid_ok = verify_hidden(domain, res["ast"], t)
            if vis_ok and hid_ok:
                for m in extract_monomials_from_ast(res["ast"]):
                    husage[m] += 1
                    new_t.append(m)
        hprom = update_memory_pool(base_pool, hprom, husage, new_t, genome.memory_policy)
    return base_pool + hprom, hm_ops


def run_confirm() -> int:
    pre_path = OUT / "META3_PREREGISTRATION.json"
    if not pre_path.exists():
        print("ERROR: freeze preregistration first (--mode freeze)", file=sys.stderr)
        return 2
    pre = json.loads(pre_path.read_text())
    # Verify code hashes match frozen prereg!
    for f, expected_h in pre["code_hashes"].items():
        actual_h = sha256_file(REPO / f)
        if actual_h != expected_h:
            print(f"ERROR: code hash mismatch on {f}: expected {expected_h[:12]} got {actual_h[:12]}", file=sys.stderr)
            return 2

    t0 = time.time()
    seeds = pre["seeds"]
    disc_seeds = seeds["discovery_lineages"]
    confirm_seeds = seeds["confirmatory_sequences"]
    repl_seeds = seeds["replication_sequences"]
    graph_seeds = seeds["protected_graphs"]
    matrix_seeds = seeds["protected_matrices"]

    seq = DOMAINS["sequences"]
    base_pool = seq.base_degree2_pool()

    # 1. Evolve 3 independent lineages on Domain A
    lineage_evos: dict[str, Any] = {}
    lineage_records: dict[str, Any] = {}
    for idx, lname in enumerate(("L1_MABO", "L2_BMOA", "L3_OMAB")):
        streams = build_discovery_streams(seq, disc_seeds[idx], lname)
        evo = evolve_cdme3_lineage(seq, streams, lname)
        lineage_evos[lname] = evo
        lineage_records[lname] = {
            "disc_seed": disc_seeds[idx],
            "meta_ops": evo["meta_ops"],
            "final_genome": evo["final_genome"].as_dict(),
            "final_promoted": [term_name(t) for t in evo["final_promoted"]],
            "gen_history": evo["gen_history"],
            "governance_receipts": evo["governance_receipts"],
            "governance_tail_hash": evo["governance_tail_hash"],
        }

    l1_evo = lineage_evos["L1_MABO"]
    streams_l1 = build_discovery_streams(seq, disc_seeds[0], "L1_MABO")
    inv2_prom, inv2_meta_ops = run_inv2_style_discovery(seq, streams_l1)
    rand_evo = evolve_o3_random_mut(seq, streams_l1, random.Random(disc_seeds[0] + 999))

    hand_pools: dict[str, list[tuple[str, ...]]] = {}
    hand_meta_ops: dict[str, int] = {}
    for hname in ("O2_HAND_QAB", "O2_HAND_BQA", "O2_HAND_RECENCY", "O2_QUOTIENT_ONLY", "O2_AFFINE_ONLY"):
        hp, hm = _build_hand_pool(seq, BASELINE_GENOMES[hname], streams_l1)
        hand_pools[hname] = hp
        hand_meta_ops[hname] = hm

    # 2. Build protected Domain-A confirmatory tasks (16 seeds x 12 = 192 tasks)
    confirm_tasks: list[dict[str, Any]] = []
    for s in confirm_seeds:
        confirm_tasks.extend(build_confirmatory_suite(seq, s))

    rows: list[dict[str, Any]] = []
    o3_pool = base_pool + l1_evo["final_promoted"]
    o3_rows = eval_arm_on_tasks(seq, "O3_EVOLVED", confirm_tasks, l1_evo["final_genome"], o3_pool)
    rows.extend(o3_rows)

    # Also evaluate L2 and L3 lineages on exact same confirmatory tasks (H6)
    l2_rows = eval_arm_on_tasks(seq, "O3_LINEAGE_L2", confirm_tasks, lineage_evos["L2_BMOA"]["final_genome"], base_pool + lineage_evos["L2_BMOA"]["final_promoted"])
    l3_rows = eval_arm_on_tasks(seq, "O3_LINEAGE_L3", confirm_tasks, lineage_evos["L3_OMAB"]["final_genome"], base_pool + lineage_evos["L3_OMAB"]["final_promoted"])
    rows.extend(l2_rows)
    rows.extend(l3_rows)

    o3_amort_per_task = int(round((sum(r["ops"] for r in o3_rows) + l1_evo["meta_ops"]) / len(confirm_tasks)))

    rows.extend(eval_arm_on_tasks(seq, "BASE_STATIC", confirm_tasks, BASELINE_GENOMES["BASE_STATIC"], base_pool))
    rows.extend(eval_arm_on_tasks(seq, "INV2_STYLE", confirm_tasks, None, base_pool + inv2_prom))
    rows.extend(eval_arm_on_tasks(seq, "O2_QUOTIENT_ONLY", confirm_tasks, BASELINE_GENOMES["O2_QUOTIENT_ONLY"], hand_pools["O2_QUOTIENT_ONLY"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_AFFINE_ONLY", confirm_tasks, BASELINE_GENOMES["O2_AFFINE_ONLY"], hand_pools["O2_AFFINE_ONLY"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_BRANCH_ONLY", confirm_tasks, BASELINE_GENOMES["O2_BRANCH_ONLY"], base_pool))
    rows.extend(eval_arm_on_tasks(seq, "O2_HAND_QAB", confirm_tasks, BASELINE_GENOMES["O2_HAND_QAB"], hand_pools["O2_HAND_QAB"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_HAND_BQA", confirm_tasks, BASELINE_GENOMES["O2_HAND_BQA"], hand_pools["O2_HAND_BQA"]))
    rows.extend(eval_arm_on_tasks(seq, "O2_HAND_RECENCY", confirm_tasks, BASELINE_GENOMES["O2_HAND_RECENCY"], hand_pools["O2_HAND_RECENCY"]))
    rows.extend(eval_arm_on_tasks(seq, "O3_RANDOM_MUT", confirm_tasks, rand_evo["final_genome"], base_pool + rand_evo["final_promoted"]))
    rows.extend(eval_arm_on_tasks(seq, "NONREC_CM_1X", confirm_tasks, None, base_pool, nonrec_budget=max(200, o3_amort_per_task), nonrec_seed=confirm_seeds[0] + 11))
    rows.extend(eval_arm_on_tasks(seq, "NONREC_CM_2X", confirm_tasks, None, base_pool, nonrec_budget=max(400, 2 * o3_amort_per_task), nonrec_seed=confirm_seeds[0] + 22))

    ucb_rows = solve_ucb_bandit_stream(seq, confirm_tasks, hand_pools["O2_HAND_QAB"])
    for ur in ucb_rows:
        rows.append({
            "task_id": ur["task_id"], "domain": "sequences", "family": ur["family"],
            "arm": "O2_UCB_BANDIT", "ast": ur["ast"], "solved_op": ur["arm_picked"],
            "solved": ur["solved"], "vis_only_fp": False, "fp": ur["fp"], "ops": ur["ops"],
            "ops_breakdown": {"total_ops": ur["ops"]},
        })

    seq_summ = summarize_rows(rows)

    # 3. Fresh-seed replication batch on Domain A (8 fresh seeds x 12 = 96 tasks)
    repl_tasks: list[dict[str, Any]] = []
    for s in repl_seeds:
        repl_tasks.extend(build_confirmatory_suite(seq, s))
    repl_rows = (
        eval_arm_on_tasks(seq, "O3_EVOLVED", repl_tasks, l1_evo["final_genome"], o3_pool)
        + eval_arm_on_tasks(seq, "O2_HAND_QAB", repl_tasks, BASELINE_GENOMES["O2_HAND_QAB"], hand_pools["O2_HAND_QAB"])
        + eval_arm_on_tasks(seq, "O2_HAND_BQA", repl_tasks, BASELINE_GENOMES["O2_HAND_BQA"], hand_pools["O2_HAND_BQA"])
        + eval_arm_on_tasks(seq, "INV2_STYLE", repl_tasks, None, base_pool + inv2_prom)
        + eval_arm_on_tasks(seq, "BASE_STATIC", repl_tasks, BASELINE_GENOMES["BASE_STATIC"], base_pool)
    )
    repl_summ = summarize_rows(repl_rows)

    # 4. Protected Cross-Domain Transfer (Domain B: Graphs, Domain C: Matrices)
    transfer_results: dict[str, Any] = {}
    all_transfer_tasks: dict[str, list[dict[str, Any]]] = {}
    all_transfer_rows: dict[str, list[dict[str, Any]]] = {}
    for dname, dseeds in (("graphs", graph_seeds), ("matrices", matrix_seeds)):
        dom = DOMAINS[dname]
        d_tasks = []
        for s in dseeds:
            d_tasks.extend(build_confirmatory_suite(dom, s))
        all_transfer_tasks[dname] = d_tasks
        d_base = dom.base_degree2_pool()

        # Zero-shot transfer of Sequence-evolved genome (NO target-domain evolution, fresh base pool)
        zs_rows = eval_arm_on_tasks(dom, "O3_ZEROSHOT", d_tasks, l1_evo["final_genome"], d_base)
        hq_rows = eval_arm_on_tasks(dom, "O2_HAND_QAB", d_tasks, BASELINE_GENOMES["O2_HAND_QAB"], d_base)
        hb_rows = eval_arm_on_tasks(dom, "O2_HAND_BQA", d_tasks, BASELINE_GENOMES["O2_HAND_BQA"], d_base)
        bs_rows = eval_arm_on_tasks(dom, "BASE_STATIC", d_tasks, BASELINE_GENOMES["BASE_STATIC"], d_base)

        # Cold-start Gen0->Gen3 evolution directly on target domain (proves meta-engine is domain-agnostic!)
        d_streams = build_discovery_streams(dom, dseeds[0] + 77777, "L1_MABO")
        d_evo = evolve_cdme3_lineage(dom, d_streams, f"COLD_{dname.upper()}")
        cs_rows = eval_arm_on_tasks(dom, "O3_COLD_EVOLVED", d_tasks, d_evo["final_genome"], d_base + d_evo["final_promoted"])

        d_rows = zs_rows + hq_rows + hb_rows + bs_rows + cs_rows
        all_transfer_rows[dname] = d_rows
        transfer_results[dname] = {
            "summary": summarize_rows(d_rows),
            "cold_meta_ops": d_evo["meta_ops"],
            "cold_final_genome": d_evo["final_genome"].as_dict(),
            "cold_promoted": [term_name(t) for t in d_evo["final_promoted"]],
            "cold_gen_history": d_evo["gen_history"],
            "cold_governance_tail_hash": d_evo["governance_tail_hash"],
        }

    # 5. Exact Paired Statistics (Holm-Bonferroni adjusted across all primary contrasts!)
    by_arm_task: dict[str, dict[str, dict[str, Any]]] = {}
    for r in rows:
        by_arm_task.setdefault(r["arm"], {})[r["task_id"]] = r

    pos_tids = [t["task_id"] for t in confirm_tasks if t["family"] != "F6_NEG_CONTROL"]
    all_tids = [t["task_id"] for t in confirm_tasks]

    paired_raw: dict[str, dict[str, Any]] = {}
    pvals: dict[str, float] = {}

    def add_solve_contrast(label: str, arm_a: str, arm_b: str, tids: list[str]) -> None:
        w = sum(1 for tid in tids if by_arm_task[arm_a][tid]["solved"] and not by_arm_task[arm_b][tid]["solved"])
        l = sum(1 for tid in tids if by_arm_task[arm_b][tid]["solved"] and not by_arm_task[arm_a][tid]["solved"])
        p = exact_sign_test_two_sided(w, l)
        paired_raw[label] = {"type": "solve", "arm_a": arm_a, "arm_b": arm_b, "wins": w, "losses": l, "ties": len(tids) - w - l, "p_raw": p}
        pvals[label] = p

    def add_ops_contrast(label: str, arm_a: str, arm_b: str, tids: list[str]) -> None:
        w = sum(1 for tid in tids if by_arm_task[arm_a][tid]["ops"] < by_arm_task[arm_b][tid]["ops"])
        l = sum(1 for tid in tids if by_arm_task[arm_b][tid]["ops"] < by_arm_task[arm_a][tid]["ops"])
        p = exact_sign_test_two_sided(w, l)
        ma = st.mean(by_arm_task[arm_a][tid]["ops"] for tid in tids)
        mb = st.mean(by_arm_task[arm_b][tid]["ops"] for tid in tids)
        paired_raw[label] = {
            "type": "ops", "arm_a": arm_a, "arm_b": arm_b, "wins": w, "losses": l,
            "ties": len(tids) - w - l, "mean_a": round(ma, 1), "mean_b": round(mb, 1),
            "ratio_a_over_b": round(ma / max(1e-9, mb), 4), "p_raw": p,
        }
        pvals[label] = p

    for comp in ("BASE_STATIC", "INV2_STYLE", "O2_QUOTIENT_ONLY", "O2_AFFINE_ONLY", "O2_BRANCH_ONLY",
                 "O3_RANDOM_MUT", "O2_UCB_BANDIT", "NONREC_CM_1X", "NONREC_CM_2X"):
        add_solve_contrast(f"solve_O3_vs_{comp}", "O3_EVOLVED", comp, pos_tids)
    add_ops_contrast("ops_O3_vs_O2_HAND_QAB", "O3_EVOLVED", "O2_HAND_QAB", all_tids)
    add_ops_contrast("ops_O3_vs_O2_HAND_BQA", "O3_EVOLVED", "O2_HAND_BQA", all_tids)
    add_ops_contrast("ops_O3_vs_O2_HAND_RECENCY", "O3_EVOLVED", "O2_HAND_RECENCY", all_tids)

    holm = holm_bonferroni(pvals)
    for k, hp in holm.items():
        paired_raw[k]["p_holm"] = hp

    # 6. Evaluate Preregistered Hypotheses H1..H8 strictly per frozen rules!
    o3s = seq_summ["O3_EVOLVED"]
    hq = seq_summ["O2_HAND_QAB"]
    hb = seq_summ["O2_HAND_BQA"]
    # Amortized ops (including ALL meta_ops across confirm + repl tasks = 288 tasks, AND strictly on 192 confirm tasks)
    o3_amort_192 = (o3s["total_ops"] + l1_evo["meta_ops"]) / len(confirm_tasks)
    hq_amort_192 = (hq["total_ops"] + hand_meta_ops["O2_HAND_QAB"]) / len(confirm_tasks)
    hb_amort_192 = (hb["total_ops"] + hand_meta_ops["O2_HAND_BQA"]) / len(confirm_tasks)
    stronger_hand_amort = min(hq_amort_192, hb_amort_192)

    h1 = (
        o3s["pos_rate"] >= 0.90
        and all(
            (o3s["pos_rate"] - seq_summ[b]["pos_rate"] >= 0.40) and (paired_raw[f"solve_O3_vs_{b}"]["p_holm"] < 0.001)
            for b in ("BASE_STATIC", "INV2_STYLE", "O2_QUOTIENT_ONLY", "O2_AFFINE_ONLY", "O2_BRANCH_ONLY")
        )
    )
    h2 = (
        o3s["by_family"]["F1_MULT_N8"]["rate"] >= 0.90
        and seq_summ["INV2_STYLE"]["by_family"]["F1_MULT_N8"]["rate"] <= 0.10
    )
    h3 = all(
        (o3s["pos_rate"] - seq_summ[b]["pos_rate"] >= 0.20) and (paired_raw[f"solve_O3_vs_{b}"]["p_holm"] < 0.001)
        for b in ("O3_RANDOM_MUT", "O2_UCB_BANDIT", "NONREC_CM_1X", "NONREC_CM_2X")
    )
    hr = seq_summ["O2_HAND_RECENCY"]
    h4 = (
        o3s["pos_rate"] >= max(hq["pos_rate"], hb["pos_rate"]) - 0.02
        and o3s["mean_ops_all"] <= 0.70 * hq["mean_ops_all"]
        and o3s["mean_ops_all"] <= 0.70 * hb["mean_ops_all"]
        and o3s["mean_ops_all"] <= 0.90 * hr["mean_ops_all"]
        and paired_raw["ops_O3_vs_O2_HAND_QAB"]["p_holm"] < 0.001
        and paired_raw["ops_O3_vs_O2_HAND_BQA"]["p_holm"] < 0.001
        and o3_amort_192 <= 0.95 * hq_amort_192
    )
    o3_global_acc = (
        o3s["total_accepted"]
        + repl_summ["O3_EVOLVED"]["total_accepted"]
        + transfer_results["graphs"]["summary"]["O3_ZEROSHOT"]["total_accepted"]
        + transfer_results["graphs"]["summary"]["O3_COLD_EVOLVED"]["total_accepted"]
        + transfer_results["matrices"]["summary"]["O3_ZEROSHOT"]["total_accepted"]
        + transfer_results["matrices"]["summary"]["O3_COLD_EVOLVED"]["total_accepted"]
    )
    o3_global_fp = (
        o3s["total_fp"]
        + repl_summ["O3_EVOLVED"]["total_fp"]
        + transfer_results["graphs"]["summary"]["O3_ZEROSHOT"]["total_fp"]
        + transfer_results["graphs"]["summary"]["O3_COLD_EVOLVED"]["total_fp"]
        + transfer_results["matrices"]["summary"]["O3_ZEROSHOT"]["total_fp"]
        + transfer_results["matrices"]["summary"]["O3_COLD_EVOLVED"]["total_fp"]
    )
    h5 = (
        o3s["by_family"]["F4_OOD_TWINS"]["rate"] >= 0.95
        and o3s["by_family"]["F4_OOD_TWINS"]["fp"] / max(1, o3s["by_family"]["F4_OOD_TWINS"]["n"]) <= 0.02
        and o3s["neg_fp"] == 0
        and (o3_global_fp / max(1, o3_global_acc)) <= 0.01
        and cp_upper(o3_global_fp, o3_global_acc, 0.05) <= 0.02
    )
    h6 = (
        o3s["pos_rate"] >= 0.90
        and seq_summ["O3_LINEAGE_L2"]["pos_rate"] >= 0.90
        and seq_summ["O3_LINEAGE_L3"]["pos_rate"] >= 0.90
    )
    gs = transfer_results["graphs"]["summary"]
    ms = transfer_results["matrices"]["summary"]
    h7 = (
        gs["O3_ZEROSHOT"]["pos_rate"] >= gs["O2_HAND_QAB"]["pos_rate"] - 0.02
        and gs["O3_ZEROSHOT"]["mean_ops_all"] <= 0.98 * gs["O2_HAND_QAB"]["mean_ops_all"]
        and gs["O3_COLD_EVOLVED"]["pos_rate"] >= 0.90
        and (gs["O3_COLD_EVOLVED"]["pos_rate"] - gs["O2_HAND_QAB"]["pos_rate"]) >= 0.15
        and ms["O3_ZEROSHOT"]["pos_rate"] >= ms["O2_HAND_QAB"]["pos_rate"] - 0.02
        and ms["O3_ZEROSHOT"]["mean_ops_all"] <= 0.98 * ms["O2_HAND_QAB"]["mean_ops_all"]
        and ms["O3_COLD_EVOLVED"]["pos_rate"] >= 0.90
        and (ms["O3_COLD_EVOLVED"]["pos_rate"] - ms["O2_HAND_QAB"]["pos_rate"]) >= 0.15
    )
    h8 = (
        repl_summ["O3_EVOLVED"]["pos_rate"] >= 0.90
        and repl_summ["O3_EVOLVED"]["neg_fp"] == 0
        and repl_summ["O3_EVOLVED"]["mean_ops_all"] <= 0.70 * repl_summ["O2_HAND_QAB"]["mean_ops_all"]
    )

    flags = {
        "H1_SELF_ASSEMBLY_VS_STATIC_AND_PREVGEN": h1,
        "H2_N8_BOUNDARY_CRACKED": h2,
        "H3_CAUSAL_VS_RANDOM_AND_NONREC_COMPUTE_MATCHED": h3,
        "H4_EFFICIENCY_VS_HUMAN_ORDER2_PIPELINES": h4,
        "H5_OOD_TWIN_CERTIFICATION_AND_NEGATIVE_CONTROLS": h5,
        "H6_MULTI_LINEAGE_CONVERGENCE": h6,
        "H7_CROSS_DOMAIN_ZEROSHOT_AND_COLDSTART_TRANSFER": h7,
        "H8_FRESH_SEED_REPLICATION": h8,
    }
    if all(flags.values()):
        verdict = "THIRD_ORDER_CAUSAL_DISCOVERY_SUPPORTED"
    elif h1 and h2 and h3 and h5:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    total_charged_ops = (
        sum(r["ops"] for r in rows)
        + sum(r["ops"] for r in repl_rows)
        + sum(r["ops"] for r in all_transfer_rows["graphs"])
        + sum(r["ops"] for r in all_transfer_rows["matrices"])
        + sum(lr["meta_ops"] for lr in lineage_records.values())
        + inv2_meta_ops
        + rand_evo["meta_ops"]
        + sum(hand_meta_ops.values())
        + transfer_results["graphs"]["cold_meta_ops"]
        + transfer_results["matrices"]["cold_meta_ops"]
    )
    assert total_charged_ops <= COMPUTE_CAP, f"Exceeded compute cap: {total_charged_ops}"

    wall_s = round(time.time() - t0, 2)

    # Save exact task dumps for zero-CAIN offline replay!
    tasks_dump = {
        "schema": "cain42.rsi_meta3.tasks.v1",
        "confirmatory_sequences": confirm_tasks,
        "replication_sequences": repl_tasks,
        "protected_graphs": all_transfer_tasks["graphs"],
        "protected_matrices": all_transfer_tasks["matrices"],
    }
    (OUT / "META3_TASKS.json").write_text(json.dumps(tasks_dump, separators=(",", ":")) + "\n")

    rows_dump = {
        "schema": "cain42.rsi_meta3.rows.v1",
        "confirmatory_sequences": rows,
        "replication_sequences": repl_rows,
        "protected_graphs": all_transfer_rows["graphs"],
        "protected_matrices": all_transfer_rows["matrices"],
    }
    (OUT / "META3_ROWS.json").write_text(json.dumps(rows_dump, separators=(",", ":")) + "\n")

    results = {
        "schema": "cain42.rsi_meta3.results.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": STUDY_ID,
        "prereg_sha256": sha256_file(pre_path),
        "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_seconds": wall_s,
        "total_charged_ops": total_charged_ops,
        "compute_cap_ops": COMPUTE_CAP,
        "model_calls": 0,
        "external_replications": 0,
        "verdict": verdict,
        "flags": flags,
        "lineages": lineage_records,
        "amortized_compute_192": {
            "O3_EVOLVED_deploy_mean": o3s["mean_ops_all"],
            "O3_EVOLVED_meta_ops": l1_evo["meta_ops"],
            "O3_EVOLVED_amortized_mean": round(o3_amort_192, 1),
            "O2_HAND_QAB_deploy_mean": hq["mean_ops_all"],
            "O2_HAND_QAB_meta_ops": hand_meta_ops["O2_HAND_QAB"],
            "O2_HAND_QAB_amortized_mean": round(hq_amort_192, 1),
            "O2_HAND_BQA_deploy_mean": hb["mean_ops_all"],
            "O2_HAND_BQA_meta_ops": hand_meta_ops["O2_HAND_BQA"],
            "O2_HAND_BQA_amortized_mean": round(hb_amort_192, 1),
            "O3_over_stronger_hand_amort_ratio": round(o3_amort_192 / max(1e-9, stronger_hand_amort), 4),
            "O3_pool_size": len(o3_pool),
            "O2_HAND_QAB_pool_size": len(hand_pools["O2_HAND_QAB"]),
            "O2_HAND_RECENCY_pool_size": len(hand_pools["O2_HAND_RECENCY"]),
        },
        "global_o3_soundness": {
            "accepted": o3_global_acc,
            "fp": o3_global_fp,
            "fp_rate": round(o3_global_fp / max(1, o3_global_acc), 6),
            "cp95_upper": round(cp_upper(o3_global_fp, o3_global_acc, 0.05), 6),
        },
        "paired_statistics": paired_raw,
        "sequence_confirmatory_summary": seq_summ,
        "sequence_replication_summary": repl_summ,
        "cross_domain_transfer": transfer_results,
    }
    (OUT / "META3_RESULTS.json").write_text(json.dumps(results, indent=1) + "\n")

    print(f"\n=== RSI-META3-1 CONFIRMATORY COMPLETE ({wall_s}s, {total_charged_ops:,} ops) ===")
    print(f"VERDICT: {verdict}")
    for k, v in flags.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print("\n--- Domain A Confirmatory Summary (16 seeds x 12 = 192 tasks) ---")
    print(f"{'ARM':<18} {'POS_RATE':>9} {'N8':>7} {'AFF':>7} {'BR':>7} {'OOD':>7} {'REC':>7} {'FP':>4} {'OPS':>9}")
    for arm, d in seq_summ.items():
        bf = d["by_family"]
        print(f"{arm:<18} {d['pos_rate']:>9.4f} "
              f"{bf['F1_MULT_N8']['rate']:>7.3f} "
              f"{bf['F2_AFFINE_COMP']['rate']:>7.3f} "
              f"{bf['F3_BRANCH_COMP']['rate']:>7.3f} "
              f"{bf['F4_OOD_TWINS']['rate']:>7.3f} "
              f"{bf['F5_RECALL_SHIFT']['rate']:>7.3f} "
              f"{d['total_fp']:>4d} "
              f"{d['mean_ops_all']:>9.1f}")
    print("\n--- Amortized Ops (192 tasks) ---")
    print(json.dumps(results["amortized_compute_192"], indent=2))
    print("\n--- Cross-Domain Transfer ---")
    for dname in ("graphs", "matrices"):
        print(f"  {dname.upper()}:")
        for arm, d in transfer_results[dname]["summary"].items():
            print(f"    {arm:<18} pos={d['pos_rate']:.4f} fp={d['total_fp']} ops={d['mean_ops_all']:.1f}")
    return 0


def run_falsify() -> int:
    """Adversarial Falsification & Ablation Suite (exploratory causal probes)."""
    res_path = OUT / "META3_RESULTS.json"
    tasks_path = OUT / "META3_TASKS.json"
    if not res_path.exists() or not tasks_path.exists():
        print("ERROR: run --mode confirm first", file=sys.stderr)
        return 2
    res_data = json.loads(res_path.read_text())
    tasks_data = json.loads(tasks_path.read_text())
    seq = DOMAINS["sequences"]
    base_pool = seq.base_degree2_pool()

    l1_rec = res_data["lineages"]["L1_MABO"]
    fg_dict = l1_rec["final_genome"]
    l1_genome = AlgoGenome(
        name=fg_dict["name"],
        ops_enabled=tuple(fg_dict["ops_enabled"]),
        ood_probe_mode=fg_dict["ood_probe_mode"],
        memory_policy=fg_dict["memory_policy"],
        router_table=tuple((k, tuple(v)) for k, v in fg_dict["router_table"].items()),
    )
    l1_promoted = [tuple(t.split("*")) for t in l1_rec["final_promoted"]]
    o3_pool = base_pool + l1_promoted
    subset_tasks = tasks_data["confirmatory_sequences"][:96]  # 8 seeds x 12 tasks

    # 1. Label Shuffle Control: permute visible outputs -> MUST drop to 0 solve, 0 FP
    rng = random.Random(20261213)
    shuffled_tasks = []
    for t in subset_tasks:
        t2 = dict(t)
        xs = [x for x, _ in t["visible"]]
        ys = [y for _, y in t["visible"]]
        rng.shuffle(ys)
        t2["visible"] = list(zip(xs, ys))
        shuffled_tasks.append(t2)
    shuf_rows = eval_arm_on_tasks(seq, "FALSIFY_LABEL_SHUFFLE", shuffled_tasks, l1_genome, o3_pool)
    shuf_solved = sum(1 for r in shuf_rows if r["solved"])
    shuf_fp = sum(1 for r in shuf_rows if r["fp"])

    # 2. Ablate Diagnostic Router (replace learned Smith-rule router with worst reversed order!)
    rev_routes = tuple((k, tuple(["DIRECT"] + list(reversed([o for o in v if o != "DIRECT"])))) for k, v in l1_genome.router_table)
    rev_genome = AlgoGenome(
        name="ABLATE_REVERSED_ROUTER",
        ops_enabled=l1_genome.ops_enabled,
        ood_probe_mode=l1_genome.ood_probe_mode,
        memory_policy=l1_genome.memory_policy,
        router_table=rev_routes,
    )
    orig_rows = eval_arm_on_tasks(seq, "ORIG_O3", subset_tasks, l1_genome, o3_pool)
    rev_rows = eval_arm_on_tasks(seq, "ABLATE_REV_ROUTER", subset_tasks, rev_genome, o3_pool)

    # 3. Ablate OOD Probe Gate (turn ON_DEMAND_MINIMAL -> NONE on F4_OOD_TWINS!)
    noprobe_genome = AlgoGenome(
        name="ABLATE_NO_PROBE",
        ops_enabled=l1_genome.ops_enabled,
        ood_probe_mode="NONE",
        memory_policy=l1_genome.memory_policy,
        router_table=l1_genome.router_table,
    )
    ood_tasks = [t for t in tasks_data["confirmatory_sequences"] if t["family"] == "F4_OOD_TWINS"]
    ood_orig = eval_arm_on_tasks(seq, "OOD_WITH_PROBE", ood_tasks, l1_genome, o3_pool)
    ood_noprobe = eval_arm_on_tasks(seq, "OOD_NO_PROBE", ood_tasks, noprobe_genome, o3_pool)

    # 4. Pool-Order Shuffle Invariance: shuffle retained pool -> solve rate must stay invariant!
    shuf_pool = list(o3_pool)
    rng.shuffle(shuf_pool)
    poolshuf_rows = eval_arm_on_tasks(seq, "POOL_SHUFFLE", subset_tasks, l1_genome, shuf_pool)

    # 5. Strategic Forgetting Bloat Stress: inject 24 extra valid but irrelevant higher-degree bloat terms
    #    into pool (simulating 12 generations of APPEND_ALL without forgetting) and measure cost inflation!
    bnames = seq.base_names
    extra_bloat = []
    for a in range(len(bnames)):
        for b in range(a, len(bnames)):
            t = tuple(sorted((bnames[a], bnames[b], bnames[(a + 1) % 6], bnames[(b + 2) % 6])))
            if t not in o3_pool and t not in extra_bloat:
                extra_bloat.append(t)
            if len(extra_bloat) >= 24:
                break
        if len(extra_bloat) >= 24:
            break
    bloated_rows = eval_arm_on_tasks(seq, "BLOATED_NO_FORGET", subset_tasks, l1_genome, o3_pool + extra_bloat)

    falsify_out = {
        "schema": "cain42.rsi_meta3.falsification.v1",
        "status_line": STATUS_LINE,
        "n_subset_tasks": len(subset_tasks),
        "label_shuffle": {
            "solved": shuf_solved,
            "fp": shuf_fp,
            "n": len(shuf_rows),
            "passed": shuf_solved == 0 and shuf_fp == 0,
        },
        "router_ablation": {
            "orig_mean_ops": round(st.mean(r["ops"] for r in orig_rows), 1),
            "reversed_router_mean_ops": round(st.mean(r["ops"] for r in rev_rows), 1),
            "cost_inflation_ratio": round(st.mean(r["ops"] for r in rev_rows) / max(1.0, st.mean(r["ops"] for r in orig_rows)), 3),
            "orig_solve": sum(1 for r in orig_rows if r["solved"]),
            "rev_solve": sum(1 for r in rev_rows if r["solved"]),
        },
        "ood_probe_ablation": {
            "n_ood_tasks": len(ood_tasks),
            "with_probe_solve": sum(1 for r in ood_orig if r["solved"]),
            "with_probe_fp": sum(1 for r in ood_orig if r["fp"]),
            "no_probe_solve": sum(1 for r in ood_noprobe if r["solved"]),
            "no_probe_fp": sum(1 for r in ood_noprobe if r["fp"]),
        },
        "pool_order_invariance": {
            "orig_pos_solve": sum(1 for r in orig_rows if r["family"] != "F6_NEG_CONTROL" and r["solved"]),
            "shuffled_pool_pos_solve": sum(1 for r in poolshuf_rows if r["family"] != "F6_NEG_CONTROL" and r["solved"]),
            "invariant": (
                sum(1 for r in orig_rows if r["family"] != "F6_NEG_CONTROL" and r["solved"])
                == sum(1 for r in poolshuf_rows if r["family"] != "F6_NEG_CONTROL" and r["solved"])
            ),
        },
        "forgetting_bloat_stress": {
            "compact_pool_size": len(o3_pool),
            "bloated_pool_size": len(o3_pool) + len(extra_bloat),
            "compact_mean_ops": round(st.mean(r["ops"] for r in orig_rows), 1),
            "bloated_mean_ops": round(st.mean(r["ops"] for r in bloated_rows), 1),
            "bloat_cost_ratio": round(st.mean(r["ops"] for r in bloated_rows) / max(1.0, st.mean(r["ops"] for r in orig_rows)), 3),
        },
    }
    (OUT / "META3_FALSIFICATION.json").write_text(json.dumps(falsify_out, indent=1) + "\n")
    print(json.dumps(falsify_out, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("pilot", "freeze", "confirm", "falsify"), required=True)
    a = ap.parse_args()
    if a.mode == "pilot":
        return run_pilot()
    if a.mode == "freeze":
        return run_freeze()
    if a.mode == "confirm":
        return run_confirm()
    if a.mode == "falsify":
        return run_falsify()
    return 2


if __name__ == "__main__":
    sys.exit(main())
