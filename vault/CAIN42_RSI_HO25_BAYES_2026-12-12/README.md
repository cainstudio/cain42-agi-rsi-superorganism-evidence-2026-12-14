# RSI-HO-25 — Bayesian Model Averaging over Noise Level

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `BAYES_NOISE_AVERAGING_SUPPORTED`

## What was run

- Joint posterior over **(hypothesis, noise level)**:
  132 hypotheses (12 Gen-2 atoms × 11 reducers) × k ∈ {1,2,3}.
- Observation: `readout + uniform{-k..k}`; cost = `len(x)`; budget 60.
- Policies, cost-aware entropy/cost:
  - `JOINT`: averages over k in the predictive distribution.
  - `PLUGIN`: marginal-MAP k, then h-posterior under that k.
  - `TRUEK`: h-posterior under the true k (same selection rule).
  - `PASSIVE`: joint posterior, random probe order.
- 10 seeds (k schedule 1,2,3,…) × 8 hidden pairs; 320 runs; 2,550 queries.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho25.py .
```

Recomputes success, cost, paired differences, every gate, and the query total.
Tamper tests: 2/2 detected.

## Results

| policy | success | mean cost |
|---|---:|---:|
| PASSIVE | **0.8125** | 32.73 |
| JOINT | 0.7500 | **25.26** |
| PLUGIN | 0.7500 | 26.61 |
| TRUEK | 0.7375 | 26.70 |

| paired (10 seeds) | estimate | 95% CI |
|---|---:|---|
| JOINT − PASSIVE success | −0.0625 | [−0.1760, 0.0510] |
| JOINT − PASSIVE cost | **−7.4625** | [−9.410, −5.515] |

## Interpretation (narrow claim)

Model averaging over the noise posterior **matches** the true-k and plug-in
policies (0.750 vs 0.7375 / 0.750) and costs **23% less than passive**
(25.26 vs 32.73). It does **not** beat passive in accuracy: the paired success
difference is −0.0625 (CI includes 0), and passive is more accurate at higher
cost. The supported claim is **cost efficiency plus true-model matching**, not
success superiority.

## Limits

The noise family is a finite k grid; hidden pairs are calibrated separable; the
candidate catalog, probe pool and cost function are constructed. No heavy-tailed
or continuous noise. No external replication (0). Nothing here establishes AGI,
RSI or Level E.
