# PRIM-2 budget falsification — the representational gap is structural, not budgetary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Label:** `ADVERSARIAL_NEGATIVE_CONTROL` (not a new capability claim)
**Question:** PRIM-2/XCOMP-1 reported engine solve 0.000 at 8,000 ops and called the gap
representational. Does that survive budgets 8× larger, or is it a budget effect?

## Design
Frozen PRIM-2 families (A `count_eq_max`, B `count_eq_min`, C `sum_idx_eq_max`), 4 fresh seeds
× 8 variants = **32 tasks per family**, engine ALL10 at **8,000 / 16,000 / 32,000 / 64,000 ops**.
384 runs total. No task or threshold was changed.

## Result

| family | solve @8k | @16k | @32k | @64k | mean ops @64k | max ops @64k |
|---|---:|---:|---:|---:|---:|---:|
| A count-max | 0.000 | 0.000 | 0.000 | 0.000 | 1,244.0 | 1,475 |
| B count-min | 0.000 | 0.000 | 0.000 | 0.000 | 1,244.0 | 1,475 |
| C idx-sum-max | 0.000 | 0.000 | 0.000 | 0.000 | 1,168.5 | 1,752 |

* **Solve stays 0.000 at every budget**, including 64,000 ops.
* **Ops saturate**: mean 1,168–1,244 and max 1,752 are far below even the 8,000 budget, and are
  identical at 8k and 64k. The engine exhausts its finite candidate space; extra budget cannot
  add a primitive that is not in the space.
* **0 false positives** at every budget.

## Interpretation

The "representational gap" claim is **supported at 64k**, eight times the published budget.
The engine's space is finite (18 atoms × 11 reducers, 8 depth-3 recipes, plus micro-IR), and it
contains no global-context gating. This is a structural statement about *this* engine, not a
claim that no engine could solve the tasks.

## What this does not show

- It does not show that the invented primitive is the only or best solution.
- It does not test a different engine architecture.
- It is a same-team negative control; **external replication remains 0**.
- It does not substitute for re-executing the PRIM-2 confirmation; it bounds the baseline claim.

## Evidence

`falsify_budget.py` (reuses the frozen PRIM-2 generators and engine) ·
`PRIM2_BUDGET_FALSIFICATION.json` (384 raw rows: family, seed, variant, budget, solve, ops, FP).
Seal: RFC-6962 Merkle + internal Ed25519.
