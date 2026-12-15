#!/usr/bin/env python3
"""Standalone, zero-CAIN external reproduction driver for RSI-HOE-2.

Dependencies: Python 3.10+ standard library ONLY (no pip installs, no CAIN imports).
Runs cleanly under `python3 -I` from any directory.

Usage:
  python3 -I repro_hoe2.py                        # 2-lineage quick reproduction (~35s, frozen drand seeds)
  python3 -I repro_hoe2.py --lineages 8           # full 8-lineage exact replay (~4 min)
  python3 -I repro_hoe2.py --fresh-seed 20261215  # fresh-seed independent replication

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import statistics as st
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from hoe_domains import STATUS, generate_domain_split
from hoe_scientist_v1 import (
    FROZEN_G1_SECOND_ORDER_SPEC,
    GEN0_WEAK_SPEC,
    HUMAN_STATIC_SPEC,
    DomainLibrary,
    ImproverSpec,
    ThirdOrderMetaScientist,
)
from hoe_scientist_v2 import EpistaticMetaScientist, evolve_hoe1_on_v2, run_improver_v2

COUNTS_MIXED = {"D2": 4, "DEEP": 4, "MASQ": 4, "SHIFT": 2, "UNSOLVABLE": 2}
COUNTS_CLEAN = {"D2": 4, "DEEP": 4, "MASQ": 0, "SHIFT": 4, "UNSOLVABLE": 2}
CAP = 4800


def derive_seed(seed_tag: str, label: str, idx: int) -> int:
    h = hashlib.sha256(f"RSI-HOE-2-EXT|{seed_tag}|{label}|{idx}".encode()).digest()
    return int.from_bytes(h[:4], "big") % (2**31 - 1)


def exact_mcnemar_p(a: list[bool], b: list[bool]) -> tuple[int, int, float]:
    w = sum(1 for x, y in zip(a, b) if x and not y)
    l = sum(1 for x, y in zip(a, b) if y and not x)
    n = w + l
    if n == 0:
        return w, l, 1.0
    lo = min(w, l)
    tail = sum(
        math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2.0))
        for i in range(lo + 1)
    )
    return w, l, min(1.0, 2.0 * tail)


def run_lineage(idx: int, seeds: dict[str, int]) -> dict[str, dict]:
    lid = f"L{idx}"
    seq_dev = generate_domain_split("SEQ", seeds["seq_dev"], f"{lid}_seq_dev", COUNTS_MIXED)
    seq_cln = generate_domain_split("SEQ", seeds["seq_cln"], f"{lid}_seq_cln", COUNTS_CLEAN)
    gra_dev = generate_domain_split("GRAPH", seeds["gra_dev"], f"{lid}_gra_dev", COUNTS_MIXED)
    gra_cln = generate_domain_split("GRAPH", seeds["gra_cln"], f"{lid}_gra_cln", COUNTS_CLEAN)
    grd_dev = generate_domain_split("GRID", seeds["grd_dev"], f"{lid}_grd_dev", COUNTS_MIXED)
    grd_hld = generate_domain_split("GRID", seeds["grd_hld"], f"{lid}_grd_hld", COUNTS_MIXED)
    int_dev = generate_domain_split("INTERVAL", seeds["int_dev"], f"{lid}_int_dev", COUNTS_MIXED)
    int_hld = generate_domain_split("INTERVAL", seeds["int_hld"], f"{lid}_int_hld", COUNTS_MIXED)
    base_rng = seeds["meta_rng"]

    out: dict[str, dict] = {}

    # Fixed HUMAN_STATIC
    hs_b, hs_fp, hs_ops = [], 0, []
    for dk, dv, hd in (("GRID", grd_dev, grd_hld), ("INTERVAL", int_dev, int_hld)):
        _, lib = run_improver_v2(dv, HUMAN_STATIC_SPEC, budget_cap=CAP, allow_learning=True, rng_seed=base_rng + 11)
        r, _ = run_improver_v2(hd, HUMAN_STATIC_SPEC, initial_lib=lib, budget_cap=CAP, allow_learning=False, rng_seed=base_rng + 29)
        hs_ops.append(r.mean_ops)
        hs_fp += sum(int(x["false_positive"]) for x in r.per_task_rows)
        hs_b.extend(bool(x["hidden_correct"]) for x in r.per_task_rows if x["is_solvable"])
    out["HUMAN_STATIC"] = {"bools": hs_b, "fp": hs_fp, "mean_ops": st.mean(hs_ops)}

    # FROZEN_META_CAL & THIRD_ORDER_ADDITIVE_HOE1
    for aname, mode, ac in (("FROZEN_META_CAL", "frozen_calibrated", False), ("THIRD_ORDER_ADDITIVE_HOE1", "adaptive", True)):
        ms = ThirdOrderMetaScientist(mode=mode, rng_seed=base_rng + 1009, allow_cross_combinators=ac)
        for dtasks, ngen, off, expb in ((seq_dev, 3, 100, 0.25), (seq_cln, 2, 150, 0.20), (gra_dev, 3, 200, 0.15), (gra_cln, 2, 250, 0.15)):
            evolve_hoe1_on_v2(ms, lid, dtasks, GEN0_WEAK_SPEC, budget_cap=CAP, n_generations=ngen, candidates_per_gen=4, seed_offset=base_rng + off, explore_bonus=expb, online_update=True)
        ab, afp, aops = [], 0, []
        for dv, hd, off in ((grd_dev, grd_hld, 300), (int_dev, int_hld, 400)):
            ep = evolve_hoe1_on_v2(ms, lid, dv, GEN0_WEAK_SPEC, budget_cap=CAP, n_generations=2, candidates_per_gen=3, seed_offset=base_rng + off)
            r, _ = run_improver_v2(hd, ep["final_spec"], initial_lib=ep["final_lib"], budget_cap=CAP, allow_learning=False, rng_seed=base_rng + off + 50)
            aops.append(r.mean_ops)
            afp += sum(int(x["false_positive"]) for x in r.per_task_rows)
            ab.extend(bool(x["hidden_correct"]) for x in r.per_task_rows if x["is_solvable"])
        out[aname] = {"bools": ab, "fp": afp, "mean_ops": st.mean(aops)}

    # SHUFFLED_EPISTATIC_CTRL & THIRD_ORDER_EPISTATIC_FULL
    for aname, shuf in (("SHUFFLED_EPISTATIC_CTRL", True), ("THIRD_ORDER_EPISTATIC_FULL", False)):
        ems = EpistaticMetaScientist(rng_seed=base_rng + 2027, allow_cross_combinators=True, shuffle_outcomes=shuf)
        for dtasks, ngen, off in ((seq_dev, 3, 100), (seq_cln, 2, 150), (gra_dev, 3, 200), (gra_cln, 2, 250)):
            ems.evolve_on_domain(lid, dtasks, GEN0_WEAK_SPEC, budget_cap=CAP, n_generations=ngen, candidates_per_gen=4, seed_offset=base_rng + off, is_training=True)
        ab, afp, aops, lggx = [], 0, [], 0
        for dv, hd, off in ((grd_dev, grd_hld, 300), (int_dev, int_hld, 400)):
            ep = ems.evolve_on_domain(lid, dv, GEN0_WEAK_SPEC, budget_cap=CAP, n_generations=2, candidates_per_gen=3, seed_offset=base_rng + off, is_training=False)
            if ep["final_spec"].abstraction_mode == "lgg_cross":
                lggx += 1
            r, _ = run_improver_v2(hd, ep["final_spec"], initial_lib=ep["final_lib"], budget_cap=CAP, allow_learning=False, rng_seed=base_rng + off + 50)
            aops.append(r.mean_ops)
            afp += sum(int(x["false_positive"]) for x in r.per_task_rows)
            ab.extend(bool(x["hidden_correct"]) for x in r.per_task_rows if x["is_solvable"])
        out[aname] = {"bools": ab, "fp": afp, "mean_ops": st.mean(aops), "lgg_cross_episodes": lggx}

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lineages", type=int, default=2, help="Number of lineages (default 2, max 8 for frozen)")
    ap.add_argument("--fresh-seed", type=str, default=None, help="Optional fresh seed tag for independent replication")
    args = ap.parse_args()

    t0 = time.time()
    print(f"RSI-HOE-2 Standalone External Reproduction Kit | {STATUS}")
    if args.fresh_seed is not None:
        seeds_list = [
            {lbl: derive_seed(args.fresh_seed, lbl, i) for lbl in ("seq_dev", "seq_cln", "gra_dev", "gra_cln", "grd_dev", "grd_hld", "int_dev", "int_hld", "meta_rng")}
            for i in range(args.lineages)
        ]
        mode_lbl = f"fresh_seed={args.fresh_seed}"
    else:
        frozen = json.loads((HERE / "frozen_seeds.json").read_text())
        seeds_list = frozen["lineage_seeds"][: args.lineages]
        mode_lbl = f"frozen_drand_round={frozen['drand_round']}"

    arms = ("HUMAN_STATIC", "FROZEN_META_CAL", "SHUFFLED_EPISTATIC_CTRL", "THIRD_ORDER_ADDITIVE_HOE1", "THIRD_ORDER_EPISTATIC_FULL")
    agg = {a: {"bools": [], "fp": 0, "ops": [], "lggx": 0} for a in arms}
    for i, s in enumerate(seeds_list):
        tl = time.time()
        res = run_lineage(i, s)
        for a in arms:
            agg[a]["bools"].extend(res[a]["bools"])
            agg[a]["fp"] += res[a]["fp"]
            agg[a]["ops"].append(res[a]["mean_ops"])
            agg[a]["lggx"] += res[a].get("lgg_cross_episodes", 0)
        ef_r = sum(res["THIRD_ORDER_EPISTATIC_FULL"]["bools"]) / len(res["THIRD_ORDER_EPISTATIC_FULL"]["bools"])
        ad_r = sum(res["THIRD_ORDER_ADDITIVE_HOE1"]["bools"]) / len(res["THIRD_ORDER_ADDITIVE_HOE1"]["bools"])
        print(f"  L{i} ({time.time()-tl:.1f}s): EPISTATIC={ef_r:.3f} vs ADDITIVE_HOE1={ad_r:.3f}", flush=True)

    print(f"\n=== Summary ({mode_lbl}, {args.lineages} lineages, n={len(agg['HUMAN_STATIC']['bools'])} protected solvable tasks) ===")
    for a in arms:
        k, n = sum(agg[a]["bools"]), len(agg[a]["bools"])
        print(f"  {a:28s} solve={k/n:.4f} ({k:3d}/{n}) fp={agg[a]['fp']:2d} ops={st.mean(agg[a]['ops']):6.1f}")
    ef_b = agg["THIRD_ORDER_EPISTATIC_FULL"]["bools"]
    for c in ("THIRD_ORDER_ADDITIVE_HOE1", "FROZEN_META_CAL", "SHUFFLED_EPISTATIC_CTRL", "HUMAN_STATIC"):
        w, l, p = exact_mcnemar_p(ef_b, agg[c]["bools"])
        print(f"  EPISTATIC vs {c:26s}: {w}W/{l}L (paired exact p={p:.3e})")
    print(f"Elapsed: {time.time()-t0:.1f}s | Note: running this locally does NOT count as external replication unless run by an unaffiliated third party.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
