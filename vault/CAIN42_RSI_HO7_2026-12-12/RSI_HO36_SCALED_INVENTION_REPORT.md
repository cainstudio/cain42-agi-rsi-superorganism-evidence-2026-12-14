# SCALED INVENTION — 5/6; THE MISS IS A BASE-VOCABULARY GAP

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

8 base features (`sum, len, sum_sq, max, min, range, sum_abs, n_pos`), 220 proposed
terms (originals, squares, products, ratios, nested forms), beam selection (width
25, up to 3 terms), shifted validation, coefficient bound |c| ≤ 3. Fresh suite of
six statistics, 8 seeds.

## 2. Result

**Solve 0.8333 (5/6), 11,900 ops, 0 FP → `SCALED_INVENTION_PARTIAL`.**

| Task | Solve | Programme |
|---|---:|---|
| var_num | 1.00 | `-1*sum*sum + 1*len*sum_sq` |
| mean | 1.00 | `1*sum//len` |
| range_sq_minus_sum | 1.00 | `-1*sum + 1*range*range` |
| len_times_range | 1.00 | `1*len*range` |
| abs_sum_over_len | 1.00 | `1*sum_abs//len` |
| **pos_minus_neg** | **0.00** | — |

## 3. Why the one failure matters

`pos_minus_neg = n_pos − n_neg` requires `n_neg` (or `n_zero`), which is **not in
the base**. It is not a selection failure and not a search failure: the target is
not expressible from the given vocabulary.

> The invention machinery scales to more terms and more tasks. The remaining
> limit is the **base vocabulary**, not the search.

## 4. Status

| Claim | Status |
|---|---|
| Beam invention scales to 3-term expressions | **YES (5/6)** |
| Selection remains reliable under shift | **YES** |
| Missing base features can be invented | **NO** (pos_minus_neg) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO36_SCALED_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO36_SCALED_RESULTS.json`
- Code: `cain/meta_evo_v10/scaled_invention.py`, `ho36_scaled.py`
- External replication: **0**
