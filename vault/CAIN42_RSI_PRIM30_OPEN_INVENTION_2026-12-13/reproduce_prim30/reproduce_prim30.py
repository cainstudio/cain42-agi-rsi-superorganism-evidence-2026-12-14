#!/usr/bin/env python3
"""RSI-PRIM-30 standalone external reproduction kit.

Zero CAIN imports.  Python 3.10+ standard library only.  No network calls.

    python3 reproduce_prim30.py --frozen        # exact confirmatory seeds
    python3 reproduce_prim30.py --fresh-seed 20261214
    python3 reproduce_prim30.py --full          # all non-regime gates, 12 seeds

The frozen mode reproduces the Gate A/B/E/F/G/H/I numbers in PRIM30_REPORT.md.
Gate C/D (the online regime stream) is not bundled here because it needs the
regime module; its raw outcome matrix and controller metrics are verified by
../verify_prim30_offline.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from prim30_experiments import (  # noqa: E402
    exp_A, exp_B, exp_E, exp_F, exp_G, exp_H, exp_I,
)
from prim30_families import RESIDUAL_PARAMS, RESIDUAL_PARAMS_HELDOUT  # noqa: E402

CONFIRM_SEEDS = [770001, 770002, 770003, 770004, 770005, 770006,
                 770007, 770008, 770009, 770010, 770011, 770012]


def compact_A(summ):
    out = {}
    for fam, arms in summ.items():
        out[fam] = {a: {"solve": round(v["solve_rate"], 3),
                        "fp": v["false_positives"],
                        "ops": round(v["mean_ops"], 1)}
                    for a, v in arms.items()}
    return out


def compact_B(summ):
    return {fam: {a: round(v["solve_rate"], 3) for a, v in arms.items()}
            for fam, arms in summ.items()}


def compact_E(summ):
    return {tgt: {a: round(v["solve_rate"], 3) for a, v in arms.items()}
            for tgt, arms in summ.items()}


def compact_F(summ):
    return {task: {a: round(v["solve_rate"], 3) for a, v in arms.items()}
            for task, arms in summ.items()}


def compact_G(summ):
    return {tgt: {lin: {a: round(v["solve_rate"], 3) for a, v in arms.items()}
                  for lin, arms in libs.items()}
            for tgt, libs in summ.items()}


def compact_H(summ):
    return {fam: {a: {"solve": round(v["solve_rate"], 3),
                      "ops": round(v["mean_ops"], 1)}
                  for a, v in arms.items()}
            for fam, arms in summ.items()}


def compact_I(summ):
    return {fam: {a: round(v["solve_rate"], 3) for a, v in arms.items()}
            for fam, arms in summ.items()}


def run(seeds, tag):
    t0 = time.time()
    out = {"kit": "cain42.rsi_prim30.repro.v1", "mode": tag, "seeds": seeds}
    rows, s = exp_A(seeds)
    out["A_in"] = compact_A(s)
    rows, s = exp_A(seeds, params=RESIDUAL_PARAMS_HELDOUT, tag="heldout")
    out["A_out"] = compact_A(s)
    rows, s = exp_B(seeds)
    out["B"] = compact_B(s)
    rows, s = exp_E(seeds)
    out["E"] = compact_E(s)
    rows, s = exp_F(seeds)
    out["F"] = compact_F(s)
    rows, s = exp_G(seeds)
    out["G"] = compact_G(s)
    rows, s = exp_H(seeds)
    out["H"] = compact_H(s)
    rows, s = exp_I(seeds)
    out["I"] = compact_I(s)
    out["wall_seconds"] = time.time() - t0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frozen", action="store_true",
                    help="use the frozen confirmatory seeds")
    ap.add_argument("--fresh-seed", type=int, default=None,
                    help="single fresh seed stress test")
    ap.add_argument("--full", action="store_true",
                    help="run all non-regime gates on the 12 confirmatory seeds")
    args = ap.parse_args()
    if args.frozen or args.full:
        seeds = CONFIRM_SEEDS
        tag = "frozen"
    elif args.fresh_seed is not None:
        seeds = [args.fresh_seed]
        tag = f"fresh-{args.fresh_seed}"
    else:
        seeds = [20261214]
        tag = "default-fresh"
    res = run(seeds, tag)
    print(json.dumps(res, indent=1))
    print("\nExpected frozen reference (12 seeds):")
    print("  A: BRQ 1.000 on dense-constant/dense-linear/sparse; exact 0.000;")
    print("     permissive 48 false accepts; unmodelled BRQ 0.000 (0 FP).")
    print("  B: relation miner 1.000 on all 8 novel families; two-template 0.000.")
    print("  E: recursive library 1.000 on depth-4/depth-5/mixed/stateful;")
    print("     depth-limited and nonrecursive 0.000.")
    print("  F: system-selected primitive 1.000 on all 7 gap tasks; catalog 0.000.")
    print("  G: transfer 1.000 on the matching lineage (3.6-3.8x fewer ops than rediscovery).")
    print("  H: BRQ ~0.53x the ops of a naive residual scan at equal solve.")
    print("  I: 4/4 string families solved by exact-then-BRQ.")


if __name__ == "__main__":
    main()
