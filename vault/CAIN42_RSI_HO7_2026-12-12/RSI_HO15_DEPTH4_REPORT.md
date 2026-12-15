# DEPTH-4 COMPOSITION — NOT SUPPORTED AT EQUAL BUDGET

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Hypothesis

The ablation showed composition is load-bearing. If deeper composition is the
right direction, then spending the marginal 400 ops on **depth-4 chains**
(`reducer(atom2(atom1(x)))`) should beat spending them on more engine search.

## 2. Equal-budget test

- **A**: frozen engine alone, budget 1000 ops.
- **B**: frozen engine, budget 600, then depth-4 chains with the remaining 400
  ops (cap 400 candidates, same train/val/adv/test/hidden validation).

24 fresh seeds, 42 protected tasks, fixed modal lever map.

| Arm | Solve | Ops | FP | Depth-4 solves |
|---|---:|---:|---:|---:|
| **A (engine 1000)** | **0.7688** | 24,819 | 0 | 0 |
| B (engine 600 + depth-4) | 0.6131 | 23,787 | 0 | 54 |

- B − A: **−0.1558** (95% CI −0.1834 to −0.1281).
- **0/24 wins.**
- Ops ratio: **0.9584×**.
- **Verdict: `DEPTH4_NOT_SUPPORTED`.**

## 3. Why it failed

Depth-4 did solve 54 task-instances that the 600-op engine pass missed — the
primitive is not inert. But the frozen engine's **curated depth-3 recipes** are
far more efficient per op than generic depth-4 enumeration. Cutting the engine
budget from 1000 to 600 costs much more than depth-4 recovers.

So the marginal 400 ops are better spent on the engine's targeted search than on
brute-force deeper chaining.

## 4. What this teaches

"Composition is load-bearing" does **not** imply "more composition depth is
always better." The value is in the **targeted** composition recipes, not in the
depth number. A useful next primitive must add *curated* compositional structure
(e.g., reusable sub-program abstraction, or targeted depth-4 patterns), not
enumerate a larger generic chain space.

This is consistent with the parallel v9 lineage's approach (HO-14: new atoms and
a general depth-3 synthesizer), which adds structure rather than brute depth.

## 5. Status

| Claim | Status |
|---|---|
| Depth-4 beats 400 more ops of engine search | **NO** (−0.1558, 0/24) |
| Depth-4 solves some tasks | **YES** (54 instances) |
| Generic deeper chaining is the right next step | **NO** |
| Curated compositional structure is promising | **UNTESTED**, next objective |
| External replication | **0** |

## 6. Evidence

- `RSI_HO15_DEPTH4_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO15_DEPTH4_RESULTS.json`, `RSI_HO15_DEPTH4_RAW.json`
- Code: `cain/meta_evo_v10/depth4_wrapper.py`,
  `cain/meta_evo_v10/phase_ho15_depth4.py`
- No edits to `cain/meta_evo_v4/`; the HO-13 code-hash seal is preserved.
- External replication: **0**
