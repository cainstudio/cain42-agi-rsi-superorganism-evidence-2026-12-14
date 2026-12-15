# CAIN-42 EVOLUTION REPORT — RSI-HO-23

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `c0e87d0d2`
**Evidence package:** `CAIN42_RSI_HO23_NOISY_2026-12-12/`
**Frozen verdict:** `NOISY_COST_AWARE_SUPPORTED`

---

## 1. The limitation targeted

HO-22 showed active identification scales to an unknown readout, but with
noiseless observations and no query price. Real experiments are noisy and
costly. HO-23 tests whether a **cost-aware** active policy identifies the
readout under noise at lower cost than passive or cost-blind active selection.

## 2. What was built

- 264 hypotheses (24 Gen-2 atoms × 11 reducers); neither component known.
- Observation noise: uniform `{-1, 0, +1}`; posterior updated by likelihood.
- Query cost: `len(x)`; budget 80 units.
- Policies: `PASSIVE`, `RANDOM`, `IG` (predictive entropy, cost-blind),
  `COST` (entropy per unit cost).
- 10 seeds × 8 hidden pairs; 320 runs; 1,834 queries.

## 3. Raw results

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

## 4. Gates

| gate | outcome |
|---|---|
| H1 COST success ≥0.80 | PASS (0.988) |
| H2 COST − PASSIVE ≥0.15 | PASS (+0.2125) |
| H3 COST cost ≤0.80× PASSIVE | PASS (16.53 ≤ 31.44) |
| H4 COST cost ≤0.90× IG | PASS (16.53 ≤ 24.76) |

**Primary verdict: `NOISY_COST_AWARE_SUPPORTED`.**

## 5. Compute and false positives

- 320 runs; **1,834 queries**; 264 hypotheses.
- No accepted false identifications: success requires MAP weight ≥0.9 and
  MAP == hidden.

## 6. What genuinely improved

1. **Cost-aware active design under noise**: 0.988 success at **42% of passive
   cost** and **60% of cost-blind active cost**.
2. **Not a cost/accuracy trade-off here**: cost-aware also achieves *higher*
   success than cost-blind (0.988 vs 0.963) at lower cost, by preferring short
   informative probes.
3. **Robust to observation noise**: posterior-weighted entropy selection with a
   likelihood update identifies the pair despite ±1 noise on every observation.
4. **Extends HO-21/22** from noiseless, cost-free query selection to noisy,
   priced experiments.

## 7. What remains unproven

- Hidden pairs are calibrated as separable; the candidate catalog, probe pool,
  noise model (uniform ±1) and cost function (`len`) are constructed.
- The noise model is **known**, not learned; costs are not correlated with
  information beyond length.
- No open-ended science, no recursive improvement of the improvement process,
  no AGI, no external replication.

## 8. Exact next research objective

**Unknown noise and correlated costs.** Estimate the noise model online (e.g.,
from repeated probes) and add query costs correlated with information (so cheap
probes are less informative). Compare cost-aware active, cost-blind active, and
passive at equal cost. Falsifier: cost-aware design does not improve
cost-to-identify when the noise model is unknown. That is the step from a known
likelihood to experimental design under model uncertainty.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate active-experiment-design result. It is not
evidence of general intelligence, open-ended scientific discovery, or recursive
self-improvement.
