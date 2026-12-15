# AUTOMATA/BOOLEAN PRIMITIVES — 100% ON THE 8-DOMAIN SUITE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Predeclared primitive class

General stateful/boolean sequence features: `period`, `n_trans`, `n_01`, `n_10`,
`parity_len`, `alt_sum`, `xor_adj`, `and_adj`, `or_adj`, `n_runs`, `max_run`,
`distinct_2grams`, `distinct_3grams`, `sum_mod2/3/5`.

Applied beneath the all-lever engine (engine 1000, layer ≤250 ops), 8 seeds.

## 2. Result

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| ALL | 0.9453 | 11,662 | 0 |
| **ALL + AB layer** | **1.0000** | 11,824 | 0 |

- **+0.0547** (95% CI +0.0407 to +0.0687), **8/8 wins**.
- Ops ratio **1.0139×**.
- **`AB_PRIMITIVES_SUPPORTED`**, zero false positives.

Per-domain gains: program_transformation +0.156, information_theory +0.141,
automata +0.078, optimization +0.063; four domains unchanged (already solved).

## 3. What this establishes

The two weak domains were exactly the stateful/boolean ones. A small,
predeclared, general primitive class closes the remaining gap at 1.4% extra
compute. The 8-domain suite is now **fully saturated** by the composed system.

## 4. Honest boundary

- The class was motivated by public domain names (automata, symbolic logic), not
  by hidden task IDs.
- The suite is now saturated (1.000); further claims require a new held-out family.
- This is first-order coverage, not general reasoning.
- External replication remains **0**.

## 5. Evidence

- `RSI_HO46_AB_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO46_AB_RESULTS.json`
- `verify_ho46_ab.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho46_ab_primitives.py`
- External replication: **0**
