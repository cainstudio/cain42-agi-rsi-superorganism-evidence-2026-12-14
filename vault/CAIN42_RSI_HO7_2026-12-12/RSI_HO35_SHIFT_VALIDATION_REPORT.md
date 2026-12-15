# RELIABLE TERM SELECTION — 4/4 WITH SHIFTED VALIDATION AND EXHAUSTIVE SEARCH

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

- Visible holdout includes **shifted** examples matching the hidden distribution
  (L 24–40, values ±50).
- Coefficients bounded to **|c| ≤ 3**.
- Exhaustive ≤2-term search over the full candidate set (117 terms).

## 2. Iterations (all disclosed)

| Run | Prefilter | Shift | Solve | Note |
|---|---|---|---|---|
| v1 | top-24 | L16–32, ±40 | 0.797 | one task 0.19 |
| v2 | top-24 | L24–40, ±50 | 0.766 | one task 0.06 |
| **v3** | **none (117)** | **L24–40, ±50** | **1.000** | **16/16 seeds** |

The decisive fix was **removing the correlation prefilter**: on six train points
it sometimes excluded the true term (`range*range`), making the correct form
unreachable regardless of holdout.

## 3. Final result (v3, 16 fresh seeds)

**Solve 1.0000 (4/4), 5,162 ops, 0 FP → `SHIFT_VALIDATION_ROBUST`.**

| Task | Programme |
|---|---|
| sum_sq_over_len_sq | `1*sum_sq//(len*len)` |
| sum_times_range | `1*range*sum` |
| range_sq_minus_sum | `-1*sum + 1*range*range` |
| max_sq_over_len | `1*(max*max)//len` |

Every task solves on every seed. Nested statistics are invented and selected
reliably.

## 4. Honest boundary

- Base features and proposal grammar remain hand-specified.
- Exhaustive search costs ~5.2k ops; the prefiltered version was cheaper but
  unreliable.
- One suite of four tasks; this is a mechanism result, not broad capability.
- External replication remains **0**.

## 5. Status

| Claim | Status |
|---|---|
| Term selection reliable on this suite | **YES (4/4, 16/16 seeds)** |
| Shifted validation prevents spurious fits | **YES** (with exhaustive search) |
| Correlation prefilter safe | **NO** (excluded true terms) |
| External replication | **0** |

## 6. Evidence

- `RSI_HO35_SHIFT_PREREGISTRATION.json`, `..._RESULTS.json` (v1)
- `RSI_HO35_SHIFT_V2_*` (v2), `RSI_HO35_SHIFT_V3_PREREGISTRATION.json` (+ RFC-3161 `.tsr`), `..._V3_RESULTS.json`
- Code: `cain/meta_evo_v10/ho35_shift_validation.py`, `selection_v2.py`
- External replication: **0**
