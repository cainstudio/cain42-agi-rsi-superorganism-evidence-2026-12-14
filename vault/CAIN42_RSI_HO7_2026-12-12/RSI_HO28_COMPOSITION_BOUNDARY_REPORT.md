# COMPOSITION BOUNDARY — 6/8 NOVEL TASKS, TWO REQUIRE DP

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

With the richer DSL but the three *direct* operators disabled, how much of the
novel class is expressible by **composition alone** (atom x reducer)?

## 2. Result (16 fresh seeds)

**Solve 0.7500 (6/8)**, 3,692 ops, 0 FP.

| Task | Composition-only |
|---|---:|
| prime_count (`sum(prime_flags)`) | 1.00 |
| mode_freq (`longest_const_run(sort_asc)`) | 1.00 |
| inc_run_longest (`max(inc_run_lengths)`) | 1.00 |
| local_min_count (`sum(local_min_flags)`) | 1.00 |
| alt_sum (`sum(alt_signed)`) | 1.00 |
| gcd_list (`fold_gcd`) | 1.00 |
| **inv_count** | **0.00** |
| **lis_len** | **0.00** |

## 3. The precise boundary

Six of eight novel tasks are expressible compositionally once the atoms/reducers
exist. Only two remain:

- **inversion count** — requires order-dependent pairwise counting;
- **LIS length** — requires a dynamic-programming state.

Both need a **stateful DP construct** that the current map/reduce DSL does not
have. This is a much sharper statement than "the architecture cannot generalize":
the composition machinery works; the missing piece is a specific algorithmic
construct.

## 4. Status

| Claim | Status |
|---|---|
| Composition covers 6/8 novel tasks | **YES** |
| Two tasks need stateful DP | **YES (inv_count, lis_len)** |
| Adding direct operators covers 8/8 | **YES** (HO-27) |
| Autonomous invention of those operators | **NO** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO28_COMPOSITION_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO28_COMPOSITION_RESULTS.json`
- Code: `cain/meta_evo_v10/ho28_composition_only.py`
- External replication: **0**
