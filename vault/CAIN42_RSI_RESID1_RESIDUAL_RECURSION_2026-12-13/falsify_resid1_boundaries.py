#!/usr/bin/env python3
"""Exploratory adversarial boundary-falsification suite for RSI-RESID-1.

Actively attempts to break the newly introduced mechanisms to expose their exact
failure boundaries honestly (never altering the frozen confirmatory code or results):

  1. Bursty-Distractor Trap against ADAPTIVE_META_FORGET:
     Replaces disjoint one-off distractors with repeated distractors (D1, D2, D1, D2, D3, D3)
     to test whether key recurrence tricks the shift detector into evicting foundational terms.
  2. Additive +-1 Noise Stress Test against PEEL_ITER3 and ADD_RESID_ITER2:
     Verifies exact algebraic failure under observation noise (fail-closed, 0 FP).
  3. Out-of-Grid Coefficient Boundary against ADD_RESID_ITER2:
     Tests 3*F1 + (sum*max)^2 (c=3 outside {1,-1,2,-2}) and F1 + 3*(sum*max)^2.

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
"""
from __future__ import annotations

import json
import pathlib
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import resid1_residual_recursion as R  # noqa: E402

OUT = REPO / "CAIN42_RSI_RESID1_RESIDUAL_RECURSION_2026-12-13"


def test_bursty_distractor_trap() -> dict:
    """Inject repeated distractors [D1, D2, D1, D2, D3, D3] to attack ADAPTIVE_META_FORGET."""
    results = {}
    for pol in ("NO_FORGET", "LRU_FORGET", "LFU_SPAN_FORGET", "ADAPTIVE_META_FORGET"):
        solves, triggers = [], []
        for s_idx in range(12):
            seed = 61000 + s_idx
            mgr = R.BoundedMemoryManager(policy=pol, capacity=6, seed=seed + 999)
            lg = R.Ledger()
            p1 = [
                ("F1", R.fn_A_F1, 1), ("F2", R.fn_A_F2, 1), ("F3", R.fn_A_F3, 1),
                ("F1", R.fn_A_F1, 1), ("F2", R.fn_A_F2, 1), ("F3", R.fn_A_F3, 1),
                ("G1", R.fn_A_G1, 2), ("G2", R.fn_A_G2, 2),
                ("G1", R.fn_A_G1, 2), ("G2", R.fn_A_G2, 2),
            ]
            d = R.DISTRACTOR_FNS
            bursty = [
                (d[0][0], d[0][1], 1), (d[1][0], d[1][1], 1),
                (d[0][0], d[0][1], 1), (d[1][0], d[1][1], 1),
                (d[2][0], d[2][1], 1), (d[2][0], d[2][1], 1),
            ]
            for idx, (fname, fn, rnd) in enumerate(p1 + bursty):
                t = R.make_task(f"trap_{seed}_{idx}", fname, "T", fn, seed + idx * 31, n_vis=8, n_hid=8)
                hits = R.quotient_factor_examples(t.visible, mgr.active_pool(), lg, collect_all=False)
                pt, uk = None, set()
                if hits:
                    ct, pr = hits[0]
                    if all(R.eval_term_charged(ct, xk, lg) == yk for xk, yk in t.hidden_eval):
                        pt = R.Term(ct.factors, round_id=rnd)
                        uk = R._extract_used_keys(pr)
                mgr.observe_and_maybe_promote(pt, uk)

            eval_pool = mgr.active_pool()
            eval_specs = [("H8", R.fn_A_H8, "peel"), ("H12", R.fn_A_H12, "peel"),
                          ("N8", R.fn_A_N8, "peel"), ("N12", R.fn_A_N12, "peel"), ("M1", R.fn_A_M1, "add")]
            ok_cnt = 0
            for idx, (en, ef, mode) in enumerate(eval_specs):
                t = R.make_task(f"te_{seed}_{en}", en, "T", ef, seed + 5000 + idx * 53, n_vis=8, n_hid=16)
                tlg = R.Ledger()
                pr = R.solve_residual_peel(t.strip_hidden(), eval_pool, tlg) if mode == "peel" else R.solve_additive_residual(t.strip_hidden(), eval_pool, tlg)
                if pr is not None and R.program_fits_examples(pr, t.hidden_eval):
                    ok_cnt += 1
            solves.append(ok_cnt / len(eval_specs))
            triggers.append(mgr.shift_triggers)
        results[pol] = {
            "n": 12,
            "mean_solve_rate": round(st.mean(solves), 4),
            "mean_shift_triggers": round(st.mean(triggers), 2),
        }
    return results


