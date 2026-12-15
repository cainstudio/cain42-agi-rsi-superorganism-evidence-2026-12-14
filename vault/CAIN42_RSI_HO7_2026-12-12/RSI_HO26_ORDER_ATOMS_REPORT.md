# ORDER/SORTING ATOMS — ONE NOVEL TASK SOLVED BY COMPOSITION

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Predeclared DSL extension

Five general order atoms: `sort_asc`, `sort_desc`, `rank_asc`, `prefix_max`,
`prefix_min`, composed with the frozen reducers and the existing run-length atoms.
These are general building blocks, not the target functions.

## 2. Result on the novel suite (16 fresh seeds)

| Task | Solve |
|---|---:|
| **mode_freq** | **1.00** |
| inv_count, gcd_list, prime_count, lis_len, inc_run_longest, local_min_count, alt_sum | 0.00 |

- Architecture solve: **0.125** (1/8), 3,488 ops, **0 FP**
- Verdict: **`ORDER_ATOMS_PARTIAL`**

The solving program is:

```
longest_const_run(sort_asc(x))
```

i.e. **sort the list, then take the longest constant run** — a genuine
composition of a new order atom with an existing reducer. Neither the order atoms
alone nor the reducers alone could solve `mode_freq`; together they do.

## 3. Interpretation

- This is real **compositional generalization within the DSL**: 1 of 8 novel
  tasks becomes expressible purely by composing new general atoms with old ones.
- It is also a stark limit: **7 of 8** novel tasks remain unreachable. Each
  requires its own algorithmic construct (inversions/DP, gcd/prime folds, LIS).
- The DSL extension yields *targeted* coverage, not broad generalization.

## 4. Status

| Claim | Status |
|---|---|
| General order atoms solve one novel task by composition | **YES** (`mode_freq`) |
| They solve the novel class broadly | **NO** (1/8) |
| Capability is catalog-dependent | **CONFIRMED** |
| Recursive layer compensates | **NO** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO26_ORDER_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO26_ORDER_RESULTS.json`
- Code: `cain/meta_evo_v10/order_atoms.py`, `ho26_order_eval.py`
- External replication: **0**
