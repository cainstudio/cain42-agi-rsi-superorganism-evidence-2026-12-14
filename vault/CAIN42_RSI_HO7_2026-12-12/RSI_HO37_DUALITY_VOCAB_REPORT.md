# VOCABULARY INVENTION BY DUALITY — 4/6; TWO SPECIFIC GAPS REMAIN

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Rule (declared before the run)

- `n_pos` present ⇒ add complements `n_neg = count(v<0)`, `n_zero = count(v==0)`.
- `sum`, `sum_abs` present ⇒ add `sum_pos = (sum+sum_abs)//2`,
  `sum_neg = (sum_abs-sum)//2`.

The HO-36 selection machinery is run unchanged.

## 2. Iterations

- v1: **0.333** — a stale module-level feature-name list (`BN`) meant the derived
  features were never proposed. Implementation bug, preserved.
- v2 (fresh seeds): **0.6667 (4/6), 19,440 ops, 0 FP → `DUALITY_VOCAB_PARTIAL`**.

## 3. v2 detail

| Task | Solve | Programme |
|---|---:|---|
| zero_count | **1.00** | `1*n_zero` (new feature) |
| mean_pos | **1.00** | `1*sum_pos//n_pos` (new feature) |
| abs_mean | 1.00 | `1*sum_abs//len` |
| sum_pos_minus_neg | 1.00 | `sum` (identity simplifies) |
| pos_minus_neg | 0.00 | — |
| pos_over_zero_plus1 | 0.00 | — |

## 4. The two specific gaps

1. **pos_minus_neg** requires a 2-term expression (`n_pos - n_neg`). The beam
   budget (8,250 ops) allows ~1,375 fits; depth-2 needs ~12,450. **Search-budget
   truncation**, not expressibility.
2. **pos_over_zero_plus1** needs `n_pos // (n_zero + 1)`. Offset denominators
   (`g + c`) are **not in the proposal grammar**.

## 5. What this shows

The duality rule does extend the vocabulary and the selection machinery **uses**
the new features (`n_zero`, `sum_pos`). But coverage is limited by search budget
and proposal grammar, not by the rule itself.

## 6. Status

| Claim | Status |
|---|---|
| Duality rule adds usable base features | **YES** (2 tasks) |
| Extended vocabulary covers the suite | **NO (4/6)** |
| Failures are expressibility limits | **NO** — budget and offset-grammar gaps |
| External replication | **0** |

## 7. Evidence

- `RSI_HO37_DUALITY_PREREGISTRATION.json` (+ `.tsr`), `..._RESULTS.json` (v1)
- `RSI_HO37_DUALITY_V2_PREREGISTRATION.json` (+ `.tsr`), `..._V2_RESULTS.json`
- Code: `cain/meta_evo_v10/ho37_duality_vocab.py`
- External replication: **0**
