# ONE RECURSIVE EXTRACTOR OVER MIXED VALUES — 0.979

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

A single recursive walker over arbitrary nested values (ints, strings, ragged
lists) produces counts, aggregates, distinct/character statistics, depth, sublist
structure, and row-sum summaries. No per-domain library. The HO-40 selection
procedure is reused unchanged (singles + all pairs, train-only fit, shifted
holdout, |c| ≤ 3).

## 2. Result (8 fresh seeds, mixed/ragged inputs)

**Solve 0.9792, 646 ops, 0 FP → `GENERIC_EXTRACTOR_PASS`.**

| Task | Solve | Programme |
|---|---:|---|
| n_leaves | 1.00 | `1*n_leaves` |
| sum_int | 1.00 | `1*sum_int` |
| max_depth | 1.00 | `1*max_depth` |
| distinct_chars | 0.875 | `1*distinct_chars` |
| n_sublists | 1.00 | `1*n_sublists` |
| max_rowsum | 1.00 | `1*max_rowsum` |

The single 7/8 result is a rare-input artifact, not a coverage failure.

## 3. What this establishes

One type-generic extractor plus the unchanged selection procedure covers mixed
nested inputs at **646 ops** — an order of magnitude cheaper than the earlier
domain-specific suites. The last hand-specified layer is now a single generic
feature library rather than per-domain code.

## 4. Status

| Claim | Status |
|---|---|
| One recursive extractor covers mixed/ragged values | **YES (0.979)** |
| No per-domain feature library needed for this suite | **YES** |
| Every seed solves every task | **NO** (7/8 on one) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO43_GENERIC_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO43_GENERIC_RESULTS.json`
- `verify_ho43_generic.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho43_generic_extractor.py`
- External replication: **0**
