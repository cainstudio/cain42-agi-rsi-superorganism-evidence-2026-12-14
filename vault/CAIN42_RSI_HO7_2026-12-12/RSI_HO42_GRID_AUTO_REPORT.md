# AUTOMATIC TYPED FEATURES ON INTEGER GRIDS — 6/6

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

A generic structural extractor for 2D integer inputs produces counts (`n_pos`,
`n_neg`, `n_zero`, `distinct`), aggregates (`sum`, `sum_sq`, `max`, `min`), row and
column summaries (`row_max/min`, `col_max/min`), diagonals, and corners. No
task-specific feature is added.

The HO-40 selection procedure is reused unchanged: singles, all base pairs,
train-only fit, shifted holdout, |c| ≤ 3.

## 2. Result (8 fresh seeds)

**Solve 1.0000 (6/6), 2,718 ops, 0 FP → `GRID_AUTO_PASS`.**

| Task | Programme |
|---|---|
| grid_sum | `1*sum` |
| grid_range | `1*max - 1*min` |
| diag_sum | `1*diag` |
| row_range | `1*row_max - 1*row_min` |
| pos_minus_neg | `1*n_pos - 1*n_neg` |
| corner_sum | `1*corners` |

## 3. What this establishes

The same invention procedure now works on **three input domains** — integer
lists, strings, and 2D integer grids — with domain-typed feature extractors and no
change to the selection machinery. Coverage is exact and cheap (2.7k ops).

The typed extractor is still a hand-written library; the *selection and
composition* are automatic.

## 4. Status

| Claim | Status |
|---|---|
| Procedure transfers to grids | **YES (6/6)** |
| Three domains covered by one procedure | **YES** |
| Feature library fully automatic | **NO** (typed, hand-specified) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO42_GRID_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO42_GRID_RESULTS.json`
- `verify_ho42_grid.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho42_grid_auto.py`
- External replication: **0**
