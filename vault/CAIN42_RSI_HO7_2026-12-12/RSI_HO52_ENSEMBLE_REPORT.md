# BOOTSTRAP-ENSEMBLE SELECTOR — NEGATIVE; HO-50 STILL BEST

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

Collect up to 20 exact visible fits (singles and pairs) from the HO-50 staged
grammar, bootstrap-refit each 5 times on the visible rows, and choose the most
coefficient-stable candidate (accept stability ≥0.6).

## 2. Result (8 seeds)

**Solve 0.7083, 14,314 ops/task, 0 FP → `ENSEMBLE_PARTIAL`.**

| Task | Solve |
|---|---:|
| density_pct | 1.00 |
| edges_per_node_pct | 1.00 |
| avg_degree | 0.875 |
| tree_flag | 0.75 |
| deg_sum_over_edges | 0.50 |
| deg_var_num | 0.125 |

This is **worse** than HO-50 (0.792 at 9,982 ops/task).

## 3. Interpretation

Bootstrap stability does not separate the true forms reliably at these sample
sizes: true and spurious fits both show unstable coefficients when the visible
set is only ~22 examples. The ensemble also costs 43% more compute.

The selector line is now exhausted across five variants:

| Variant | Solve |
|---|---:|
| greedy (HO-32) | 0.50 |
| hierarchical (HO-38/49) | 0.63–0.83 |
| OMP (HO-39) | 0.77 |
| agreement (HO-51) | 0.73 |
| **bootstrap ensemble (HO-52)** | **0.71** |
| **simple top-60 first-fit (HO-50)** | **0.79** |

## 4. Status

| Claim | Status |
|---|---|
| Bootstrap ensemble improves selection | **NO (0.708)** |
| HO-50 remains best | **YES (0.792)** |
| Selector variants exhausted | **YES (5 tried)** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO52_ENSEMBLE_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO52_ENSEMBLE_RESULTS.json`
- Code: `cain/meta_evo_v10/ho52_ensemble.py`
- External replication: **0**
