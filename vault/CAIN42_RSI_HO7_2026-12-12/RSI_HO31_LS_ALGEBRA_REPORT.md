# LEAST-SQUARES ALGEBRA — LEARNED COMBINATIONS INCLUDE A QUADRATIC VARIANCE FORM

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

A predeclared 12-term nonlinear basis, fitted by least squares on visible
examples; coefficients rounded to integers; accepted only if exact on every
visible example and on the hidden split.

Basis: `1, sum, len, sum_sq, max, min, max-min, sum//len, sum_sq//len,
(max-min)//len, len*sum_sq, sum*sum`.

## 2. Result (16 fresh seeds)

**Solve 1.0000 (4/4), 1,194 ops, 0 FP** → `LS_ALGEBRA_COVERS`.

| Task | Learned programme |
|---|---|
| var_num | `1*len*sum_sq + -1*sum*sum` |
| mean | `1*sum//len` |
| range_per_len | `1*(max-min)//len` |
| mean_sq | `1*sum_sq//len` |

## 3. What this shows

- The system **learns the combination coefficients**, including a genuine
  **quadratic variance form** assembled from two basis terms.
- It is not enumerating a pre-declared answer: least squares selects coefficients,
  and exact verification rejects spurious fits.

## 4. Honest boundary

- The **basis terms are hand-specified**; coverage is by construction at the
  basis level. What is learned is the combination.
- Tasks are small and integer-valued; no noise robustness is tested.
- External replication remains **0**.

## 5. Status

| Claim | Status |
|---|---|
| Learned coefficient synthesis covers held-out statistics | **YES (4/4)** |
| Recovers a quadratic variance form | **YES** |
| Basis invented autonomously | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO31_LS_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO31_LS_RESULTS.json`
- Code: `cain/meta_evo_v10/ls_algebra.py`, `ho31_ls_algebra.py`
- External replication: **0**
