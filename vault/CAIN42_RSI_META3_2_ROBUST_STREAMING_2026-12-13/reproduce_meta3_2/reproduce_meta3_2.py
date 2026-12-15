#!/usr/bin/env python3
"""Self-contained, zero-CAIN-import standalone reproduction script for RSI-META3-2 (CDME-3.2).

Pure Python 3 stdlib only (tested under `python3 -I` isolated mode).
Reproduces:
  1. Module A (H1): Closing RSI-META3-1's failed H4 amortization gate (CDME-3.2 streaming vs
     META3-1 prev-gen and O2_HAND_CLEAN_QAB/BQA on N=192 clean tasks).
  2. Module B (H2-H5): Clean + Byzantine-20% + Bounded-Noise-2 + Adversarial Negative Controls
     on Domain A (Sequences) vs META3-1 prev-gen, O2_BYZ_ONLY, O2_NOISE_ONLY, NAIVE_L2, and
     O2_HAND_ROBUST_STATIC.
  3. Module D (H7): Cold-start Gen0->Gen3 evolution across Weighted Graphs, 2D Matrices,
     and Alphanumeric Strings.

Usage:
  python3 -I reproduce_meta3_2.py                  # exact frozen drand seeds
  python3 -I reproduce_meta3_2.py --fresh-seed 42  # independent fresh seeds
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import statistics as st
import sys
import time
import types
from collections import Counter
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# Wire minimal local package shim so bundled modules resolve without importing repo `cain.*`
pkg_cain = types.ModuleType("cain")
pkg_v10 = types.ModuleType("cain.meta_evo_v10")
sys.modules["cain"] = pkg_cain
sys.modules["cain.meta_evo_v10"] = pkg_v10

import cdme3_v1_engine as v1  # noqa: E402
sys.modules["cain.meta_evo_v10.meta3_causal_discovery"] = v1
import cdme3_v2_engine as v2  # noqa: E402


def load_seeds(fresh: int | None) -> dict[str, list[int]]:
    if fresh is None:
        return json.loads((HERE / "frozen_seeds.json").read_text())
    rng = random.Random(fresh)
    return {
        "clean_disc": [rng.randint(100_000, 199_999)],
        "clean_confirm": [rng.randint(200_000, 299_999) for _ in range(16)],
        "rob_disc_lineages": [rng.randint(300_000, 399_999) for _ in range(3)],
        "rob_confirm_seq": [rng.randint(400_000, 499_999) for _ in range(16)],
        "rob_graphs": [rng.randint(500_000, 599_999) for _ in range(10)],
        "rob_matrices": [rng.randint(600_000, 699_999) for _ in range(10)],
        "rob_strings": [rng.randint(700_000, 799_999) for _ in range(10)],
    }


def build_hp(dom: Any, g: Any, streams: Any) -> tuple[list[tuple[str, ...]], int]:
    bp = dom.base_degree2_pool()
    prom: list[tuple[str, ...]] = []
    usage: Counter[tuple[str, ...]] = Counter()
    mops = 0
    for tr, _ in streams:
        nt = []
        for t in tr:
            r = v2.solve_with_genome_v2(dom, g, v1.strip_hidden(t), bp + prom)
            mops += r["ops"]["total_ops"]
            vok, hok = v2.verify_hidden_v2(dom, r["ast"], t)
            if r["ast"] is not None and vok and hok:
                for m in v1.extract_monomials_from_ast(r["ast"]):
                    usage[m] += 1
                    nt.append(m)
        prom = v1.update_memory_pool(bp, prom, usage, nt, g.memory_policy)
    return bp + prom, mops


def eval_set(dom: Any, mode: str, tasks: list[dict[str, Any]], g: Any, pool: list[tuple[str, ...]], neg_fam: str) -> dict[str, Any]:
    pos_k = pos_n = fp = neg_fp = ops = 0
    byz_k = byz_n = ns_k = ns_n = 0
    for t in tasks:
        st_t = v1.strip_hidden(t)
        if mode == "V1":
            r = v1.solve_with_genome(dom, g, st_t, pool)
        elif mode == "L2":
            r = v2.solve_naive_l2_baseline(dom, st_t, pool)
        else:
            r = v2.solve_with_genome_v2(dom, g, st_t, pool)
        vok, hok = v2.verify_hidden_v2(dom, r["ast"], t)
        ok = bool(r["ast"] is not None and vok and hok)
        is_fp = bool(r["ast"] is not None and not ok)
        ops += r["ops"]["total_ops"]
        if is_fp:
            fp += 1
            if t["family"] == neg_fam:
                neg_fp += 1
        if t["family"] != neg_fam:
            pos_n += 1
            if ok:
                pos_k += 1
        if t["family"] == "R2_BYZANTINE_20":
            byz_n += 1
            if ok:
                byz_k += 1
        if t["family"] == "R3_BOUNDED_NOISE":
            ns_n += 1
            if ok:
                ns_k += 1
    out: dict[str, Any] = {
        "pos_solve": round(pos_k / max(1, pos_n), 4),
        "fp": fp, "neg_fp": neg_fp,
        "mean_ops": round(ops / max(1, len(tasks)), 1),
        "total_ops": ops,
    }
    if byz_n:
        out["byz20_solve"] = round(byz_k / byz_n, 4)
    if ns_n:
        out["noise2_solve"] = round(ns_k / ns_n, 4)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh-seed", type=int, default=None)
    a = ap.parse_args()
    t0 = time.time()
    seeds = load_seeds(a.fresh_seed)

    seq = v2.DOMAINS_V2["sequences"]
    bp = seq.base_degree2_pool()

    # Module A: H4 amortization closure
    cs = v1.build_discovery_streams(seq, seeds["clean_disc"][0], "L1_MABO")
    v1_e = v1.evolve_cdme3_lineage(seq, cs, "V1_L1")
    v2_c = v2.evolve_cdme3_v2_lineage(seq, cs, "V2_CLEAN", enable_robust_proposals=False)
    hq_p, hq_m = build_hp(seq, v2.BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], cs)
    ct = [t for s in seeds["clean_confirm"] for t in v1.build_confirmatory_suite(seq, s)]
    r_v1c = eval_set(seq, "V1", ct, v1_e["final_genome"], bp + v1_e["final_promoted"], "F6_NEG_CONTROL")
    r_v2c = eval_set(seq, "V2", ct, v2_c["final_genome"], bp + v2_c["final_promoted"], "F6_NEG_CONTROL")
    r_hqc = eval_set(seq, "V2", ct, v2.BASELINE_GENOMES_V2["O2_HAND_CLEAN_QAB"], hq_p, "F6_NEG_CONTROL")

    # Module B: Robust Domain A
    rs = v2.build_robust_discovery_streams(seq, seeds["rob_disc_lineages"][0], "L1_CBN")
    v2_r = v2.evolve_cdme3_v2_lineage(seq, rs, "L1_CBN", enable_robust_proposals=True)
    hr_p, _ = build_hp(seq, v2.BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], rs)
    rt = [t for s in seeds["rob_confirm_seq"] for t in v2.build_robust_confirmatory_suite(seq, s)]
    r_v2r = eval_set(seq, "V2", rt, v2_r["final_genome"], bp + v2_r["final_promoted"], "R4_NEG_CONTROL")
    r_hrr = eval_set(seq, "V2", rt, v2.BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], hr_p, "R4_NEG_CONTROL")
    r_v1r = eval_set(seq, "V1", rt, v1_e["final_genome"], bp + v1_e["final_promoted"], "R4_NEG_CONTROL")
    r_l2r = eval_set(seq, "L2", rt, None, bp + v2_r["final_promoted"], "R4_NEG_CONTROL")

    # Module D: Graphs, Matrices, Strings
    cross = {}
    for dn, sk in (("graphs", "rob_graphs"), ("matrices", "rob_matrices"), ("strings", "rob_strings")):
        dom = v2.DOMAINS_V2[dn]
        db = dom.base_degree2_pool()
        dt = [t for s in seeds[sk] for t in v2.build_robust_confirmatory_suite(dom, s)]
        ds = v2.build_robust_discovery_streams(dom, seeds[sk][0] + 55555, "L1_CBN")
        de = v2.evolve_cdme3_v2_lineage(dom, ds, f"COLD_{dn.upper()}", enable_robust_proposals=True)
        dhp, _ = build_hp(dom, v2.BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], ds)
        cross[dn] = {
            "CDME32_COLD": eval_set(dom, "V2", dt, de["final_genome"], db + de["final_promoted"], "R4_NEG_CONTROL"),
            "O2_HAND_ROBUST": eval_set(dom, "V2", dt, v2.BASELINE_GENOMES_V2["O2_HAND_ROBUST_STATIC"], dhp, "R4_NEG_CONTROL"),
        }

    print(json.dumps({
        "mode": "FROZEN_DRAND_SEEDS" if a.fresh_seed is None else f"FRESH_SEED({a.fresh_seed})",
        "status_line": v1.STATUS_LINE,
        "wall_seconds": round(time.time() - t0, 2),
        "module_a_amort_192": {
            "CDME32_CLEAN": round((r_v2c["total_ops"] + v2_c["meta_ops"]) / len(ct), 1),
            "META3_V1_PREVGEN": round((r_v1c["total_ops"] + v1_e["meta_ops"]) / len(ct), 1),
            "O2_HAND_CLEAN_QAB": round((r_hqc["total_ops"] + hq_m) / len(ct), 1),
            "CDME32_meta_ops": v2_c["meta_ops"],
            "V1_meta_ops": v1_e["meta_ops"],
        },
        "module_b_robust_seq": {
            "CDME32_ROBUST": r_v2r,
            "O2_HAND_ROBUST_STATIC": r_hrr,
            "META3_V1_PREVGEN": r_v1r,
            "NAIVE_L2": r_l2r,
        },
        "module_d_cross_domain": cross,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
