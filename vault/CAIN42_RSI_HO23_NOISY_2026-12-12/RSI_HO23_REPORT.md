# RSI-HO-23 — NOISY, COSTLY ACTIVE IDENTIFICATION

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`NOISY_COST_AWARE_SUPPORTED`**
**Prereg SHA-256:** `677522bd77873c7714dbb50527e39b26ee62bb32d47d4aaaf60736e4b9e1559e`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** The noise model (uniform ±1), cost function (`len`), hidden
> separability, candidate catalog and probe pool are constructed. The result is
> cost-aware active design under a *known* likelihood, not open-ended science.

## 1. Design

264 hypotheses (24 Gen-2 atoms x 11 reducers). Observation y = readout +
uniform noise on {-1,0,+1}. Cost = len(x); budget 80. PASSIVE / RANDOM /
IG (cost-blind) / COST (entropy per unit cost).

## 2. Results

| policy | success | mean cost |
|---|---:|---:|
| PASSIVE | 0.775 | 39.30 |
| RANDOM | 0.838 | 37.01 |
| IG | 0.963 | 27.51 |
| COST | 0.988 | 16.52 |

- Paired COST − PASSIVE success: **+0.2125** (95% CI [0.138888, 0.286112]).
- Paired cost difference: **-22.775** (95% CI [-28.488882, -17.061118]).

## 3. Gates

| gate | outcome |
|---|---|
| H1_accuracy | PASS |
| H2_gain | PASS |
| H3_cost | PASS |
| H4_cost_aware | PASS |

## 4. Compute

- 320 runs; 264 hypotheses.

## 5. Interpretation and limits

If supported, a cost-aware policy identifies the unknown readout under
noise at lower cost than passive or cost-blind active. The hidden set is
calibrated as separable; the candidate catalog, probe pool and noise model
are constructed. No external replication (0).

## 6. Exact next experiment

**Unknown noise and correlated costs.** Estimate the noise model online and
add query-dependent costs correlated with information. Falsifier: cost-aware
design does not improve cost-to-identify when noise is unknown.
