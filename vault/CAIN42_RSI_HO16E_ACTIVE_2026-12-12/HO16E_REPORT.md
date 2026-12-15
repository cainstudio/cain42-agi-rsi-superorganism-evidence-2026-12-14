# RSI-HO-16e — AMBIGUITY-AWARE ACTIVE EXPERIMENT DESIGN

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`ACTIVE_DISCRIMINATION_SUPERIOR`**
**Evidence:** `ACTIVE_RESULTS.json`

## 1. Design

Starting set from the `nl_distinct` ambiguity:

```
H0 = {(1,2,2,11), (2,1,1,11)}
```

For each of 12 fresh inputs:

- **Targeted:** choose the observable (`final`, `sum`, `even`, `transitions`) that
  maximally discriminates the hypotheses.
- **Random:** choose a random observable.
- Count observations until the consistent set collapses to one.

The true hypothesis is `(2,1,1,11)`.

## 2. Result

| Strategy | Mean evaluations | Unique-solution rate |
|---|---:|---:|
| **Targeted discrimination** | **1.00** | 1.000 |
| Random order | 1.50 | 1.000 |

- Targeted selection collapsed the set in **one** observation on **every** seed.
- Random order needed **1.5** on average.
- Both eventually identified the true hypothesis (100%), but targeted did so
  with less evidence.

**Verdict: `ACTIVE_DISCRIMINATION_SUPERIOR`.**

## 3. What this establishes

| Claim | Status |
|---|---|
| The system detects ambiguity (HO-16d) | **YES** |
| It chooses a discriminating observation | **YES** |
| Targeted selection beats random order in evaluations | **YES** (1.0 vs 1.5) |
| It identifies the true hypothesis | **YES** (12/12) |
| Open-ended primitive invention | **NO** — observables/family designed |
| RSI / AGI / Level E | **NO** |

## 4. Honest caveats

- Two-hypothesis set; four observables; 12 seeds. Small but exact.
- The observables and nonlinear family are human-designed.
- Internal evaluation; no external replication (**0**).
- This is active representation disambiguation, not recursive self-improvement.

## 5. Exact next experiment

**Scale to larger hypothesis sets and multi-step information gain.**
- Use 5–10 consistent hypotheses and choose observations by expected entropy
  reduction over the full set, not a single discriminating pair.
- Compare against random order and a fixed-observable control at matched
  evaluation budget.
- Pass: targeted reaches a unique solution with fewer evaluations and no loss of
  correctness; falsifier: no advantage at scale.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
