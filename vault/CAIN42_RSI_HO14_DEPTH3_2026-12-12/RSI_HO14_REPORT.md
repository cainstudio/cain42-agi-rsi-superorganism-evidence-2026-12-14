# RSI-HO-14 — DEPTH-3 COMPOSITION: REPRESENTATION VS SEARCH POLICY

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`DEPTH3_REPRESENTATION_SUPPORTED`**
**Policy at 600 ops:** `POLICY_SUPERIOR` · **at 300 ops:** `POLICY_NOT_SUPERIOR`
**Prereg SHA-256:** `37b1755b623d397ceb4b953e1a407f77a6db5df3a2d3e38ce7146508b8163e84`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Pre-registration note.** v2 was frozen at 08:02:15Z and crashed before any
> result was written (a variable-name collision). Its bytes and timestamp are
> preserved as `*_V2_ABORTED`. v3 reuses the identical seeds, tasks, arms,
> budgets and hypotheses with the one-line fix; this report binds to v3.

## 1. Design

Depth-3 targets `reducer(atom2(atom1(x)))` over five new primitives absent
from the frozen engine. Two budgets: 600 (capability) and 300 (compute-
constrained). 24 dev and 24 disjoint held-out seeds; 8 unseen held-out
depth-3 pairs. Arms: frozen v4 engine, new-primitive structured/random
depth-3, existing-atom structured/random depth-3.

## 2. Results at 600 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| `V4_ALL` | 0.0625 | 0.0000 | 3391 |
| `D3_NEW_STRUCT` | 1.0000 | 1.0000 | 3757 |
| `D3_NEW_RANDOM` | 0.8819 | 0.8073 | 4082 |
| `D3_EXIST_STRUCT` | 0.1042 | 0.0000 | 6816 |
| `D3_EXIST_RANDOM` | 0.1250 | 0.0000 | 6675 |

## 3. Results at 300 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| `V4_ALL` | 0.0243 | 0.0000 | 2952 |
| `D3_NEW_STRUCT` | 0.5382 | 0.3802 | 3240 |
| `D3_NEW_RANDOM` | 0.6007 | 0.4167 | 3175 |
| `D3_EXIST_STRUCT` | 0.0833 | 0.0000 | 3536 |
| `D3_EXIST_RANDOM` | 0.1007 | 0.0000 | 3507 |

## 4. Contrasts

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| 600_NEW_minus_V4 | +0.9375 | [0.911554, 0.963446] | 24/0/0 |
| 600_NEW_minus_EXIST | +0.8958 | [0.874438, 0.917229] | 24/0/0 |
| 600_NEW_minus_RANDOM | +0.1181 | [0.088855, 0.147256] | 21/3/0 |
| 600_held_NEW_minus_V4 | +1.0000 | [1.0, 1.0] | 24/0/0 |
| 300_NEW_minus_V4 | +0.5139 | [0.467864, 0.559913] | 24/0/0 |
| 300_NEW_minus_RANDOM | -0.0625 | [-0.139642, 0.014642] | 5/3/16 |
| 300_held_NEW_minus_V4 | +0.3802 | [0.30976, 0.450657] | 24/0/0 |

## 5. Gates

| gate | outcome |
|---|---|
| H1_floor | PASS |
| H2_representation | PASS |
| H3_necessity | PASS |
| H4_policy | PASS |
| H5_transfer | PASS |
| H6_low_budget | PASS |

## 6. Compute

- 480 runs; **1,682,190** actual ops; 237 rejected false-positive candidates.

## 7. Interpretation

The new primitives plus depth-3 composition lift solve from the v4 floor
to ceiling, and the frozen atom catalog does not substitute. The search
policy is budget-dependent: structured enumeration is superior at 600 ops
but not at 300, where a compute-matched random search is at least as good.
Representation, not search order, is the robust causal ingredient.

Limits: tasks are constructed from the new catalog; this is not open-ended
compositional generalization. No external replication (0).

## 8. Exact next experiment

**Primitive induction.** Learn new atoms from task residuals instead of
hand-adding them, and preregister a conditional lift over an equal-size
random-primitive control at 600 ops. Falsifier: induced atoms do not beat
random atoms at equal budget.
