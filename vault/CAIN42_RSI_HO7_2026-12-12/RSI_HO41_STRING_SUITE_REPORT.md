# DOMAIN TRANSFER — THE PROCEDURE CARRIES TO STRING INPUTS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

Does the HO-40 invention procedure — singles, all base pairs, composite fallback,
train-only fit, shifted holdout, |c| ≤ 3 — transfer to a domain with different
primitive semantics (string inputs)?

## 2. Progression (all disclosed)

| Run | Task targets | Grammar | Solve |
|---|---|---|---|
| HO-41 v1 | floor ratios (mostly zero) | base pairs | 0.667 |
| HO-41b v1 | percentage targets | base + products/ratios | 0.667 |
| **HO-41b v2** | **percentage targets** | **+ scaled ratios `(f*m)//g`** | **1.000** |

- v1 (HO-41) had **degenerate targets**: `n_upper//len` is 0 for almost all
  random strings, so a constant predictor passed visible and failed hidden. Task
  design flaw, preserved.
- HO-41b v1 exposed a real **grammar gap**: percentage targets need a scaled
  ratio `(f*100)//g`, which the grammar lacked.
- HO-41b v2 adds scaled ratios and **solves 6/6**.

## 3. Final result (8 fresh seeds)

**Solve 1.0000 (6/6), 4,734 ops, 0 FP → `STRING_B_PASS`.**

| Task | Programme |
|---|---|
| vowel_minus_digit | `1*n_vowel - 1*n_digit` |
| distinct_plus_space | `1*n_space + 1*n_distinct` |
| upper_pct | `1*(n_upper*100)//len` |
| max_run_plus_len | `1*len + 1*max_run` |
| digit_pct | `1*(n_digit*100)//len` |
| cons_minus_upper | `1*n_cons - 1*n_upper` |

## 4. What this establishes

- The **procedure transfers** to a different input type and feature set: it finds
  pair sums/differences, additive combinations, and percentage ratios.
- The limits are **grammar constructs** (scaled ratios), not the input domain.
- Two disclosed task/grammar artifacts were diagnosed and fixed without changing
  the selection procedure itself.

## 5. Status

| Claim | Status |
|---|---|
| Procedure transfers to string inputs | **YES (6/6)** |
| Scaled-ratio grammar needed | **YES** |
| Base features remain hand-specified | **YES** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO41_STRINGS_*` (v1), `RSI_HO41B_STRINGS_*` (v1), `RSI_HO41B_STRINGS_V2_*` (+ RFC-3161 `.tsr`)
- `verify_ho41b_strings.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho41_string_suite.py`, `ho41b_string_suite.py`
- External replication: **0**
