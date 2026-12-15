# RSI-HO-23 — Noisy, Costly Active Identification

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `NOISY_COST_AWARE_SUPPORTED`

## What was run

- **264 hypotheses**: 24 Gen-2 atoms × 11 reducers; neither component known.
- Observation: `y = readout + noise`, noise uniform on `{-1, 0, +1}`.
- Query cost: `len(x)` (short probes 3–4, long probes 7–8); budget **80**.
- Policies: `PASSIVE` (shuffled fixed order), `RANDOM`, `IG` (predictive
  entropy, cost-blind), `COST` (entropy per unit cost).
- Identification: posterior MAP weight ≥0.9 and MAP == hidden.
- 10 seeds × 8 hidden pairs; **320 runs**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho23.py .
```

Recomputes success, mean cost, paired gains, every gate, and the query total.
Tamper tests: 2/2 detected.

## Results

| policy | success | mean cost |
|---|---:|---:|
| PASSIVE | 0.775 | 39.30 |
| RANDOM | 0.838 | 37.01 |
| IG (cost-blind) | 0.963 | 27.51 |
| **COST (cost-aware)** | **0.988** | **16.53** |

| paired (10 seeds) | estimate | 95% CI |
|---|---:|---|
| COST − PASSIVE success | **+0.2125** | [0.1389, 0.2861] |
| COST − PASSIVE cost | **−22.775** | [−28.489, −17.061] |

## Interpretation

Under noise, cost-aware information-gain selection reaches near-ceiling
identification (0.988) at **42% of passive cost** and **60% of cost-blind
active cost**. The cost-aware policy also achieves higher success than the
cost-blind one at lower cost, so accounting for query price is not a trade-off
here: it selects short, informative probes that both identify faster and cost
less.

## Limits

Hidden pairs are calibrated as separable; the candidate catalog, probe pool,
noise model (uniform ±1) and cost function (`len`) are constructed. The noise
model is known, not learned. No open-ended science, no external replication (0).
Nothing here establishes AGI, RSI or Level E.
