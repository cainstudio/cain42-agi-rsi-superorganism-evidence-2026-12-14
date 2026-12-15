# RESULT ALGEBRA — DERIVING WITHHELD STATISTICS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

A **result-algebra layer** composes scalar feature outputs:

```
a*f1 + b*f2 + c,  a,b in {-2,-1,1,2},  c in {-5..5}
```

over features `{total_pairs, gt_pairs, eq_pairs, lt_pairs, sum, max, min, len}`.
This allows deriving a statistic that the flat map/reduce DSL cannot express.

## 2. Budget disclosure

Two preregistered runs:

1. **Small budget** (engine 600 + 500): solve **0.25** (3,754 ops) — the search
   space was truncated before the relevant feature pair. This is a budget
   artifact, not a capability result, and is preserved.
2. **Sized budget** (engine 600 + 4,000; fresh seeds): solve **1.0000** (7,065 ops,
   0 FP, 16/16).

The budget change is disclosed and justified by the declared search-space size.

## 3. Sized-budget result

| Task | Derived programme |
|---|---|
| inc_pairs | `1*lt_pairs` (direct feature) |
| non_eq_pairs | `-1*eq_pairs + 1*total_pairs` |
| non_gt_pairs | `1*eq_pairs + 1*lt_pairs` |
| shifted_sum | `-1*len + 1*sum` |

**Solve 1.0000 (4/4), 7,065 ops, 0 FP → `RESULT_ALGEBRA_COVERS`.**

Three of four tasks were solved by **deriving** the statistic from other
features, not by being given it. `non_gt_pairs` was derived as `eq + lt`, an
algebraically equivalent form chosen by the search.

## 4. What this shows

The architecture can **compose results arithmetically** to express a withheld
statistic. This is a first step toward parameter-space invention: the system is
no longer limited to selecting among pre-declared operators; it can build new
scalar functions from existing ones.

## 5. Honest boundary

- The feature set and the linear form are hand-specified.
- Only linear combinations of two features are covered; products, ratios, and
  conditionals are not.
- The suite is small (4 tasks).
- External replication remains **0**.

## 6. Status

| Claim | Status |
|---|---|
| Arithmetic result composition covers held-out statistics | **YES (4/4)** |
| Derives withheld statistics from others | **YES (3/4)** |
| Nonlinear combinations (products, ratios) | **NOT TESTED** |
| Full parameter-space invention | **NO** |
| External replication | **0** |

## 7. Evidence

- `RSI_HO30_ALGEBRA_PREREGISTRATION.json` (+ `.tsr`), `RSI_HO30_ALGEBRA_RESULTS.json`
- `RSI_HO30_ALGEBRA_BIG_PREREGISTRATION.json` (+ `.tsr`), `..._BIG_RESULTS.json`
- Code: `cain/meta_evo_v10/result_algebra.py`, `ho30_algebra.py`
- External replication: **0**