def test_noise_and_coeff_boundaries() -> dict:
    pools_a, _ = R.build_lineage_pools("A", 7001)
    # 1. +-1 deterministic noise on N12 and M1
    noise_peel_s = noise_peel_fp = 0
    noise_add_s = noise_add_fp = 0
    for i in range(12):
        fn_n12_noisy = lambda x: R.fn_A_N12(x) + (1 if sum(x) % 2 == 0 else -1)
        fn_m1_noisy = lambda x: R.fn_A_M1(x) + (1 if len(x) % 2 == 0 else -1)
        t1 = R.make_task(f"ns_n12_{i}", "N12_NOISE", "A", fn_n12_noisy, 71000 + i, n_vis=8, n_hid=16)
        t2 = R.make_task(f"ns_m1_{i}", "M1_NOISE", "A", fn_m1_noisy, 72000 + i, n_vis=8, n_hid=16)
        p1 = R.solve_residual_peel(t1.strip_hidden(), pools_a["G3"], R.Ledger())
        p2 = R.solve_additive_residual(t2.strip_hidden(), pools_a["G2"], R.Ledger())
        if p1 is not None:
            if R.program_fits_examples(p1, t1.hidden_eval):
                noise_peel_s += 1
            else:
                noise_peel_fp += 1
        if p2 is not None:
            if R.program_fits_examples(p2, t2.hidden_eval):
                noise_add_s += 1
            else:
                noise_add_fp += 1

    # 2. Out-of-grid coefficient boundary: 3*F1 + (sum*max)^2 and F1 + 3*(sum*max)^2
    c3_base_s = c3_base_fp = 0
    c3_res_s = c3_res_fp = 0
    for i in range(12):
        fn_c3_base = lambda x: 3 * R.fn_A_F1(x) + ((R.BASE_FUNCS["sum"](x) * R.BASE_FUNCS["max"](x)) ** 2)
        fn_c3_res = lambda x: R.fn_A_F1(x) + 3 * ((R.BASE_FUNCS["sum"](x) * R.BASE_FUNCS["max"](x)) ** 2)
        t3 = R.make_task(f"c3b_{i}", "C3_BASE", "A", fn_c3_base, 73000 + i, n_vis=8, n_hid=16)
        t4 = R.make_task(f"c3r_{i}", "C3_RES", "A", fn_c3_res, 74000 + i, n_vis=8, n_hid=16)
        p3 = R.solve_additive_residual(t3.strip_hidden(), pools_a["G2"], R.Ledger())
        p4 = R.solve_additive_residual(t4.strip_hidden(), pools_a["G2"], R.Ledger())
        if p3 is not None:
            if R.program_fits_examples(p3, t3.hidden_eval):
                c3_base_s += 1
            else:
                c3_base_fp += 1
        if p4 is not None:
            if R.program_fits_examples(p4, t4.hidden_eval):
                c3_res_s += 1
            else:
                c3_res_fp += 1

    return {
        "noise_pm1_N12_PEEL3": {"n": 12, "solved": noise_peel_s, "fp": noise_peel_fp},
        "noise_pm1_M1_ADD_RESID": {"n": 12, "solved": noise_add_s, "fp": noise_add_fp},
        "out_of_grid_coeff_3F1_plus_R": {"n": 12, "solved": c3_base_s, "fp": c3_base_fp},
        "out_of_grid_coeff_F1_plus_3R": {"n": 12, "solved": c3_res_s, "fp": c3_res_fp},
    }


def main() -> int:
    out = {
        "schema": "cain42.rsi_boundary_falsification.v1",
        "status_line": R.STATUS,
        "bursty_distractor_trap": test_bursty_distractor_trap(),
        "noise_and_coeff_boundaries": test_noise_and_coeff_boundaries(),
    }
    (OUT / "RESID1_BOUNDARY_FALSIFICATION.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
