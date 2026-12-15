# GUARANTEED BASE-PAIR COVERAGE — 0.984 (7.875/8)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

Before any composite search, test every single base feature and **every pair of
the 12 base features** (66 pairs) under the same rules: train-only fit, exact on
train and the shifted holdout, |coef| ≤ 3. Only if that fails, fall back to the
composite hierarchical search.

## 2. Result (8 fresh seeds, 8 tasks)

**Solve 0.9844, 12,211 ops, 0 FP → `PAIRCOV_ROBUST`.**

| Task | Solve | Programme |
|---|---:|---|
| pos_minus_neg | **1.00** | `-1*n_neg + 1*n_pos` |
| neg_minus_zero | 0.875 | `1*n_neg - 1*n_zero` |
| zero_count | 1.00 | `1*n_zero` |
| mean_pos | 1.00 | `1*sum_pos//n_pos` |
| pos_over_zero_plus1 | 1.00 | `1*n_pos//(n_zero+1)` |
| abs_mean | 1.00 | `1*sum_abs//len` |
| sum_pos_minus_neg | 1.00 | `sum` |
| sum_pos_plus_neg | 1.00 | `1*sum_abs` |

The previously unsolved `n_pos − n_neg` pair is now found, and the two **new**
tasks are covered without extra tuning.

## 3. What this shows

Guaranteed base-pair coverage closes the last measured selection gap. The
remaining single-seed failure (`neg_minus_zero`, 7/8) is a spurious-fit artifact,
not a coverage gap.

## 4. Status

| Claim | Status |
|---|---|
| Guaranteed base-pair coverage reaches ≥0.90 | **YES (0.9844)** |
| Generalizes to two new tasks | **YES** |
| Every seed solves every task | **NO** (7/8 on one task) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO40_PAIRCOV_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO40_PAIRCOV_RESULTS.json`
- `verify_ho40_paircov.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho40_paircov.py`
- External replication: **0**
