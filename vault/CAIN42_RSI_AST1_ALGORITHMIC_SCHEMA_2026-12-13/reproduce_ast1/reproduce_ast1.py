#!/usr/bin/env python3
"""Standalone Pure-Stdlib External Reproduction Kit for RSI-AST-1.

Zero external dependencies. Zero CAIN repository imports. Runs on any machine with Python 3.10+.
Demonstrates and reproduces:
  1. Plotkin correlated AST anti-unification (LGG) + bit-exact MDL strategic forgetting
     across two independent lineages (A: Relational/Window, B: Stateful Run/Accum/Indexed).
  2. F1 parameter-substituted transfer vs concrete memorization, cold flat, wrong lineage, and unpruned bloat.
  3. F2 zero-shot transfer to the 8 HO-11 fifth-family constraint/scheduling tasks (re-implemented inline).
  4. F3 Gen-2 higher-order recursive compounding vs 1x & 5x compute flat Gen-0, random, cross-lineage, and unpruned bloat.
  5. F4 structural OOD anti-aliasing probe certification vs naive visible certification.
  6. F5 out-of-grammar negative controls (0% FP).
  7. F6 third-order adaptive meta-search under non-stationary 4-block regime shifts.

Usage:
  python3 reproduce_ast1.py --frozen         # Re-run exact 12 frozen drand seeds
  python3 reproduce_ast1.py --fresh-seeds 4  # Re-run on 4 brand-new seeds
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import pathlib
import random
import statistics as st
import sys
import time

# Load sibling pure-stdlib engine copy (copied into this kit so zero repo imports are needed)
KIT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KIT_DIR))
import ast1_engine_standalone as A  # noqa: E402

FROZEN_SEEDS = [
    168207, 241259, 485885, 188397, 509162, 579006,
    824663, 800155, 582868, 753087, 745891, 744633,
]


def _ho11_inline_tasks(seed: int) -> list[dict]:
    """Self-contained re-implementation of the 8 HO-11 fifth-family functions on fresh random inputs."""
    rng = random.Random(f"repro_ho11|{seed}")

    def _max_prefix_fit(xs):
        tot = sum(xs); s = c = 0
        for x in xs:
            if s + x <= tot / 2: s += x; c += 1
            else: break
        return c

    def _peak_count(xs):
        return sum(1 for i in range(1, len(xs) - 1) if xs[i] > xs[i - 1] and xs[i] > xs[i + 1])

    def _longest_inc(xs):
        best = cur = 1
        for i in range(1, len(xs)):
            cur = cur + 1 if xs[i] > xs[i - 1] else 1
            best = max(best, cur)
        return best

    def _inversions(xs):
        return sum(1 for i in range(len(xs)) for j in range(i + 1, len(xs)) if xs[i] > xs[j])

    def _max_overlap(inp):
        xs, k = inp; ev = []
        for x in xs: ev.append((x, 1)); ev.append((x + k, -1))
        ev.sort(); cur = best = 0
        for _, d in ev: cur += d; best = max(best, cur)
        return best

    def _min_abs_diff(xs):
        return min((abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1)), default=0)

    def _alt_max(xs):
        best = cur = 1
        for i in range(1, len(xs)):
            if (xs[i] - xs[i - 1]) * (xs[i - 1] - xs[i - 2] if i >= 2 else 1) < 0: cur += 1
            else: cur = 1
            best = max(best, cur)
        return best

    def _wsum(xs):
        return sum(i * x for i, x in enumerate(xs))

    specs = [
        ("cs_max_prefix_fit", lambda inp: _max_prefix_fit(inp[0])),
        ("cs_peak_count", lambda inp: _peak_count(inp[0])),
        ("cs_longest_increasing", lambda inp: _longest_inc(inp[0])),
        ("cs_inversion_count", lambda inp: _inversions(inp[0])),
        ("cs_max_overlap", _max_overlap),
        ("cs_min_abs_diff", lambda inp: _min_abs_diff(inp[0])),
        ("cs_alternating_max", lambda inp: _alt_max(inp[0])),
        ("cs_weighted_sum", lambda inp: _wsum(inp[0])),
    ]
    out = []
    for tid, fn in specs:
        vis_in = [([rng.randint(-10, 12) for _ in range(rng.randint(5, 9))], rng.randint(1, 5)) for _ in range(11)]
        hid_in = [([rng.randint(-15, 15) for _ in range(rng.randint(8, 14))], rng.randint(1, 5)) for _ in range(16)]
        out.append({
            "task_id": tid, "family": "F2_HO11_BRIDGE", "lineage": "AB", "has_k": True,
            "visible": [(x, int(fn(x))) for x in vis_in],
            "hidden_eval": [(x, int(fn(x))) for x in hid_in],
            "_oracle": fn,
        })
    return out


def run_repro(seeds: list[int]) -> dict:
    t0 = time.time()
    stats: dict[str, dict[str, list]] = {}

    def rec(key: str, ok: bool, fp: bool, ops: int, q: int = 0):
        d = stats.setdefault(key, {"ok": [], "fp": [], "ops": [], "q": []})
        d["ok"].append(int(ok)); d["fp"].append(int(fp)); d["ops"].append(ops); d["q"].append(q)

    for seed in seeds:
        ledA, ledB = A.OpLedger(), A.OpLedger()
        astsA, astsB = [], []
        for t in A.build_g1_train_lineage_a(seed):
            r = A.solve_cold_flat(t, ledA, 6000, ("id",), True, "ood_probe", t["_oracle"])
            if r["ast"]: astsA.append(r["ast"])
        for t in A.build_g1_train_lineage_b(seed):
            r = A.solve_cold_flat(t, ledB, 6000, ("id",), True, "ood_probe", t["_oracle"])
            if r["ast"]: astsB.append(r["ast"])
        schA, _ = A.invent_lgg_schemas(astsA, ledA, "A", prune=True)
        schB, _ = A.invent_lgg_schemas(astsB, ledB, "B", prune=True)
        unpA, _ = A.invent_lgg_schemas(astsA, A.OpLedger(), "A", prune=False)
        unpB, _ = A.invent_lgg_schemas(astsB, A.OpLedger(), "B", prune=False)
        union_sch = schA + schB

        for t in A.build_f1_transfer_tasks(seed):
            is_a = (t["lineage"] == "A")
            for nm, r in [
                ("F1_CONCRETE", A.solve_with_concrete_lib(t, astsA if is_a else astsB, A.OpLedger(), 2500)),
                ("F1_COLD_G0", A.solve_cold_flat(t, A.OpLedger(), 2500, ("id",))),
                ("F1_LGG_OWN", A.solve_with_schemas(t, schA if is_a else schB, A.OpLedger(), 2500)),
                ("F1_LGG_CROSS", A.solve_with_schemas(t, schB if is_a else schA, A.OpLedger(), 2500)),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"])

        for t in _ho11_inline_tasks(seed):
            for nm, r in [
                ("F2_HO11_CONCRETE", A.solve_with_concrete_lib(t, astsA + astsB, A.OpLedger(), 3500)),
                ("F2_HO11_LGG_ONLY", A.solve_with_schemas(t, union_sch, A.OpLedger(), 3500, fallback_cold=False)),
                ("F2_HO11_LGG+FB", A.solve_with_schemas(t, union_sch, A.OpLedger(), 3500, fallback_cold=True)),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"])

        g2A = [l for s in schA for l in A.lift_schema_for_gen2(s)]
        g2B = [l for s in schB for l in A.lift_schema_for_gen2(s)]
        g2uA = [l for s in unpA for l in A.lift_schema_for_gen2(s)]
        g2uB = [l for s in unpB for l in A.lift_schema_for_gen2(s)]
        for i, t in enumerate(A.build_f3_gen2_compositional_tasks(seed)):
            is_a = (t["lineage"] == "A")
            for nm, r in [
                ("F3_G2_RECURSIVE", A.solve_with_schemas(t, g2A if is_a else g2B, A.OpLedger(), 4000)),
                ("F3_G2_UNPRUNED", A.solve_with_schemas(t, g2uA if is_a else g2uB, A.OpLedger(), 4000)),
                ("F3_G2_CROSS", A.solve_with_schemas(t, g2B if is_a else g2A, A.OpLedger(), 4000)),
                ("F3_G2_NONREC_1X", A.solve_cold_flat(t, A.OpLedger(), 4000, A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + i), shuffle_candidates=True)),
                ("F3_G2_NONREC_5X", A.solve_cold_flat(t, A.OpLedger(), 20000, A.SEQ_TXS_ALL, rng=random.Random(seed * 97 + i), shuffle_candidates=True)),
            ]:
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"])

        for t in A.build_f4_aliasing_tasks(seed):
            for nm, cm in [("F4_NAIVE", "naive"), ("F4_OOD_PROBE", "ood_probe")]:
                r = A.solve_with_schemas(t, union_sch, A.OpLedger(), 12000, fallback_cold=True, certify_mode=cm, oracle=t["_oracle"])
                ok, fp = A.verify_ast_on_hidden(r["ast"], t)
                rec(nm, ok, fp, r["ops"], r["queries"])

        for t in A.build_f5_negative_controls(seed):
            r = A.solve_with_schemas(t, union_sch + g2A + g2B, A.OpLedger(), 5000, fallback_cold=True)
            ok, fp = A.verify_ast_on_hidden(r["ast"], t)
            rec("F5_NEG_CTRL", ok, fp, r["ops"])

        g2d1 = [l for s in schA + schB for l in A.lift_schema_for_gen2(s, tx_pool=A.SEQ_TX_BASE)]
        all_sch = schA + schB + g2d1
        ctrl = A.AdaptiveMetaSchemaController(all_sch)
        for t in A.build_f6_nonstationary_stream(seed):
            rs = A.solve_with_schemas(t, all_sch, A.OpLedger(), 6000)
            ok, fp = A.verify_ast_on_hidden(rs["ast"], t)
            rec("F6_STATIC_LGG", ok, fp, rs["ops"])
            rm = ctrl.solve_and_update(t, A.OpLedger(), 6000)
            ok, fp = A.verify_ast_on_hidden(rm["ast"], t)
            rec("F6_META_ADAPTIVE", ok, fp, rm["ops"])

    summary = {}
    for k, d in sorted(stats.items()):
        n = len(d["ok"]); s = sum(d["ok"]); fp = sum(d["fp"])
        summary[k] = {
            "solved": f"{s}/{n}", "solve_rate": round(s / n, 4),
            "fp": fp, "mean_ops": round(st.mean(d["ops"]), 1),
            "mean_q": round(st.mean(d["q"]), 2),
        }
    return {"seeds": seeds, "wall_s": round(time.time() - t0, 2), "summary": summary}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frozen", action="store_true", help="Run exact 12 frozen drand seeds")
    ap.add_argument("--fresh-seeds", type=int, default=0, help="Run N fresh seeds starting at 420001")
    a = ap.parse_args()
    if a.fresh_seeds > 0:
        seeds = [420001 + i * 17 for i in range(a.fresh_seeds)]
    else:
        seeds = FROZEN_SEEDS[:4] if not a.frozen else FROZEN_SEEDS
    out = run_repro(seeds)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
