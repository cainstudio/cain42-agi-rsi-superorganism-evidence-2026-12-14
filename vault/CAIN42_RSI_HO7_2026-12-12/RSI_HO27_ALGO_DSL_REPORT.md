# ALGORITHMIC DSL EXTENSION — 8/8 NOVEL TASKS, 5 BY COMPOSITION

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Predeclared extension

Added before the run:

- list->list atoms: `prime_flags`, `local_min_flags`, `inc_run_lengths`, `alt_signed`
- direct list->int operators: `inversion_count`, `lis_length`, `fold_gcd`

Composed with the frozen reducers (plus `fold_gcd`) and the existing order and
run-length atoms.

## 2. Result on the predeclared novel suite (16 fresh seeds)

**Solve 1.0000 (8/8)**, 3,344 ops, **0 FP**, 16/16 seeds → `ALGO_DSL_COVERS`.

| Task | Programme | Type |
|---|---|---|
| prime_count | `sum(prime_flags(x))` | **composition** |
| mode_freq | `longest_const_run(sort_asc(x))` | **composition** |
| inc_run_longest | `max(inc_run_lengths(x))` | **composition** |
| local_min_count | `sum(local_min_flags(x))` | **composition** |
| alt_sum | `sum(alt_signed(x))` | **composition** |
| inv_count | `inversion_count(x)` | direct |
| gcd_list | `fold_gcd(x)` | direct |
| lis_len | `lis_length(x)` | direct |

## 3. What this shows

- The **synthesis engine generalizes compositionally**: 5 of 8 novel tasks were
  solved by composing a *new* list->list atom with an *existing* reducer
  (`sum`, `max`, `longest_const_run`). Neither component alone solves them.
- The remaining 3 required a direct operator, because their computation is a
  single algorithmic construct (inversion count, LIS, gcd fold).
- **The bottleneck is primitive invention, not composition.** Once the atoms
  exist, the engine uses them correctly and cheaply (3.3k ops, 0 FP).

## 4. Honest boundary

- The atoms/operators are **hand-specified**. This is coverage by construction,
  not autonomous invention.
- It does not yet show that CAIN-42 can *discover* `prime_flags`, `inversion_count`
  or `lis_length`; those need loops/recursion that the current DSL lacks.

## 5. Status

| Claim | Status |
|---|---|
| Richer DSL covers the novel class | **YES (8/8)** |
| Composition solves novel tasks without a direct operator | **YES (5/8)** |
| Atoms were invented autonomously | **NO (hand-specified)** |
| Recursive layer compensates for missing primitives | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO27_ALGO_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO27_ALGO_RESULTS.json`
- `verify_ho27_algo.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/algo_atoms.py`, `ho27_algo_eval.py`
- External replication: **0**
