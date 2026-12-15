# STAGED GRAMMAR v2 — 0.792 AT ~10k OPS/TASK (430× CHEAPER THAN UNPRUNED)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Changes

- Added the **subtract-inside-product** construct `f//(g*(h−1))` and its scaled form.
- Staging widened from top-40 to top-60 by train correlation.
- Budget cap 20,000 ops/task.

## 2. Result (8 seeds, graph composition suite)

**Solve 0.7917 (4.75/6), 9,982 ops/task, 0 FP → `STAGED2_PASS`.**

| Task | Solve | Programme |
|---|---:|---|
| **density_pct** | **1.00** | `(deg_sum*100)//(n_nodes*(n_nodes-1))` |
| avg_degree | 1.00 | `deg_sum//n_nodes` |
| edges_per_node_pct | 1.00 | `(n_edges*100)//n_nodes` |
| **tree_flag** | **1.00** | `EQ(n_components, n_nodes_minus_edges)` |
| deg_sum_over_edges | 0.50 | `deg_sum//n_edges` |
| deg_var_num | 0.25 | correct form on 2/8 seeds |

## 3. What changed

- The subtract-inside-product construct **closed density** (0 → 1.00).
- Wider staging **stabilized tree_flag** (0.875 → 1.00).
- Compute is **9,982 ops/task vs 4,337,286** unpruned — **~430× cheaper**, with
  higher coverage (0.792 vs 0.687).
- Two tasks remain intermittent (deg variance, deg-sum/edges): the prefilter
  sometimes excludes the needed candidate or admits a spurious pair.

## 4. Status

| Claim | Status |
|---|---|
| Coverage ≥0.75 at ≤20k ops/task | **YES (0.792 at 9,982)** |
| Subtract-inside-product construct | **YES** |
| Equality construct | **YES** |
| All tasks stable across seeds | **NO** (two intermittent) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO50_STAGED2_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO50_STAGED2_RESULTS.json`
- `verify_ho50_staged2.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho50_staged2.py`
- External replication: **0**
