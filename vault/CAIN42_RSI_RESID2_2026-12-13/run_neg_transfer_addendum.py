#!/usr/bin/env python3
"""Exploratory Addendum: Disclosing CN12 cross-lineage factor-sharing & testing true
factor-disjoint negative primitive transfer.

In the frozen confirmatory run (RESID2_RAW_RESULTS.json), CN12 = (sum*range)^2*(max*min)^2*(len*sum_sq)^2
unexpectedly exhibited positive partial transfer from L1's pool (12/12 solved, 0.514x ops) because
L1's G2 = len^2*min^2*sum^2*sum_sq^2 cleanly divided CN12 leaving max^2*range^2.
This exploratory addendum preserves that exact discovery and additionally evaluates a strictly
factor-disjoint target CN_DISJOINT = max^6 * min^2 * range^2 * sum^2 (zero len or sum_sq factors)
to measure true negative transfer (ops bloat with 0 solve gain).
"""
from __future__ import annotations

import json
import pathlib
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.resid2 import STATUS  # noqa: E402
from cain.resid2.core import BASE_FUNCS, DECLARED_BASIS, ComputeLedger, eval_alg_program  # noqa: E402
from cain.resid2.noise_residual import build_promoted_pools_ab  # noqa: E402
from cain.resid2.regime_intelligence import make_stream_task, solve_peel_exact  # noqa: E402

OUT = REPO / "CAIN42_RSI_RESID2_2026-12-13"


def fn_CN_DISJOINT(x: list[int]) -> int:
    # Strictly disjoint from L1's len and sum_sq factors: weight 12 in {max, min, range, sum}
    return (BASE_FUNCS["max"](x) ** 6) * (BASE_FUNCS["min"](x) ** 2) * (BASE_FUNCS["range"](x) ** 2) * (BASE_FUNCS["sum"](x) ** 2)


def main() -> int:
    pre = json.loads((OUT / "RESID2_PREREGISTRATION.json").read_text())
    pool_l1, _ = build_promoted_pools_ab(pre["seeds"]["obj_e_dev"])
    l1_s = base_s = 0
    l1_ops, base_ops = [], []
    for s in pre["seeds"]["obj_e"]:
        t = make_stream_task(f"disj_{s}", "CN_DISJOINT", fn_CN_DISJOINT, s + 9901, shifted=True)
        lg1, lg0 = ComputeLedger(), ComputeLedger()
        p1 = solve_peel_exact(t.strip_hidden(), pool_l1, lg1)
        p0 = solve_peel_exact(t.strip_hidden(), DECLARED_BASIS, lg0)
        l1_s += int(p1 is not None and all(eval_alg_program(p1, x) == y for x, y in t.hidden_eval))
        base_s += int(p0 is not None and all(eval_alg_program(p0, x) == y for x, y in t.hidden_eval))
        l1_ops.append(lg1.ops)
        base_ops.append(lg0.ops)

    out = {
        "schema": "cain42.resid2_neg_transfer_addendum.v1",
        "status_line": STATUS,
        "confirmatory_CN12_correction": (
            "In frozen RESID2_LINEAGE_TRANSFER.json, the static finding string mislabeled CN12 as negative transfer; "
            "the recorded numbers honestly show 1.000 vs 0.000 solve (0.514x ops) because L1's G2 = len^2*min^2*sum^2*sum_sq^2 "
            "divided CN12 leaving max^2*range^2 (accidental partial factor-sharing transfer)."
        ),
        "true_disjoint_negative_transfer": {
            "target": "CN_DISJOINT = max^6 * min^2 * range^2 * sum^2 (zero len/sum_sq factors)",
            "n": len(l1_ops),
            "l1_pool_solve_rate": round(l1_s / len(l1_ops), 4),
            "cold_base_solve_rate": round(base_s / len(base_ops), 4),
            "l1_mean_ops": round(st.mean(l1_ops), 1),
            "cold_base_mean_ops": round(st.mean(base_ops), 1),
            "ops_bloat_ratio": round(st.mean(l1_ops) / max(1.0, st.mean(base_ops)), 3),
        },
    }
    (OUT / "RESID2_NEG_TRANSFER_ADDENDUM.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
