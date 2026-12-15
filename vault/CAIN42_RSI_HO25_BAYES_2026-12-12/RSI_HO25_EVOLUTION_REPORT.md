# CAIN-42 EVOLUTION REPORT — RSI-HO-25

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `c635ac310`
**Evidence package:** `CAIN42_RSI_HO25_BAYES_2026-12-12/`
**Frozen verdict:** `BAYES_NOISE_AVERAGING_SUPPORTED` (narrow claim)

---

## 1. The limitation targeted

HO-24's plug-in noise estimate was inconclusive because the true-k "oracle" was
not an upper bound under the same selection rule. HO-25 replaces the plug-in
with a **joint posterior over (hypothesis, noise level)** and averages over
noise when selecting probes, with a valid true-k baseline under the same rule.

## 2. What was built

- Joint state: 132 hypotheses (12 Gen-2 atoms × 11 reducers) × k ∈ {1,2,3}.
- Observation: `readout + uniform{-k..k}`; cost = `len(x)`; budget 60.
- Policies (cost-aware entropy/cost): `JOINT` (average over k), `PLUGIN`
  (marginal-MAP k), `TRUEK` (true k, same rule), `PASSIVE` (joint posterior,
  random order).
- 10 seeds (k schedule 1,2,3,…) × 8 hidden pairs; 320 runs; 2,550 queries.

## 3. Raw results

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

## 4. Gates

| gate | outcome |
|---|---|
| H1 JOINT success ≥0.70 | PASS (0.750) |
| H2 JOINT cost ≤0.85× PASSIVE | PASS (25.26 ≤ 27.82) |
| H3 JOINT ≥ TRUEK −0.05 | PASS (0.750 ≥ 0.6875) |
| H4 JOINT ≥ PLUGIN −0.02 | PASS (0.750 ≥ 0.730) |

**Primary verdict: `BAYES_NOISE_AVERAGING_SUPPORTED`.**

## 5. Compute and false positives

- 320 runs; **2,550 queries**; 132 hypotheses × 3 noise levels.
- No accepted false identifications: success requires posterior mass ≥0.9 on
  the true hypothesis, summed over k.

## 6. What genuinely improved

1. **Valid oracle matching**: joint averaging (0.750) matches the true-k policy
   (0.7375) and the plug-in policy (0.750) without knowing k. HO-24's failed
   baseline is corrected.
2. **Cost efficiency**: JOINT costs 25.26 vs passive 32.73 (**−7.46 units,
   −23%**, CI excludes 0).
3. **No accuracy superiority**: passive is *more* accurate (0.8125 vs 0.750),
   but at higher cost. The paired success difference is −0.0625 and not
   significant. The supported claim is cost efficiency + oracle matching, not
   better identification.
4. **Diagnosis confirmed**: the HO-24 "oracle worse than plug-in" anomaly was a
   plug-in objective artifact; averaging over k removes it.

## 7. What remains unproven

- Noise is a finite k grid; no continuous or heavy-tailed noise.
- Hidden pairs are calibrated separable; catalog, pool and cost are constructed.
- No cost correlated with information beyond length.
- No open-ended science, no recursive improvement, no AGI, no external
  replication.

## 8. Exact next research objective

**Unknown noise family and correlated costs.** Replace the finite k grid with a
continuous or heavy-tailed noise family (estimated jointly, not from a grid),
and make query cost correlate with information so cheap probes are less
informative. Compare joint Bayesian, plug-in, true-model and passive at equal
cost. Falsifier: joint averaging no longer matches the true-model baseline or
loses its cost advantage when the noise family is misspecified.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate experimental-design result with a deliberately
narrow claim. It is not evidence of general intelligence, open-ended scientific
discovery, or recursive self-improvement.
