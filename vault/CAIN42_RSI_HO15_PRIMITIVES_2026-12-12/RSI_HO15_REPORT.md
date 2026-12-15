# RSI-HO-15 — PRIMITIVE CONSTRUCTION FROM A BASE DSL

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`PRIMITIVE_CONSTRUCTION_SUPPORTED`** · **`POLICY_NOT_SUPERIOR`**
**Prereg SHA-256:** `fc3afb66e8b3bce2b66cc8483d27115a2d829f00dd7f8bb73d0ef18776e6e556`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Tasks are calibrated so that no base-catalog program fits
> their visible splits; hidden evaluation is never consulted. The 10-op base DSL
> constructs depth-2 atoms. The constructed catalog is the causal ingredient;
> structured search order is not superior to compute-matched random search.

## 1. Design

A 10-op base DSL constructs depth-2 atoms. Tasks are calibrated so that
**no base-catalog program fits the candidate-visible splits**; hidden
evaluation is never consulted during calibration. 24 dev and 24 disjoint
held-out seeds; budgets 800 and 400.

## 2. Results at 800 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| `V4_ALL` | 0.0347 | 0.0556 | 3457 |
| `BASE` | 0.0000 | 0.0000 | 1436 |
| `DSL_STRUCT` | 0.8924 | 0.9479 | 5410 |
| `DSL_RANDOM` | 0.9410 | 0.9340 | 4856 |

## 3. Results at 400 ops

| arm | dev | dev ops/task |
|---|---:|---:|
| `V4_ALL` | 0.0347 | 3276 |
| `BASE` | 0.0000 | 1436 |
| `DSL_STRUCT` | 0.4306 | 3803 |
| `DSL_RANDOM` | 0.4931 | 3584 |

## 4. Contrasts

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| 800_NEW_minus_BASE | +0.8924 | [0.847748, 0.936975] | 24/0/0 |
| 800_NEW_minus_RANDOM | -0.0486 | [-0.098293, 0.001071] | 4/8/12 |
| 800_held_NEW_minus_BASE | +0.9479 | [0.920829, 0.975005] | 24/0/0 |
| 400_NEW_minus_BASE | +0.4306 | [0.383375, 0.477736] | 24/0/0 |

## 5. Gates

| gate | outcome |
|---|---|
| H1_floor | PASS |
| H2_construction | PASS |
| H3_transfer | PASS |
| H4_low_budget | PASS |
| H5_policy | FAIL |

## 6. Compute

- 288 runs; **994,315** actual ops; 19 rejected false-positive candidates.

## 7. Interpretation and limits

The constructed atom catalog solves calibrated tasks that the base catalog
cannot fit; the gain survives unseen held-out tasks and a 400-op budget.
The structured search policy is reported separately and is not assumed
superior. The DSL is still hand-specified: atoms are constructed, but the
base ops and grammar are given. This is primitive *construction*, not
open-ended primitive invention. No external replication (0).

## 8. Exact next experiment

**Grammar induction.** Replace the hand-specified base ops with a learned
or induced op set, and preregister a lift over an equal-size random-op
grammar at 800 ops. Falsifier: induced ops do not beat random ops.
