# STAGED GRAMMAR — 570× CHEAPER, BUT COVERAGE DROPS TO 0.625

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

- Correlation prefilter to top 40 candidates, then singles + pairs.
- New constructs: `f//(g*h)`, `(f*m)//(g*h)`, `EQ(f,g)` (equality flag), plus a
  `n_minus_comp` feature.
- Budget cap: 20,000 ops per task.

## 2. Result (8 seeds)

**Solve 0.625 (3.75/6), 7,592 ops/task, 0 FP → `STAGED_PARTIAL`.**

| Task | Solve | Programme |
|---|---:|---|
| avg_degree | 1.00 | `deg_sum//n_nodes` |
| **tree_flag** | **0.875** | **`1*EQ(n_components, n_nodes_minus_edges)`** |
| edges_per_node_pct | 0.875 | `(n_edges*100)//n_nodes` |
| deg_sum_over_edges | 0.75 | `deg_sum//n_edges` |
| deg_var_num | 0.25 | correct form found on 2/8 seeds |
| density_pct | 0.00 | — |

## 3. What the staging bought and cost

- **Compute: 4.34M → 7,592 ops/task (≈570× cheaper).** The procedure is now
  compute-viable.
- **Coverage: 0.6875 → 0.625.** The prefilter drops useful candidates; three
  tasks are intermittently solved (spurious fits or missed candidates).
- The **equality construct works**: `tree_flag` is solved by
  `EQ(n_components, n_nodes_minus_edges)` on 7/8 seeds.
- `density_pct` still fails: it needs `n*(n−1)` — a **subtraction inside a
  product** (`f//(g*(h−1))`), which the grammar lacks.

## 4. Status

| Claim | Status |
|---|---|
| Staged search is compute-viable | **YES (7.6k ops/task)** |
| Coverage ≥0.75 at bounded compute | **NO (0.625)** |
| Equality/conditional construct works | **YES (7/8)** |
| Subtract-inside-product construct | **NO** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO49_STAGED_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO49_STAGED_RESULTS.json`
- Code: `cain/meta_evo_v10/ho49_staged.py`
- External replication: **0**
