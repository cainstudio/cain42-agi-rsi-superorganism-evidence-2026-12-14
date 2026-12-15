# NOVEL FUNCTION CLASS — ZERO COVERAGE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Predeclared novel suite

Eight functions requiring structure outside the current atom vocabulary were
declared before the run:

`inv_count`, `gcd_list`, `prime_count`, `lis_len`, `mode_freq`,
`inc_run_longest`, `local_min_count`, `alt_sum`

These require sorting/selection, number theory, or combinatorial DP. 16 fresh
seeds, standard split sizes.

## 2. Result

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| ALL + new atoms | **0.0000** | 3,049 | 0 |
| CM | **0.0000** | 6,097 | 0 |

Per-task solve is **0.00 on all eight tasks** for the architecture.

- Δ = 0.0000 (both at the floor)
- Ops ratio 0.5001×
- **Verdict: `NOVEL_CLASS_LIMIT`**

## 3. What this means

The 99.8–100% solve on the template suite is **template coverage**, not general
program synthesis. On functions requiring sorting, number theory, or DP, the
architecture has **zero** capability — the same as the nonrecursive control.

This is the most important boundary result in the program:

> CAIN-42's measured capability is a direct function of its primitive catalog.
> It does not generalize to new function classes at all until those classes are
> added as atoms. It is a template-matching synthesizer, not a general reasoner.

## 4. Implications

- The "99.9% / 1.000" headlines must always be read as **suite-specific**.
- The recursive-selection component cannot compensate for a missing primitive class.
- Adding more hand-specified atoms reproduces the same cycle (as HO-22/HO-24 showed).
- A genuine capability leap requires a richer DSL (recursion, sorting, number
  theory, DP) or a learned synthesizer that can invent such primitives — not more
  evaluation on the saturated template suite.

## 5. Status

| Claim | Status |
|---|---|
| Solves the template suite at ~100% | **YES** |
| Generalizes to a novel function class | **NO (0.0000)** |
| Capability is catalog-dependent | **CONFIRMED** |
| Recursive component compensates | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO25_NOVEL_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO25_NOVEL_RESULTS.json`
- Code: `cain/meta_evo_v10/novel_suite.py`, `ho25_novel_eval.py`
- External replication: **0**
