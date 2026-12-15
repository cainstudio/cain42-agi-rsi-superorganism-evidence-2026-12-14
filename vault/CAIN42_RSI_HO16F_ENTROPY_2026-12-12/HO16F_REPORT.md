# RSI-HO-16f — SCALED ACTIVE EXPERIMENT DESIGN (7 HYPOTHESES)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SCALED_ACTIVE_DESIGN_SUPERIOR`**
**Evidence:** `ENTROPY_RESULTS.json`

## 1. Design

- `H0` = **7** nonlinear parameters consistent with `nl_transitions` on two dev
  inputs (true `(2,1,1,11)` retained).
- For each of 12 fresh inputs, choose the observable with the **lowest expected
  posterior set size** (entropy proxy), observe the true outcome, filter, repeat.
- Controls at the same budget: random observable, fixed observable (`final`).
- Unresolved cases are **censored at 6 evaluations** (not dropped).

## 2. Result

| Strategy | Success@1 | Unique rate | Mean evals (censored) |
|---|---:|---:|---:|
| **Targeted (entropy)** | **1.000** | **1.000** | **1.000** |
| Random | 0.417 | 0.917 | 2.250 |
| Fixed (`final`) | 0.583 | 0.583 | 3.083 |

Targeted selection resolved the 7-hypothesis set in **one observation on every
seed**. Random needed 2.25 evaluations on average and still failed in 1/12 cases;
fixed failed in **5/12**.

## 3. Correction note

The first run of this analysis compared mean evaluations only over *successful*
runs, which made the fixed strategy look tied at 1.0 while ignoring its 5/12
failures. The metric was corrected to **censor unresolved cases at the budget**;
the corrected comparison is above. The raw per-seed counts are preserved.

## 4. What this establishes

| Claim | Status |
|---|---|
| Detect a 7-way ambiguity (HO-16d lineage) | **YES** |
| Choose the maximally informative observation | **YES** (entropy proxy) |
| Resolve in one observation | **YES** (12/12) |
| Beat random and fixed at matched budget | **YES** |
| Open-ended primitive invention | **NO** — family/observables designed |
| RSI / AGI / Level E | **NO** |

## 5. Honest caveats

- 7 hypotheses, 5 observables, 12 fresh inputs; small but exact.
- The observables and nonlinear family are human-designed.
- Internal evaluation; no external replication (**0**).
- This is active representation disambiguation, not recursive self-improvement.

## 6. Exact next experiment

**Move from observable selection to experiment selection in the research loop.**
- Hypotheses = competing mechanism explanations (not parameter tuples).
- Actions = experiments with different cost and expected information gain.
- Policy = choose the experiment minimizing expected posterior entropy per unit
  compute; compare to random and fixed-order experiment schedules.
- Pass: fewer experiments to a decisive result at matched compute; falsifier: no
  advantage.

## 7. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
