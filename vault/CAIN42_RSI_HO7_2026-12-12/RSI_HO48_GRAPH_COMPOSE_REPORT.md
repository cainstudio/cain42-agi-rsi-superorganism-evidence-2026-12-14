# GRAPH COMPOSITION SUITE — 4/6, BUT PROHIBITIVE COMPUTE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

Graph composition targets (density, average degree, edges-per-node percentage,
degree variance numerator, degree-sum over edges, tree condition), with the
scaled-ratio grammar from HO-41b v2. 8 fresh seeds.

## 2. Result

**Solve 0.6875 (4.125/6), 4,337,286 ops, 0 FP → `GRAPH_COMPOSE_PARTIAL`.**

| Task | Solve | Programme |
|---|---:|---|
| avg_degree | 1.00 | `1*deg_sum//n_nodes` |
| edges_per_node_pct | 1.00 | `1*(n_edges*100)//n_nodes` |
| deg_var_num | 1.00 | `-1*deg_sum*deg_sum + 1*deg_sum_sq*n_nodes` |
| deg_sum_over_edges | 1.00 | `1*deg_sum//n_edges` |
| density_pct | 0.00 | — |
| tree_flag | 0.125 | spurious conditional fit on 1/8 seeds |

## 3. Two distinct failures

1. **density_pct** needs `200*edges // (n*(n-1))` — a **product inside the
   denominator**, absent from the grammar (`f//g`, `(f*m)//g`, but not
   `f//(g*h)`).
2. **tree_flag** is a **conditional** (`edges == n − components`), which no
   arithmetic form expresses; a spurious fit passed visible data on one seed.

## 4. The scalability problem

Ops are **4.34 million per seed** — the augmented grammar (~2,000 candidates)
times an exhaustive pair loop is combinatorially explosive. The coverage result is
real, but the procedure is **not compute-viable** in this form.

## 5. Status

| Claim | Status |
|---|---|
| Scaled-ratio composition works on graph targets | **YES (4/6)** |
| Product-in-denominator grammar | **NO** |
| Conditional constructs | **NO** |
| Compute-viable at this scale | **NO (4.3M ops)** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO48_GC_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO48_GC_RESULTS.json`
- Code: `cain/meta_evo_v10/ho48_graph_compose.py`
- External replication: **0**
