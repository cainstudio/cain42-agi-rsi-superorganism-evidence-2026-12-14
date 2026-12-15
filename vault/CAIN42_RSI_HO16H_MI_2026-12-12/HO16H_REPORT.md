# RSI-HO-16h — EXACT MUTUAL-INFORMATION-PER-COST SELECTION

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`MI_COST_SELECTION_SUPERIOR`**
**Evidence:** `MI_RESULTS.json`

## 1. Design

- `H0` = 7 nonlinear hypotheses (true `(2,1,1,11)`).
- Costs: `final=1, sum=2, distinct=3, transitions=4, even=5`; budget 20.
- Policy: choose the observable maximizing **exact mutual information per unit
  cost**:
  `MI = log2|H| − Σ_g (|g|/|H|) log2|g|`.
- Controls: random, fixed (`final`), cheapest (`final`).
- **72 fresh inputs** (12 seeds × 6 test inputs).

## 2. Result

| Policy | Success rate | Mean cost (censored) |
|---|---:|---:|
| **Targeted (MI/cost)** | **1.000** | **1.819** |
| Random | 0.958 | 5.931 |
| Fixed / cheapest | 0.583 | 8.917 |

Targeted resolves the 7-hypothesis set on **every** input at **1.82** average
cost, versus **5.93** for random and **8.92** for fixed.

## 3. What this establishes

| Claim | Status |
|---|---|
| Exact MI/cost is a reliable selection objective | **YES** |
| It beats random and fixed at matched budget | **YES** |
| It resolves the HO-16g negative | **YES** — 16g used a bad proxy |
| The concept of cost-aware selection is sound | **YES (bounded)** |
| Open-ended primitive invention | **NO** — family/observables/costs designed |
| RSI / AGI / Level E | **NO** |

## 4. The lesson from HO-16g → HO-16h

HO-16g's posterior-size/cost proxy underperformed random. Replacing it with
**exact entropy reduction per cost** changed the outcome decisively. The failure
was in the **metric**, not the idea of cost-aware experiment selection.

## 5. Honest caveats

- 7 hypotheses, 5 designed observables, synthetic costs, 72 inputs.
- Internal evaluation; no external replication (**0**).
- This is active experiment selection in a synthetic representation problem, not
  recursive self-improvement.

## 6. Exact next experiment

**Apply MI/cost selection to a real research loop.**
- Hypotheses = competing **mechanism** explanations for an observed failure.
- Experiments = actual engine runs with different costs and outcome partitions.
- Policy = MI per compute; compare to random and fixed-order schedules.
- Pass: fewer engine runs to a decisive mechanism choice at matched compute;
  falsifier: no advantage outside the synthetic representation problem.

## 7. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
