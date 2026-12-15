# SELECTION UNDER DISTRIBUTION SHIFT — THE HOLDOUT IS IN-DISTRIBUTION, HIDDEN IS NOT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Hypothesis

A larger holdout (16 adv + 12 test = 28 examples) plus MDL tie-breaking should
eliminate spurious term selection and reach ≥0.95 per task.

## 2. Budget disclosure

- v1 (engine 250 + 4,000): **0/4** — feature precomputation was charged against
  the candidate budget, exhausting it before any 2-term fit. Preserved as an
  artifact.
- v2 (precomputation not double-charged; fresh seeds): **0.7500, 2,710 ops, 0 FP**
  → `MDL_SELECTION_PARTIAL`.

## 3. Result (v2, 16 fresh seeds)

| Task | Solve | Programme |
|---|---:|---|
| sum_times_range | **1.00** | `1*range*sum` |
| max_sq_over_len | **1.00** | `1*(max*max)//len` |
| sum_sq_over_len_sq | 0.875 | `1*sum_sq//(len*len)` |
| range_sq_minus_sum | **0.125** | `-1*sum + 1*range*range` |

## 4. The decisive diagnosis

Enlarging the **in-distribution** holdout did **not** fix the failures. The
hidden evaluation set is deliberately **out-of-distribution**: longer sequences
(+8..+16) and wider values (+25). A spurious 2-term fit can match a 28-example
in-distribution holdout yet fail on shifted inputs, so selection sees the wrong
distribution.

> The bottleneck is not holdout size, MDL, or proposal coverage. It is that model
> selection is validated on the wrong distribution.

## 5. Status

| Claim | Status |
|---|---|
| Larger in-distribution holdout fixes selection | **NO** (0.75, one task 0.125) |
| Depth-2 proposals cover the statistics | **YES** (forms correct) |
| Selection distribution matches hidden | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO34_MDL_PREREGISTRATION.json`, `..._RESULTS.json` (v1 artifact)
- `RSI_HO34_MDL_V2_PREREGISTRATION.json` (+ RFC-3161 `.tsr`), `..._V2_RESULTS.json`
- Code: `cain/meta_evo_v10/ho34_mdl_selection.py`, `selection_v2.py`
- External replication: **0**
