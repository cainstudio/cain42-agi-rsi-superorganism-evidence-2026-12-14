# HIERARCHICAL SELECTION, OFFSET GRAMMAR, AND OMP — ONE GAP CLOSED, ONE REMAINS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. HO-38 — hierarchical selection + offset grammar

Top-50 singles by train residual, then exhaustive pairs among them; offset
denominators `f//(g+c)`, c ∈ {−2,−1,1,2}; 8 fresh seeds.

**Solve 0.8333 (5/6), 21,311 ops, 0 FP → `HIER_SELECTION_PARTIAL`.**

| Task | Solve | Programme |
|---|---:|---|
| zero_count | 1.00 | `1*n_zero` |
| mean_pos | 1.00 | `1*sum_pos//n_pos` |
| **pos_over_zero_plus1** | **1.00** | **`1*n_pos//(n_zero+1)`** (offset grammar) |
| abs_mean | 1.00 | `1*sum_abs//len` |
| sum_pos_minus_neg | 1.00 | `sum` |
| **pos_minus_neg** | **0.00** | — |

The offset grammar **closed the `g+1` gap**. The remaining failure is the 2-term
combination `n_pos - n_neg`: `n_neg` is not in the top-50 singles by train
residual, so the pair is never examined.

## 2. HO-39 — orthogonal matching pursuit (negative)

OMP over the same grammar, 8 fresh seeds:

**0.7708, 1,229 ops, 0 FP → `OMP_SELECTION_PARTIAL`.**

OMP is *cheaper* (1.2k vs 21k ops) but **worse**: it commits to one term per depth
without backtracking, and spurious early picks lowered `zero_count` to 0.75 and
`abs_mean` to 0.875. It also still misses `pos_minus_neg`.

## 3. What this establishes

- Offset-denominator grammar works and is used.
- Hierarchical top-50 selection is better than greedy OMP on this suite.
- The single remaining failure is a **selection-order/coverage** issue for one
  negatively correlated pair, not an expressibility or validation issue.

## 4. Status

| Claim | Status |
|---|---|
| Offset grammar closes the `g+1` gap | **YES** |
| Hierarchical selection reaches ≥0.90 | **NO (0.833)** |
| OMP improves selection | **NO (0.771, cheaper but worse)** |
| Remaining gap located | **YES** (`n_pos - n_neg` pair coverage) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO38_HIER_PREREGISTRATION.json` (+ RFC-3161 `.tsr`), `..._RESULTS.json`
- `RSI_HO39_OMP_PREREGISTRATION.json` (+ `.tsr`), `..._RESULTS.json`
- Code: `cain/meta_evo_v10/ho38_hier.py`, `ho39_omp.py`
- External replication: **0**
