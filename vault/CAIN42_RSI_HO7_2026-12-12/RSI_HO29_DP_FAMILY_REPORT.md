# PARAMETERIZED STATEFUL DP FAMILIES — HELD-OUT COVERAGE 4/4

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

Two **parameterized general combinators**, not task-specific functions:

- `pair_count(pred)`, `pred ∈ {gt, lt, eq, sum_gt_0, sum_lt_0, diff_gt_2}`
- `subseq_len(mode)`, `mode ∈ {inc, dec}`

A held-out micro-suite uses parameter values **different** from the motivating
tasks: `equal_pairs` = eq, `positive_sum_pairs` = sum_gt_0, `inc_pairs` = lt,
`lds_len` = dec. 16 fresh seeds.

## 2. Result

**Solve 1.0000 (4/4)**, 1,156 ops, **0 FP** → `DP_FAMILY_COVERS`.

The engine selected the correct parameter in every case:

| Task | Selected programme |
|---|---|
| equal_pairs | `dp:pair_count(eq)` |
| positive_sum_pairs | `dp:pair_count(sum_gt_0)` |
| inc_pairs | `dp:pair_count(lt)` |
| lds_len | `dp:subseq_len(dec)` |

## 3. What this shows

A **parameterized** stateful combinator generalizes across parameter values: the
engine does not just match one target, it selects the right predicate/mode for
each held-out task. This is genuine within-family generalization, and it closes
the stateful-DP gap identified in HO-28.

## 4. Honest boundary

- The **parameter space** (`pred` and `mode` sets) is hand-specified.
- The remaining invention question is whether the system can *derive* that such a
  parameter space should exist, and which values it needs — not just select within
  a given one.
- The suite is small (4 tasks); it demonstrates a mechanism, not broad capability.

## 5. Status

| Claim | Status |
|---|---|
| Parameterized DP families cover held-out parameter values | **YES (4/4)** |
| Correct parameter selected per task | **YES** |
| Parameter space invented autonomously | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO29_DP_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO29_DP_RESULTS.json`
- `verify_ho29_dp.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/dp_family.py`, `ho29_dp_family.py`
- External replication: **0**
