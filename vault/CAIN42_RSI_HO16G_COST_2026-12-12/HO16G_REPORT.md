# RSI-HO-16g — COST-AWARE EXPERIMENT SELECTION (NEGATIVE)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`COST_AWARE_SELECTION_NOT_SUPERIOR`**
**Evidence:** `COST_RESULTS.json`

## 1. Design

Same 7-hypothesis nonlinear set as HO-16f. Observations now have costs:
`final=1, sum=2, distinct=3, transitions=4, even=5`; budget 20.

Policies:

- **targeted:** minimize `expected_posterior_size / cost`;
- **random:** random observable;
- **fixed / cheapest:** always `final`.

## 2. Result (12 fresh inputs)

| Policy | Success rate | Mean cost (censored) |
|---|---:|---:|
| Targeted (cost-normalized) | 0.833 | 9.500 |
| **Random** | **0.917** | **8.083** |
| Fixed / cheapest | 0.333 | 13.667 |

Targeted is **worse than random** on both success and cost. Fixed fails 2/3 of
the time within budget.

**Verdict: `COST_AWARE_SELECTION_NOT_SUPERIOR`.**

## 3. What this teaches

- The cost-normalized expected-posterior heuristic is **not a reliable
  information-gain proxy** in this setting. Dividing by cost can favor cheap,
  weakly discriminating observations.
- Random is a strong baseline here because several observables are informative
  and costs are small relative to the budget.
- The uniform-cost result (HO-16f, targeted 1.0 vs random 2.25) does **not**
  automatically transfer to heterogeneous costs.

## 4. Honest caveats

- 12 seeds; 7 hypotheses; 5 designed observables; costs are synthetic.
- The negative may be small-sample noise; it is reported, not dismissed.
- Internal evaluation; no external replication (**0**); not RSI.

## 5. Exact next experiment

**Exact mutual information per cost, larger sample.**
- Replace the posterior-size proxy with **expected entropy reduction**
  `H(H) − E[H(H|o)]` per unit cost, using exact outcome probabilities under a
  uniform prior over the consistent set.
- 72+ fresh inputs; compare targeted, random, fixed at matched budget.
- Pass: targeted success ≥ random and lower mean cost; falsifier: no advantage
  (which would establish that cost-aware selection is not supported here).

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
