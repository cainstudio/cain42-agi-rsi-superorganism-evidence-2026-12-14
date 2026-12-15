# GRAPH-STRUCTURED SUITE — 6/6 (TRANSFER CONFIRMED, EXTRACTOR-DOMINATED)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

Small undirected graphs as adjacency lists. A generic graph extractor produces
`n_nodes`, `n_edges`, degree statistics, isolated/leaf counts, components,
triangles, odd-degree count, and simple derived quantities. The unchanged
procedure (singles + all pairs, train-only fit, shifted holdout, |c| ≤ 3) is used.

Six tasks: edges, degree range, isolated nodes, components, leaves, triangles.
8 fresh seeds.

## 2. Result

**Solve 1.0000 (6/6), 300 ops, 0 FP → `GRAPH_SUITE_PASS`.**

Every task solved by a single base feature:

| Task | Programme |
|---|---|
| n_edges | `1*n_edges` |
| deg_range | `1*deg_max_minus_min` |
| n_isolated | `1*n_isolated` |
| n_components | `1*n_components` |
| n_leaves | `1*n_leaves` |
| n_triangles | `1*n_triangles` |

## 3. Interpretation

The procedure transfers to a **fourth structural category**, but this suite is
**extractor-dominated**: each target is a single aggregate the extractor already
computes. It confirms transfer of the procedure, not composition power.

A fair follow-up must use targets that are **compositions** of base graph
features (density, average degree, tree condition, degree variance), forcing the
pair/ratio machinery to do real work.

## 4. Status

| Claim | Status |
|---|---|
| Procedure transfers to graphs | **YES (6/6)** |
| Suite tests composition | **NO** (single-feature targets) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO47_GRAPH_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO47_GRAPH_RESULTS.json`
- Code: `cain/meta_evo_v10/ho47_graph_suite.py`
- External replication: **0**
