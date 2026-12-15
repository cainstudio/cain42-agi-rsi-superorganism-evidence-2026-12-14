# MDL SELECTOR — 0.792, NO GAIN; SELECTOR LINE CLOSED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

Collect up to 30 exact visible fits from the staged grammar, rank by an MDL
criterion (terms × log2(n) + coefficient bits + name length), and take the
minimum. This was the last principled selector (complexity-penalized) not yet
tried.

## 2. Result (8 seeds)

**Solve 0.7917 (4.75/6), 11,984 ops/task, 0 FP → `MDL_PARTIAL`.**

| Task | Solve |
|---|---:|
| density_pct | 1.00 |
| avg_degree | 1.00 |
| edges_per_node_pct | 1.00 |
| tree_flag | 0.875 |
| deg_sum_over_edges | 0.625 |
| deg_var_num | 0.25 |

Identical coverage to HO-50 (0.792) at ~20% more compute.

## 3. Preregistered falsifier met

Six selector variants have now been fairly tested:

| Selector | Solve |
|---|---:|
| greedy | 0.50 |
| hierarchical | 0.63–0.83 |
| OMP | 0.77 |
| agreement | 0.73 |
| bootstrap ensemble | 0.71 |
| **MDL (last principled attempt)** | **0.79** |
| **simple top-60 first-fit (best)** | **0.79** |

None reaches 0.90. Per the preregistered falsifier, **the selector line is
closed**: the limit is small-sample selection (~22 visible examples), not
selection cleverness.

## 4. Status

| Claim | Status |
|---|---|
| MDL selector improves on simple first-fit | **NO** |
| Any selector reaches ≥0.90 | **NO** |
| Selector line | **CLOSED** |
| Best measured configuration | **HO-50: 0.792 at ~10k ops/task** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO53_MDL_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO53_MDL_RESULTS.json`
- Code: `cain/meta_evo_v10/ho53_mdl.py`
- External replication: **0**
