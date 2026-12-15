#!/usr/bin/env python3
"""Runner for RSI-META3-2 (CDME-3.2: Streaming Meta-Compilation + Byzantine & Bounded-Noise Discovery).

Modes:
  --mode pilot   : 4 disjoint pilot seeds; checks H4 amortization closure + Byzantine/Noise + 4 domains.
  --mode freeze  : fresh drand beacon, disjoint seeds, freeze META3_2_PREREGISTRATION.json + RFC-3161.
  --mode confirm : full confirmatory execution across Clean H4 benchmark + Robust 4-Domain benchmark.
  --mode falsify : adversarial falsification & causal ablation suite.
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
    BASELINE_GENOMES as V1_BASELINES,
    build_confirmatory_suite as v1_build_clean_suite,
    build_discovery_streams as v1_build_clean_streams,
    evolve_cdme3_lineage as evolve_v1_lineage,
    exact_sign_test_two_sided,
    extract_monomials_from_ast,
    holm_bonferroni,
    solve_nonrec_compute_matched,
    solve_with_genome as solve_v1,
    strip_hidden,
    term_name,
    update_memory_pool,
    verify_hidden as verify_v1,
    wilson_ci,
)
from cain.meta_evo_v10.meta3_v2_robust_streaming import (  # noqa: E402
    BASELINE_GENOMES_V2,
    DOMAINS_V2,
    STATUS_LINE,
    STUDY_ID_V2,
    AlgoGenomeV2,
    DomainSpec,
    build_robust_confirmatory_suite,
    build_robust_discovery_streams,
    evolve_cdme3_v2_lineage,
    solve_naive_l2_baseline,
    solve_with_genome_v2,
    verify_hidden_v2,
)

OUT = REPO / "CAIN42_RSI_META3_2_ROBUST_STREAMING_2026-12-13"
CODE_FILES = [
    "cain/meta_evo_v10/meta3_causal_discovery.py",
    "cain/meta_evo_v10/meta3_v2_robust_streaming.py",
    "cain/meta_evo_v10/prereg_guard.py",
    "CAIN42_RSI_META3_2_ROBUST_STREAMING_2026-12-13/run_meta3_v2.py",
]
COMPUTE_CAP = 350_000_000


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def derive_seeds(beacon_hex: str, label: str, n: int, offset: int) -> list[int]:
    out: list[int] = []
    for i in range(n):
        h = hashlib.sha256(f"{beacon_hex}:{STUDY_ID_V2}:{label}:{i}".encode()).hexdigest()
        out.append(offset + (int(h[:8], 16) % 900_000))
    return out


def build_hand_pool_v2(
    domain: DomainSpec,
    genome: AlgoGenomeV2,
    streams: list[tuple[list[dict[str, Any]], list[dict[str, Any]]]],
) -> tuple[list[tuple[str, ...]], int]:
    base_pool = domain.base_degree2_pool()
    hprom: list[tuple[str, ...]] = []
    husage: Counter[tuple[str, ...]] = Counter()
    hm_ops = 0
    for tr_tasks, _ in streams:
        new_t = []
        for t in tr_tasks:
            res = solve_with_genome_v2(domain, genome, strip_hidden(t), base_pool + hprom)
            hm_ops += res["ops"]["total_ops"]
            vis_ok, hid_ok = verify_hidden_v2(domain, res["ast"], t)
            if res["ast"] is not None and vis_ok and hid_ok:
                for m in extract_monomials_from_ast(res["ast"]):
                    husage[m] += 1
                    new_t.append(m)
        hprom = update_memory_pool(base_pool, hprom, husage, new_t, genome.memory_policy)
    return base_pool + hprom, hm_ops


def eval_arm_v2(
    domain: DomainSpec,
    arm_name: str,
    tasks: list[dict[str, Any]],
    genome: Any,
    pool: list[tuple[str, ...]],
    nonrec_budget: int = 0,
    nonrec_seed: int = 0,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    rng = random.Random(nonrec_seed)
    for t in tasks:
        st_t = strip_hidden(t)
        if arm_name == "NAIVE_L2":
            res = solve_naive_l2_baseline(domain, st_t, pool)
        elif arm_name == "META3_V1_PREVGEN":
            res = solve_v1(domain, genome, st_t, pool)
        elif arm_name.startswith("NONREC_CM"):
            res = solve_nonrec_compute_matched(domain, st_t, domain.base_degree2_pool(), nonrec_budget, rng)
        else:
            res = solve_with_genome_v2(domain, genome, st_t, pool)
        vis_ok, hid_ok = verify_hidden_v2(domain, res["ast"], t)
        solved = bool(res["ast"] is not None and vis_ok and hid_ok)
        is_fp = bool(res["ast"] is not None and not solved)
        rows.append({
            "task_id": t["task_id"],
            "domain": domain.name,
            "family": t["family"],
            "noise_regime": t.get("noise_regime", "clean"),
            "arm": arm_name,
            "ast": res["ast"],
            "solved_op": res.get("solved_op"),
            "solved": solved,
            "fp": is_fp,
            "ops": int(res["ops"]["total_ops"]),
        })
    return rows


def summarize_v2(rows: list[dict[str, Any]], neg_fam: str = "R4_NEG_CONTROL") -> dict[str, Any]:
    by_arm: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)
    out: dict[str, Any] = {}
    for arm, arows in sorted(by_arm.items()):
        pos = [r for r in arows if r["family"] != neg_fam]
        neg = [r for r in arows if r["family"] == neg_fam]
        by_fam: dict[str, Any] = {}
        for fam in sorted(set(r["family"] for r in arows)):
            fr = [r for r in arows if r["family"] == fam]
            k = sum(1 for r in fr if r["solved"])
            n = len(fr)
            by_fam[fam] = {
                "solved": k, "n": n, "rate": round(k / max(1, n), 4),
                "ci95": [round(x, 4) for x in wilson_ci(k, n)],
                "fp": sum(1 for r in fr if r["fp"]),
                "mean_ops": round(st.mean(r["ops"] for r in fr), 1),
            }
        pk = sum(1 for r in pos if r["solved"])
        pn = len(pos)
        out[arm] = {
            "pos_solved": pk, "pos_n": pn, "pos_rate": round(pk / max(1, pn), 4),
            "pos_ci95": [round(x, 4) for x in wilson_ci(pk, pn)],
            "neg_fp": sum(1 for r in neg if r["fp"]), "neg_n": len(neg),
            "total_fp": sum(1 for r in arows if r["fp"]),
            "total_accepted": sum(1 for r in arows if r["ast"] is not None),
            "mean_ops_all": round(st.mean(r["ops"] for r in arows), 1),
            "total_ops": sum(r["ops"] for r in arows),
            "by_family": by_fam,
        }
    return out


def run_pilot() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    seq = DOMAINS_V2["sequences"]
    base_pool = seq.base_degree2_pool()

    # === MODULE A PILOT: Closing META3-1's Failed H4 Amortization Gate on Clean Benchmark ===
    clean_streams = v1_build_clean_streams(seq, 7001, "L1_MABO")
    v1_evo = evolve_v1_lineage(seq, clean_streams, "V1_L1")
    v2_clean_evo = evolve_cdme3_v2_lineage(seq, clean_streams, "V2_CLEAN", enable_robust_proposals=False)
    hq_clean_pool, hq_clean_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], clean_streams)
    hb_clean_pool, hb_clean_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_HAND_CLEAN_BQA"], clean_streams)

    # Evaluate on 16 pilot clean seeds (= 192 tasks, exact H4 horizon!)
    clean_tasks = [t for s in range(11001, 11017) for t in v1_build_clean_suite(seq, s)]
    c_rows = (
        eval_arm_v2(seq, "CDME32_CLEAN", clean_tasks, v2_clean_evo["final_genome"], base_pool + v2_clean_evo["final_promoted"])
        + eval_arm_v2(seq, "META3_V1_PREVGEN", clean_tasks, v1_evo["final_genome"], base_pool + v1_evo["final_promoted"])
        + eval_arm_v2(seq, "O2_HAND_CLEAN_QAB", clean_tasks, BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], hq_clean_pool)
        + eval_arm_v2(seq, "O2_HAND_CLEAN_BQA", clean_tasks, BASELINE_GENOMES_V2["O2_HAND_CLEAN_BQA"], hb_clean_pool)
    )
    c_summ = summarize_v2(c_rows, neg_fam="F6_NEG_CONTROL")
    v2_c_amort = (c_summ["CDME32_CLEAN"]["total_ops"] + v2_clean_evo["meta_ops"]) / len(clean_tasks)
    v1_c_amort = (c_summ["META3_V1_PREVGEN"]["total_ops"] + v1_evo["meta_ops"]) / len(clean_tasks)
    hq_c_amort = (c_summ["O2_HAND_CLEAN_QAB"]["total_ops"] + hq_clean_meta) / len(clean_tasks)
    hb_c_amort = (c_summ["O2_HAND_CLEAN_BQA"]["total_ops"] + hb_clean_meta) / len(clean_tasks)

    print("=== MODULE A PILOT (Closing H4 Amortization Gate, N=192 Clean Tasks) ===")
    print(f"  META3_V1_PREVGEN : solve={c_summ['META3_V1_PREVGEN']['pos_rate']:.4f} deploy={c_summ['META3_V1_PREVGEN']['mean_ops_all']:.1f} meta_ops={v1_evo['meta_ops']:,} amort_192={v1_c_amort:.1f}")
    print(f"  CDME32_CLEAN     : solve={c_summ['CDME32_CLEAN']['pos_rate']:.4f} deploy={c_summ['CDME32_CLEAN']['mean_ops_all']:.1f} meta_ops={v2_clean_evo['meta_ops']:,} amort_192={v2_c_amort:.1f} (meta ratio={v2_clean_evo['meta_ops']/v1_evo['meta_ops']:.3f}x)")
    print(f"  O2_HAND_CLEAN_QAB: solve={c_summ['O2_HAND_CLEAN_QAB']['pos_rate']:.4f} deploy={c_summ['O2_HAND_CLEAN_QAB']['mean_ops_all']:.1f} meta_ops={hq_clean_meta:,} amort_192={hq_c_amort:.1f}")
    print(f"  O2_HAND_CLEAN_BQA: solve={c_summ['O2_HAND_CLEAN_BQA']['pos_rate']:.4f} deploy={c_summ['O2_HAND_CLEAN_BQA']['mean_ops_all']:.1f} meta_ops={hb_clean_meta:,} amort_192={hb_c_amort:.1f}")
    print(f"  CDME32 vs QAB amort ratio = {v2_c_amort/hq_c_amort:.4f}x | vs BQA = {v2_c_amort/hb_c_amort:.4f}x")

    # === MODULE B PILOT: Robust Byzantine-20% + Bounded-Noise-2 + Clean across 4 Domains ===
    rob_streams = build_robust_discovery_streams(seq, 8001, "L1_CBN")
    v2_rob = evolve_cdme3_v2_lineage(seq, rob_streams, "L1_CBN", enable_robust_proposals=True)
    hr_pool, hr_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], rob_streams)
    byz_pool, _ = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_BYZ_ONLY"], rob_streams)
    ns_pool, _ = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_NOISE_ONLY"], rob_streams)

    rob_tasks = [t for s in (12001, 12002, 12003, 12004) for t in build_robust_confirmatory_suite(seq, s)]
    r_rows = (
        eval_arm_v2(seq, "CDME32_ROBUST", rob_tasks, v2_rob["final_genome"], base_pool + v2_rob["final_promoted"])
        + eval_arm_v2(seq, "META3_V1_PREVGEN", rob_tasks, v1_evo["final_genome"], base_pool + v1_evo["final_promoted"])
        + eval_arm_v2(seq, "O2_HAND_ROBUST", rob_tasks, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], hr_pool)
        + eval_arm_v2(seq, "O2_BYZ_ONLY", rob_tasks, BASELINE_GENOMES_V2["O2_BYZ_ONLY"], byz_pool)
        + eval_arm_v2(seq, "O2_NOISE_ONLY", rob_tasks, BASELINE_GENOMES_V2["O2_NOISE_ONLY"], ns_pool)
        + eval_arm_v2(seq, "NAIVE_L2", rob_tasks, None, base_pool + v2_rob["final_promoted"])
        + eval_arm_v2(seq, "BASE_STATIC", rob_tasks, BASELINE_GENOMES_V2["BASE_STATIC"], base_pool)
    )
    r_summ = summarize_v2(r_rows)

    print(f"\n=== MODULE B PILOT (4 seeds x 14 tasks = 56 tasks; V2 robust meta_ops={v2_rob['meta_ops']:,}, HR meta_ops={hr_meta:,}) ===")
    print(f"  V2_ROBUST ops_enabled={v2_rob['final_genome'].ops_enabled} probe={v2_rob['final_genome'].ood_probe_mode} mem={v2_rob['final_genome'].memory_policy}")
    print(f"{'ARM':<18} {'POS':>7} {'CLEAN':>7} {'BYZ20':>7} {'NOISE':>7} {'NEG_FP':>6} {'TOT_FP':>6} {'OPS':>9}")
    for arm, d in r_summ.items():
        bf = d["by_family"]
        print(f"{arm:<18} {d['pos_rate']:>7.3f} "
              f"{bf['R1_CLEAN_COMP']['rate']:>7.3f} "
              f"{bf['R2_BYZANTINE_20']['rate']:>7.3f} "
              f"{bf['R3_BOUNDED_NOISE']['rate']:>7.3f} "
              f"{d['neg_fp']:>6d} {d['total_fp']:>6d} {d['mean_ops_all']:>9.1f}")

    # Quick 2-seed cross-domain pilot on Graphs, Matrices, and NEW Domain D: Strings!
    print("\n=== CROSS-DOMAIN ROBUST PILOT (Graphs, Matrices, Strings) ===")
    for dname in ("graphs", "matrices", "strings"):
        dom = DOMAINS_V2[dname]
        dt = [t for s in (13001, 13002) for t in build_robust_confirmatory_suite(dom, s)]
        db = dom.base_degree2_pool()
        d_streams = build_robust_discovery_streams(dom, 8500 + len(dname), "L1_CBN")
        d_evo = evolve_cdme3_v2_lineage(dom, d_streams, f"COLD_{dname.upper()}", enable_robust_proposals=True)
        d_hr_pool, _ = build_hand_pool_v2(dom, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], d_streams)
        dsumm = summarize_v2(
            eval_arm_v2(dom, "CDME32_COLD", dt, d_evo["final_genome"], db + d_evo["final_promoted"])
            + eval_arm_v2(dom, "O2_HAND_ROBUST", dt, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], d_hr_pool)
            + eval_arm_v2(dom, "META3_V1_STYLE", dt, BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], d_hr_pool)
        )
        print(f"  {dname.upper():<10} COLD={dsumm['CDME32_COLD']['pos_rate']:.3f} (fp={dsumm['CDME32_COLD']['total_fp']}, ops={dsumm['CDME32_COLD']['mean_ops_all']:.1f}) "
              f"| HAND_ROB={dsumm['O2_HAND_ROBUST']['pos_rate']:.3f} (fp={dsumm['O2_HAND_ROBUST']['total_fp']}, ops={dsumm['O2_HAND_ROBUST']['mean_ops_all']:.1f}) "
              f"| CLEAN_ONLY={dsumm['META3_V1_STYLE']['pos_rate']:.3f}")

    spread = preflight_variance(
        [r_summ["CDME32_ROBUST"]["mean_ops_all"], r_summ["O2_HAND_ROBUST"]["mean_ops_all"]],
        min_rel=0.05,
        name="CDME-3.2 streaming router vs O2_HAND_ROBUST static pipeline",
    )
    print(f"\nPreflight ops spread: {spread:.2%} | Pilot wall time: {time.time()-t0:.2f}s")
    (OUT / "META3_2_PILOT.json").write_text(json.dumps({
        "status_line": STATUS_LINE,
        "module_a_clean": {
            "v1_meta_ops": v1_evo["meta_ops"], "v2_meta_ops": v2_clean_evo["meta_ops"],
            "v1_amort_192": round(v1_c_amort, 1), "v2_amort_192": round(v2_c_amort, 1),
            "hq_amort_192": round(hq_c_amort, 1), "hb_amort_192": round(hb_c_amort, 1),
        },
        "module_b_robust": r_summ,
        "preflight_spread": round(spread, 4),
    }, indent=1) + "\n")
    return 0


def run_freeze() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    beacon = get_drand_beacon()
    bh = beacon["randomness"]
    seeds = {
        "clean_disc": derive_seeds(bh, "clean_disc", 1, 210_000),
        "clean_confirm": derive_seeds(bh, "clean_confirm", 16, 220_000),
        "rob_disc_lineages": derive_seeds(bh, "rob_disc_lineages", 3, 240_000),
        "rob_confirm_seq": derive_seeds(bh, "rob_confirm_seq", 16, 260_000),
        "rob_repl_seq": derive_seeds(bh, "rob_repl_seq", 8, 280_000),
        "rob_graphs": derive_seeds(bh, "rob_graphs", 10, 310_000),
        "rob_matrices": derive_seeds(bh, "rob_matrices", 10, 330_000),
        "rob_strings": derive_seeds(bh, "rob_strings", 10, 350_000),
    }
    flat = [s for sl in seeds.values() for s in sl]
    assert len(flat) == len(set(flat)), "Seed collision!"

    code_hashes = {f: sha256_file(REPO / f) for f in CODE_FILES}
    prereg = {
        "schema": "cain42.rsi_meta3_2.preregistration.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": STUDY_ID_V2,
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "beacon": beacon,
        "seeds": seeds,
        "code_hashes": code_hashes,
        "compute_cap_ops": COMPUTE_CAP,
        "hypotheses": {
            "H1_CLOSE_META3_1_H4_AMORTIZATION_GATE": (
                "On the exact 16-seed Domain-A clean protocol (192 tasks), CDME32_CLEAN achieves "
                ">= 0.98 solve with 0 FP, cuts upfront meta_ops to <= 0.65x of META3_V1_PREVGEN, "
                "and achieves fully amortized mean ops <= 0.85x of O2_HAND_CLEAN_QAB, <= 0.90x of "
                "O2_HAND_CLEAN_BQA, and <= 0.88x of META3_V1_PREVGEN at N=192, closing META3-1's failed H4."
            ),
            "H2_BYZANTINE_20_BREAKTHROUGH": (
                "On protected Domain-A R2_BYZANTINE_20 tasks (20% arbitrary +-50k label corruption, n=64), "
                "CDME32_ROBUST achieves >= 0.90 exact recovery on clean hidden_eval while META3_V1_PREVGEN "
                "and O2_NOISE_ONLY achieve <= 0.15 (Holm-adjusted paired sign-test p < 0.001)."
            ),
            "H3_BOUNDED_NOISE_DENOISING_BREAKTHROUGH": (
                "On protected Domain-A R3_BOUNDED_NOISE tasks (100% nonzero eps in {-2,-1,+1,+2}, n=64), "
                "CDME32_ROBUST achieves >= 0.90 exact recovery on clean hidden_eval while META3_V1_PREVGEN "
                "and O2_BYZ_ONLY achieve <= 0.15 (Holm-adjusted paired sign-test p < 0.001)."
            ),
            "H4_ROBUST_EFFICIENCY_VS_HUMAN_STATIC_AND_NONREC": (
                "Across all 16-seed Domain-A robust tasks (n=224; 176 positive), CDME32_ROBUST matches "
                "or exceeds O2_HAND_ROBUST_STATIC solve (>= -0.02) at <= 0.72x deployment mean ops "
                "(Holm-adjusted paired sign-test p < 0.001) AND beats NONREC_CM_2X and NAIVE_L2 by "
                ">= +0.40 solve rate."
            ),
            "H5_SPECIFICITY_AND_ZERO_HALLUCINATION_VS_NAIVE_L2": (
                "On R4_NEG_CONTROL (clean + Byzantine + noisy adversarial non-expressible tasks, n=48), "
                "CDME32_ROBUST has <= 1 false positive (<= 0.021) while NAIVE_L2 hallucinates >= 0.25 FP; "
                "global CDME32 hidden-wrong FP rate across all 4 domains + replication <= 0.01 (CP95 <= 0.02)."
            ),
            "H6_MULTI_LINEAGE_ROBUST_CONVERGENCE": (
                "All 3 independent lineages with distinct Clean/Byzantine/Noise arrival orders "
                "(L1_CBN, L2_NBC, L3_BCN) independently achieve >= 0.90 positive solve on protected Domain A."
            ),
            "H7_FOUR_DOMAIN_CROSS_STRUCTURE_TRANSFER": (
                "With zero domain-specific code, cold-start Gen0->Gen3 CDME-3.2 achieves >= 0.90 exact "
                "recovery across Clean + Byzantine-20% + Bounded-Noise-2 on Protected Domain B (Graphs, "
                "n=110 pos), Protected Domain C (Matrices, n=110 pos), AND NEW Protected Domain D "
                "(Alphanumeric Strings, n=110 pos), beating O2_HAND_ROBUST_STATIC in deployment ops on all 3."
            ),
            "H8_FRESH_SEED_REPLICATION": (
                "On 8 fresh disjoint replication seeds on Domain A (n=112; 88 positive), CDME32_ROBUST "
                "replicates >= 0.90 solve, <= 1 neg-control FP, and <= 0.72x deployment ops of O2_HAND_ROBUST_STATIC."
            ),
        },
        "decision_rule": (
            "CDME32_ROBUST_STREAMING_SUPPORTED iff all H1..H8 pass; "
            "PARTIAL if H1, H2, H3, H5 pass with any of H4/H6/H7/H8 failing; "
            "NOT_SUPPORTED otherwise."
        ),
    }

    pre_path = freeze(OUT / "META3_2_PREREGISTRATION.json", prereg)
    ts_res = tsr_stamp(pre_path)
    (OUT / "META3_2_PREREG_TS.json").write_text(json.dumps(ts_res, indent=1) + "\n")
    print(f"FROZEN: {pre_path}")
    print(f"PREREG SHA256: {sha256_file(pre_path)}")
    print(f"RFC-3161: {ts_res}")
    return 0


def run_confirm() -> int:
    pre_path = OUT / "META3_2_PREREGISTRATION.json"
    if not pre_path.exists():
        print("ERROR: freeze preregistration first", file=sys.stderr)
        return 2
    pre = json.loads(pre_path.read_text())
    for f, expected_h in pre["code_hashes"].items():
        actual_h = sha256_file(REPO / f)
        if actual_h != expected_h:
            print(f"ERROR: code hash mismatch on {f}", file=sys.stderr)
            return 2

    t0 = time.time()
    seeds = pre["seeds"]
    seq = DOMAINS_V2["sequences"]
    base_pool = seq.base_degree2_pool()

    # =========================================================================
    # MODULE A: Head-to-Head H4 Amortization Closure vs META3-1 (192 clean tasks)
    # =========================================================================
    clean_streams = v1_build_clean_streams(seq, seeds["clean_disc"][0], "L1_MABO")
    v1_evo = evolve_v1_lineage(seq, clean_streams, "V1_L1")
    v2_clean_evo = evolve_cdme3_v2_lineage(seq, clean_streams, "V2_CLEAN", enable_robust_proposals=False)
    hq_clean_pool, hq_clean_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], clean_streams)
    hb_clean_pool, hb_clean_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_HAND_CLEAN_BQA"], clean_streams)

    clean_tasks = [t for s in seeds["clean_confirm"] for t in v1_build_clean_suite(seq, s)]
    clean_rows = (
        eval_arm_v2(seq, "CDME32_CLEAN", clean_tasks, v2_clean_evo["final_genome"], base_pool + v2_clean_evo["final_promoted"])
        + eval_arm_v2(seq, "META3_V1_PREVGEN", clean_tasks, v1_evo["final_genome"], base_pool + v1_evo["final_promoted"])
        + eval_arm_v2(seq, "O2_HAND_CLEAN_QAB", clean_tasks, BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], hq_clean_pool)
        + eval_arm_v2(seq, "O2_HAND_CLEAN_BQA", clean_tasks, BASELINE_GENOMES_V2["O2_HAND_CLEAN_BQA"], hb_clean_pool)
    )
    clean_summ = summarize_v2(clean_rows, neg_fam="F6_NEG_CONTROL")
    v2_c_amort = (clean_summ["CDME32_CLEAN"]["total_ops"] + v2_clean_evo["meta_ops"]) / len(clean_tasks)
    v1_c_amort = (clean_summ["META3_V1_PREVGEN"]["total_ops"] + v1_evo["meta_ops"]) / len(clean_tasks)
    hq_c_amort = (clean_summ["O2_HAND_CLEAN_QAB"]["total_ops"] + hq_clean_meta) / len(clean_tasks)
    hb_c_amort = (clean_summ["O2_HAND_CLEAN_BQA"]["total_ops"] + hb_clean_meta) / len(clean_tasks)

    # =========================================================================
    # MODULE B: Clean + Byzantine-20% + Bounded-Noise-2 on Domain A (16 seeds = 224 tasks)
    # =========================================================================
    rob_lineages: dict[str, Any] = {}
    rob_lineage_recs: dict[str, Any] = {}
    for idx, lname in enumerate(("L1_CBN", "L2_NBC", "L3_BCN")):
        st_l = build_robust_discovery_streams(seq, seeds["rob_disc_lineages"][idx], lname)
        evo_l = evolve_cdme3_v2_lineage(seq, st_l, lname, enable_robust_proposals=True)
        rob_lineages[lname] = evo_l
        rob_lineage_recs[lname] = {
            "disc_seed": seeds["rob_disc_lineages"][idx],
            "meta_ops": evo_l["meta_ops"],
            "final_genome": evo_l["final_genome"].as_dict(),
            "final_promoted": [term_name(t) for t in evo_l["final_promoted"]],
            "gen_history": evo_l["gen_history"],
            "governance_receipts": evo_l["governance_receipts"],
            "governance_tail_hash": evo_l["governance_tail_hash"],
        }

    l1_rob = rob_lineages["L1_CBN"]
    rob_streams_l1 = build_robust_discovery_streams(seq, seeds["rob_disc_lineages"][0], "L1_CBN")
    hr_pool, hr_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], rob_streams_l1)
    byz_pool, byz_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_BYZ_ONLY"], rob_streams_l1)
    ns_pool, ns_meta = build_hand_pool_v2(seq, BASELINE_GENOMES_V2["O2_NOISE_ONLY"], rob_streams_l1)

    rob_tasks = [t for s in seeds["rob_confirm_seq"] for t in build_robust_confirmatory_suite(seq, s)]
    l1_pool = base_pool + l1_rob["final_promoted"]
    o3_rob_rows = eval_arm_v2(seq, "CDME32_ROBUST", rob_tasks, l1_rob["final_genome"], l1_pool)
    o3_rob_amort = int(round((sum(r["ops"] for r in o3_rob_rows) + l1_rob["meta_ops"]) / len(rob_tasks)))

    rob_rows = (
        o3_rob_rows
        + eval_arm_v2(seq, "CDME32_L2_NBC", rob_tasks, rob_lineages["L2_NBC"]["final_genome"], base_pool + rob_lineages["L2_NBC"]["final_promoted"])
        + eval_arm_v2(seq, "CDME32_L3_BCN", rob_tasks, rob_lineages["L3_BCN"]["final_genome"], base_pool + rob_lineages["L3_BCN"]["final_promoted"])
        + eval_arm_v2(seq, "META3_V1_PREVGEN", rob_tasks, v1_evo["final_genome"], base_pool + v1_evo["final_promoted"])
        + eval_arm_v2(seq, "O2_HAND_ROBUST_STATIC", rob_tasks, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], hr_pool)
        + eval_arm_v2(seq, "O2_BYZ_ONLY", rob_tasks, BASELINE_GENOMES_V2["O2_BYZ_ONLY"], byz_pool)
        + eval_arm_v2(seq, "O2_NOISE_ONLY", rob_tasks, BASELINE_GENOMES_V2["O2_NOISE_ONLY"], ns_pool)
        + eval_arm_v2(seq, "NAIVE_L2", rob_tasks, None, l1_pool)
        + eval_arm_v2(seq, "BASE_STATIC", rob_tasks, BASELINE_GENOMES_V2["BASE_STATIC"], base_pool)
        + eval_arm_v2(seq, "NONREC_CM_2X", rob_tasks, None, base_pool, nonrec_budget=max(500, 2 * o3_rob_amort), nonrec_seed=seeds["rob_confirm_seq"][0] + 33)
    )
    rob_summ = summarize_v2(rob_rows)

    # =========================================================================
    # MODULE C: Fresh-Seed Replication on Domain A (8 fresh seeds = 112 tasks)
    # =========================================================================
    repl_tasks = [t for s in seeds["rob_repl_seq"] for t in build_robust_confirmatory_suite(seq, s)]
    repl_rows = (
        eval_arm_v2(seq, "CDME32_ROBUST", repl_tasks, l1_rob["final_genome"], l1_pool)
        + eval_arm_v2(seq, "O2_HAND_ROBUST_STATIC", repl_tasks, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], hr_pool)
        + eval_arm_v2(seq, "META3_V1_PREVGEN", repl_tasks, v1_evo["final_genome"], base_pool + v1_evo["final_promoted"])
    )
    repl_summ = summarize_v2(repl_rows)

    # =========================================================================
    # MODULE D: 3 Protected Cross-Domain Transfer Suites (Graphs, Matrices, Strings!)
    # =========================================================================
    cross_res: dict[str, Any] = {}
    cross_tasks_all: dict[str, list[dict[str, Any]]] = {}
    cross_rows_all: dict[str, list[dict[str, Any]]] = {}
    cross_meta_ops = 0

    for dname, skey in (("graphs", "rob_graphs"), ("matrices", "rob_matrices"), ("strings", "rob_strings")):
        dom = DOMAINS_V2[dname]
        db = dom.base_degree2_pool()
        dt = [t for s in seeds[skey] for t in build_robust_confirmatory_suite(dom, s)]
        cross_tasks_all[dname] = dt
        d_streams = build_robust_discovery_streams(dom, seeds[skey][0] + 55555, "L1_CBN")
        d_evo = evolve_cdme3_v2_lineage(dom, d_streams, f"COLD_{dname.upper()}", enable_robust_proposals=True)
        d_hr_pool, d_hr_meta = build_hand_pool_v2(dom, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], d_streams)
        cross_meta_ops += d_evo["meta_ops"] + d_hr_meta

        d_rows = (
            eval_arm_v2(dom, "CDME32_COLD_EVOLVED", dt, d_evo["final_genome"], db + d_evo["final_promoted"])
            + eval_arm_v2(dom, "O2_HAND_ROBUST_STATIC", dt, BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], d_hr_pool)
            + eval_arm_v2(dom, "O2_HAND_CLEAN_ONLY", dt, BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], d_hr_pool)
            + eval_arm_v2(dom, "BASE_STATIC", dt, BASELINE_GENOMES_V2["BASE_STATIC"], db)
        )
        cross_rows_all[dname] = d_rows
        cross_res[dname] = {
            "summary": summarize_v2(d_rows),
            "cold_meta_ops": d_evo["meta_ops"],
            "hand_rob_meta_ops": d_hr_meta,
            "cold_final_genome": d_evo["final_genome"].as_dict(),
            "cold_promoted": [term_name(t) for t in d_evo["final_promoted"]],
            "cold_governance_tail_hash": d_evo["governance_tail_hash"],
        }

    # =========================================================================
    # Exact Paired Statistics (Holm-Bonferroni Adjusted!)
    # =========================================================================
    by_at: dict[str, dict[str, dict[str, Any]]] = {}
    for r in rob_rows:
        by_at.setdefault(r["arm"], {})[r["task_id"]] = r

    pos_tids = [t["task_id"] for t in rob_tasks if t["family"] != "R4_NEG_CONTROL"]
    byz_tids = [t["task_id"] for t in rob_tasks if t["family"] == "R2_BYZANTINE_20"]
    ns_tids = [t["task_id"] for t in rob_tasks if t["family"] == "R3_BOUNDED_NOISE"]
    all_tids = [t["task_id"] for t in rob_tasks]

    paired: dict[str, dict[str, Any]] = {}
    pvals: dict[str, float] = {}

    def add_solve(label: str, a: str, b: str, tids: list[str]) -> None:
        w = sum(1 for tid in tids if by_at[a][tid]["solved"] and not by_at[b][tid]["solved"])
        l = sum(1 for tid in tids if by_at[b][tid]["solved"] and not by_at[a][tid]["solved"])
        p = exact_sign_test_two_sided(w, l)
        paired[label] = {"type": "solve", "arm_a": a, "arm_b": b, "wins": w, "losses": l, "ties": len(tids) - w - l, "p_raw": p}
        pvals[label] = p

    def add_ops(label: str, a: str, b: str, tids: list[str]) -> None:
        w = sum(1 for tid in tids if by_at[a][tid]["ops"] < by_at[b][tid]["ops"])
        l = sum(1 for tid in tids if by_at[b][tid]["ops"] < by_at[a][tid]["ops"])
        p = exact_sign_test_two_sided(w, l)
        ma = st.mean(by_at[a][tid]["ops"] for tid in tids)
        mb = st.mean(by_at[b][tid]["ops"] for tid in tids)
        paired[label] = {
            "type": "ops", "arm_a": a, "arm_b": b, "wins": w, "losses": l, "ties": len(tids) - w - l,
            "mean_a": round(ma, 1), "mean_b": round(mb, 1), "ratio": round(ma / max(1e-9, mb), 4), "p_raw": p,
        }
        pvals[label] = p

    add_solve("byz_CDME32_vs_META3_V1", "CDME32_ROBUST", "META3_V1_PREVGEN", byz_tids)
    add_solve("byz_CDME32_vs_NOISE_ONLY", "CDME32_ROBUST", "O2_NOISE_ONLY", byz_tids)
    add_solve("noise_CDME32_vs_META3_V1", "CDME32_ROBUST", "META3_V1_PREVGEN", ns_tids)
    add_solve("noise_CDME32_vs_BYZ_ONLY", "CDME32_ROBUST", "O2_BYZ_ONLY", ns_tids)
    add_solve("all_CDME32_vs_NONREC_2X", "CDME32_ROBUST", "NONREC_CM_2X", pos_tids)
    add_solve("all_CDME32_vs_NAIVE_L2", "CDME32_ROBUST", "NAIVE_L2", pos_tids)
    add_ops("ops_CDME32_vs_HAND_ROBUST", "CDME32_ROBUST", "O2_HAND_ROBUST_STATIC", all_tids)

    holm = holm_bonferroni(pvals)
    for k, hp in holm.items():
        paired[k]["p_holm"] = hp

    # =========================================================================
    # Strict Preregistered Hypothesis Evaluation (H1..H8)
    # =========================================================================
    c32 = clean_summ["CDME32_CLEAN"]
    r32 = rob_summ["CDME32_ROBUST"]
    rhr = rob_summ["O2_HAND_ROBUST_STATIC"]

    h1 = (
        c32["pos_rate"] >= 0.98
        and c32["total_fp"] == 0
        and v2_clean_evo["meta_ops"] <= 0.65 * v1_evo["meta_ops"]
        and v2_c_amort <= 0.85 * hq_c_amort
        and v2_c_amort <= 0.90 * hb_c_amort
        and v2_c_amort <= 0.88 * v1_c_amort
    )
    h2 = (
        r32["by_family"]["R2_BYZANTINE_20"]["rate"] >= 0.90
        and rob_summ["META3_V1_PREVGEN"]["by_family"]["R2_BYZANTINE_20"]["rate"] <= 0.15
        and rob_summ["O2_NOISE_ONLY"]["by_family"]["R2_BYZANTINE_20"]["rate"] <= 0.15
        and paired["byz_CDME32_vs_META3_V1"]["p_holm"] < 0.001
        and paired["byz_CDME32_vs_NOISE_ONLY"]["p_holm"] < 0.001
    )
    h3 = (
        r32["by_family"]["R3_BOUNDED_NOISE"]["rate"] >= 0.90
        and rob_summ["META3_V1_PREVGEN"]["by_family"]["R3_BOUNDED_NOISE"]["rate"] <= 0.15
        and rob_summ["O2_BYZ_ONLY"]["by_family"]["R3_BOUNDED_NOISE"]["rate"] <= 0.15
        and paired["noise_CDME32_vs_META3_V1"]["p_holm"] < 0.001
        and paired["noise_CDME32_vs_BYZ_ONLY"]["p_holm"] < 0.001
    )
    h4 = (
        r32["pos_rate"] >= rhr["pos_rate"] - 0.02
        and r32["mean_ops_all"] <= 0.72 * rhr["mean_ops_all"]
        and paired["ops_CDME32_vs_HAND_ROBUST"]["p_holm"] < 0.001
        and (r32["pos_rate"] - rob_summ["NONREC_CM_2X"]["pos_rate"]) >= 0.40
        and (r32["pos_rate"] - rob_summ["NAIVE_L2"]["pos_rate"]) >= 0.40
    )

    g_acc = (
        c32["total_accepted"]
        + r32["total_accepted"]
        + repl_summ["CDME32_ROBUST"]["total_accepted"]
        + sum(cross_res[d]["summary"]["CDME32_COLD_EVOLVED"]["total_accepted"] for d in ("graphs", "matrices", "strings"))
    )
    g_fp = (
        c32["total_fp"]
        + r32["total_fp"]
        + repl_summ["CDME32_ROBUST"]["total_fp"]
        + sum(cross_res[d]["summary"]["CDME32_COLD_EVOLVED"]["total_fp"] for d in ("graphs", "matrices", "strings"))
    )
    h5 = (
        r32["neg_fp"] <= 1
        and (rob_summ["NAIVE_L2"]["neg_fp"] / max(1, rob_summ["NAIVE_L2"]["neg_n"])) >= 0.25
        and (g_fp / max(1, g_acc)) <= 0.01
        and cp_upper(g_fp, g_acc, 0.05) <= 0.02
    )
    h6 = (
        r32["pos_rate"] >= 0.90
        and rob_summ["CDME32_L2_NBC"]["pos_rate"] >= 0.90
        and rob_summ["CDME32_L3_BCN"]["pos_rate"] >= 0.90
    )
    h7 = all(
        cross_res[d]["summary"]["CDME32_COLD_EVOLVED"]["pos_rate"] >= 0.90
        and cross_res[d]["summary"]["CDME32_COLD_EVOLVED"]["mean_ops_all"] < cross_res[d]["summary"]["O2_HAND_ROBUST_STATIC"]["mean_ops_all"]
        for d in ("graphs", "matrices", "strings")
    )
    h8 = (
        repl_summ["CDME32_ROBUST"]["pos_rate"] >= 0.90
        and repl_summ["CDME32_ROBUST"]["neg_fp"] <= 1
        and repl_summ["CDME32_ROBUST"]["mean_ops_all"] <= 0.72 * repl_summ["O2_HAND_ROBUST_STATIC"]["mean_ops_all"]
    )

    flags = {
        "H1_CLOSE_META3_1_H4_AMORTIZATION_GATE": h1,
        "H2_BYZANTINE_20_BREAKTHROUGH": h2,
        "H3_BOUNDED_NOISE_DENOISING_BREAKTHROUGH": h3,
        "H4_ROBUST_EFFICIENCY_VS_HUMAN_STATIC_AND_NONREC": h4,
        "H5_SPECIFICITY_AND_ZERO_HALLUCINATION_VS_NAIVE_L2": h5,
        "H6_MULTI_LINEAGE_ROBUST_CONVERGENCE": h6,
        "H7_FOUR_DOMAIN_CROSS_STRUCTURE_TRANSFER": h7,
        "H8_FRESH_SEED_REPLICATION": h8,
    }
    if all(flags.values()):
        verdict = "CDME32_ROBUST_STREAMING_SUPPORTED"
    elif h1 and h2 and h3 and h5:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    total_ops = (
        sum(r["ops"] for r in clean_rows)
        + sum(r["ops"] for r in rob_rows)
        + sum(r["ops"] for r in repl_rows)
        + sum(sum(r["ops"] for r in rl) for rl in cross_rows_all.values())
        + v1_evo["meta_ops"] + v2_clean_evo["meta_ops"] + hq_clean_meta + hb_clean_meta
        + sum(lr["meta_ops"] for lr in rob_lineage_recs.values())
        + hr_meta + byz_meta + ns_meta + cross_meta_ops
    )
    assert total_ops <= COMPUTE_CAP, f"Exceeded cap: {total_ops}"
    wall_s = round(time.time() - t0, 2)

    (OUT / "META3_2_TASKS.json").write_text(json.dumps({
        "schema": "cain42.rsi_meta3_2.tasks.v1",
        "clean_sequences": clean_tasks,
        "robust_sequences": rob_tasks,
        "replication_sequences": repl_tasks,
        "protected_graphs": cross_tasks_all["graphs"],
        "protected_matrices": cross_tasks_all["matrices"],
        "protected_strings": cross_tasks_all["strings"],
    }, separators=(",", ":")) + "\n")

    (OUT / "META3_2_ROWS.json").write_text(json.dumps({
        "schema": "cain42.rsi_meta3_2.rows.v1",
        "clean_sequences": clean_rows,
        "robust_sequences": rob_rows,
        "replication_sequences": repl_rows,
        "protected_graphs": cross_rows_all["graphs"],
        "protected_matrices": cross_rows_all["matrices"],
        "protected_strings": cross_rows_all["strings"],
    }, separators=(",", ":")) + "\n")

    res_out = {
        "schema": "cain42.rsi_meta3_2.results.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS_LINE,
        "study_id": STUDY_ID_V2,
        "prereg_sha256": sha256_file(pre_path),
        "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_seconds": wall_s,
        "total_charged_ops": total_ops,
        "compute_cap_ops": COMPUTE_CAP,
        "model_calls": 0,
        "external_replications": 0,
        "verdict": verdict,
        "flags": flags,
        "module_a_h4_amortization_closure": {
            "clean_summary": clean_summ,
            "CDME32_CLEAN_meta_ops": v2_clean_evo["meta_ops"],
            "META3_V1_PREVGEN_meta_ops": v1_evo["meta_ops"],
            "O2_HAND_CLEAN_QAB_meta_ops": hq_clean_meta,
            "O2_HAND_CLEAN_BQA_meta_ops": hb_clean_meta,
            "meta_ops_ratio_v2_over_v1": round(v2_clean_evo["meta_ops"] / max(1, v1_evo["meta_ops"]), 4),
            "CDME32_CLEAN_amort_192": round(v2_c_amort, 1),
            "META3_V1_PREVGEN_amort_192": round(v1_c_amort, 1),
            "O2_HAND_CLEAN_QAB_amort_192": round(hq_c_amort, 1),
            "O2_HAND_CLEAN_BQA_amort_192": round(hb_c_amort, 1),
            "amort_ratio_vs_QAB": round(v2_c_amort / max(1e-9, hq_c_amort), 4),
            "amort_ratio_vs_BQA": round(v2_c_amort / max(1e-9, hb_c_amort), 4),
            "amort_ratio_vs_V1": round(v2_c_amort / max(1e-9, v1_c_amort), 4),
        },
        "global_cdme32_soundness": {
            "accepted": g_acc,
            "fp": g_fp,
            "fp_rate": round(g_fp / max(1, g_acc), 6),
            "cp95_upper": round(cp_upper(g_fp, g_acc, 0.05), 6),
        },
        "paired_statistics": paired,
        "robust_lineages": rob_lineage_recs,
        "robust_sequences_summary": rob_summ,
        "robust_replication_summary": repl_summ,
        "cross_domain_transfer": cross_res,
    }
    (OUT / "META3_2_RESULTS.json").write_text(json.dumps(res_out, indent=1) + "\n")

    print(f"\n=== RSI-META3-2 CONFIRMATORY COMPLETE ({wall_s}s, {total_ops:,} ops) ===")
    print(f"VERDICT: {verdict}")
    for k, v in flags.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print("\n--- Module A: Closing META3-1's Failed H4 Amortization Gate (N=192 Clean Tasks) ---")
    print(f"  META3_V1_PREVGEN  deploy={clean_summ['META3_V1_PREVGEN']['mean_ops_all']:.1f} meta={v1_evo['meta_ops']:,} amort={v1_c_amort:.1f}")
    print(f"  CDME32_CLEAN      deploy={c32['mean_ops_all']:.1f} meta={v2_clean_evo['meta_ops']:,} amort={v2_c_amort:.1f} ({v2_c_amort/hq_c_amort:.3f}x QAB, {v2_c_amort/hb_c_amort:.3f}x BQA, {v2_c_amort/v1_c_amort:.3f}x V1)")
    print(f"  O2_HAND_CLEAN_QAB deploy={clean_summ['O2_HAND_CLEAN_QAB']['mean_ops_all']:.1f} meta={hq_clean_meta:,} amort={hq_c_amort:.1f}")
    print(f"  O2_HAND_CLEAN_BQA deploy={clean_summ['O2_HAND_CLEAN_BQA']['mean_ops_all']:.1f} meta={hb_clean_meta:,} amort={hb_c_amort:.1f}")

    print("\n--- Module B: Domain A Robust Summary (16 seeds x 14 = 224 tasks) ---")
    print(f"{'ARM':<22} {'POS':>7} {'CLEAN':>7} {'BYZ20':>7} {'NOISE':>7} {'NEG_FP':>6} {'TOT_FP':>6} {'OPS':>9}")
    for arm, d in rob_summ.items():
        bf = d["by_family"]
        print(f"{arm:<22} {d['pos_rate']:>7.4f} "
              f"{bf['R1_CLEAN_COMP']['rate']:>7.3f} "
              f"{bf['R2_BYZANTINE_20']['rate']:>7.3f} "
              f"{bf['R3_BOUNDED_NOISE']['rate']:>7.3f} "
              f"{d['neg_fp']:>6d} {d['total_fp']:>6d} {d['mean_ops_all']:>9.1f}")
    print(f"\nGlobal CDME32 soundness: {g_fp}/{g_acc} FP (CP95 upper={res_out['global_cdme32_soundness']['cp95_upper']})")
    print("\n--- Cross-Domain Transfer (Graphs, Matrices, Strings) ---")
    for dname in ("graphs", "matrices", "strings"):
        cs = cross_res[dname]["summary"]
        print(f"  {dname.upper():<10} COLD={cs['CDME32_COLD_EVOLVED']['pos_rate']:.4f} (fp={cs['CDME32_COLD_EVOLVED']['total_fp']}, ops={cs['CDME32_COLD_EVOLVED']['mean_ops_all']:.1f}) "
              f"| HAND_ROB={cs['O2_HAND_ROBUST_STATIC']['pos_rate']:.4f} (ops={cs['O2_HAND_ROBUST_STATIC']['mean_ops_all']:.1f}) "
              f"| CLEAN_ONLY={cs['O2_HAND_CLEAN_ONLY']['pos_rate']:.4f}")
    return 0


def run_falsify() -> int:
    res = json.loads((OUT / "META3_2_RESULTS.json").read_text())
    tasks = json.loads((OUT / "META3_2_TASKS.json").read_text())
    seq = DOMAINS_V2["sequences"]
    base_pool = seq.base_degree2_pool()

    lr = res["robust_lineages"]["L1_CBN"]
    fg = lr["final_genome"]
    genome = AlgoGenomeV2(
        name=fg["name"], ops_enabled=tuple(fg["ops_enabled"]),
        ood_probe_mode=fg["ood_probe_mode"], memory_policy=fg["memory_policy"],
        router_table=tuple((k, tuple(v)) for k, v in fg["router_table"].items()),
    )
    pool = base_pool + [tuple(t.split("*")) for t in lr["final_promoted"]]
    sub = tasks["robust_sequences"][:112]  # 8 seeds x 14 tasks

    # 1. Label shuffle control (permute visible outputs -> must drop to 0 solved, 0 FP!)
    rng = random.Random(20261214)
    shuf_t = []
    for t in sub:
        t2 = dict(t)
        xs = [x for x, _ in t["visible"]]
        ys = [y for _, y in t["visible"]]
        rng.shuffle(ys)
        t2["visible"] = list(zip(xs, ys))
        shuf_t.append(t2)
    shuf_r = eval_arm_v2(seq, "SHUF", shuf_t, genome, pool)

    # 2. Extreme Byzantine breakdown boundary (40% corrupted labels -> exceeds 30% quorum margin, MUST fail honestly!)
    from cain.meta_evo_v10.meta3_v2_robust_streaming import build_task_v2, domain_roles_v2
    r_roles = domain_roles_v2("sequences")
    byz40_tasks = []
    for i in range(16):
        t = build_task_v2(f"byz40_{i}", seq, "BYZ_40_STRESS", rng, {"kind": "mono", "factors": list(r_roles["f1"])}, noise_regime="clean")
        # Manually corrupt 10 of 24 points (41.7% > 30% quorum tolerance!)
        vis = list(t["visible"])
        for idx in rng.sample(range(len(vis)), 10):
            vis[idx] = (vis[idx][0], vis[idx][1] + rng.randint(1000, 50000))
        t["visible"] = vis
        t["noise_regime"] = "byzantine_40"
        byz40_tasks.append(t)
    byz40_r = eval_arm_v2(seq, "BYZ40", byz40_tasks, genome, pool)

    # 3. Noise beyond delta_cap breakdown boundary (eps in {-10, +10} > delta_cap=3 -> MUST fail honestly without FP!)
    noise10_tasks = []
    for i in range(16):
        t = build_task_v2(f"ns10_{i}", seq, "NOISE_10_STRESS", rng, {"kind": "mono", "factors": list(r_roles["n8"])}, noise_regime="clean")
        t["visible"] = [(x, y + rng.choice((-10, 10))) for x, y in t["visible"]]
        t["noise_regime"] = "noise_10"
        noise10_tasks.append(t)
    ns10_r = eval_arm_v2(seq, "NS10", noise10_tasks, genome, pool)

    # 4. Router reversal ablation on robust tasks
    rev_rt = tuple((k, tuple(["DIRECT"] + list(reversed([o for o in v if o != "DIRECT"])))) for k, v in genome.router_table)
    rev_g = AlgoGenomeV2("REV", genome.ops_enabled, genome.ood_probe_mode, genome.memory_policy, rev_rt)
    orig_r = eval_arm_v2(seq, "ORIG", sub, genome, pool)
    rev_r = eval_arm_v2(seq, "REV", sub, rev_g, pool)

    # 5. Byzantine OOD twin probe ablation
    byz_twins = [t for t in tasks["robust_sequences"] if t["task_id"].endswith("_B_tw")]
    np_g = AlgoGenomeV2("NP", genome.ops_enabled, "NONE", genome.memory_policy, genome.router_table)
    tw_with = eval_arm_v2(seq, "TW_WITH", byz_twins, genome, pool)
    tw_no = eval_arm_v2(seq, "TW_NO", byz_twins, np_g, pool)

    fout = {
        "schema": "cain42.rsi_meta3_2.falsification.v1",
        "status_line": STATUS_LINE,
        "label_shuffle": {
            "solved": sum(1 for r in shuf_r if r["solved"]),
            "fp": sum(1 for r in shuf_r if r["fp"]),
            "n": len(shuf_r),
        },
        "byzantine_40pct_boundary_breakdown": {
            "solved": sum(1 for r in byz40_r if r["solved"]),
            "fp": sum(1 for r in byz40_r if r["fp"]),
            "n": len(byz40_r),
            "note": "Predicted boundary failure: 41.7% corruption exceeds 70% exact-inlier quorum tolerance.",
        },
        "noise_10_boundary_breakdown": {
            "solved": sum(1 for r in ns10_r if r["solved"]),
            "fp": sum(1 for r in ns10_r if r["fp"]),
            "n": len(ns10_r),
            "note": "Predicted boundary failure: |eps|=10 exceeds delta_cap=3; refuses cleanly with 0 FP.",
        },
        "router_reversal_ablation": {
            "orig_mean_ops": round(st.mean(r["ops"] for r in orig_r), 1),
            "rev_mean_ops": round(st.mean(r["ops"] for r in rev_r), 1),
            "inflation_ratio": round(st.mean(r["ops"] for r in rev_r) / max(1.0, st.mean(r["ops"] for r in orig_r)), 3),
        },
        "byzantine_ood_twin_probe_ablation": {
            "n": len(byz_twins),
            "with_probe_solve": sum(1 for r in tw_with if r["solved"]),
            "with_probe_fp": sum(1 for r in tw_with if r["fp"]),
            "no_probe_solve": sum(1 for r in tw_no if r["solved"]),
            "no_probe_fp": sum(1 for r in tw_no if r["fp"]),
        },
    }
    (OUT / "META3_2_FALSIFICATION.json").write_text(json.dumps(fout, indent=1) + "\n")
    print(json.dumps(fout, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("pilot", "freeze", "confirm", "falsify"), required=True)
    a = ap.parse_args()
    return {"pilot": run_pilot, "freeze": run_freeze, "confirm": run_confirm, "falsify": run_falsify}[a.mode]()


if __name__ == "__main__":
    sys.exit(main())
