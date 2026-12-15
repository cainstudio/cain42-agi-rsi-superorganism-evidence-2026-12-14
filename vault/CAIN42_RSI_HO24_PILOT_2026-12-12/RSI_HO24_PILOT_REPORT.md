# RSI-HO-24 PILOT — Online Noise Estimation Is Inconclusive

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** exploratory pilot, **inconclusive**. Not a confirmatory study.
**Verdict:** `INCONCLUSIVE_PILOT`

## 1. Question

HO-23 showed cost-aware active identification under a *known* noise model. Can a
crude online estimate of the noise level preserve that advantage?

## 2. Design

- 264 hypotheses (24 atoms × 11 reducers).
- True noise `k ∈ {1,2,3}`, uniform on `{-k..k}`.
- Noise estimate: six repeats of one short probe; `k_hat = clamp(round(range/2),1,3)`.
- Policies: `PASSIVE` (estimate + shuffled order), `UNKNOWN` (estimate + cost-aware
  entropy), `ORACLE` (true `k` + cost-aware entropy).
- Budget 100; 2 seeds × 3 noise levels × 8 hidden pairs.

## 3. Raw summary

| k | PASSIVE | UNKNOWN | ORACLE |
|---|---|---|---|
| 1 | 1.000 @ 40.0 | 1.000 @ 40.0 | 1.000 @ 40.0 |
| 2 | 0.938 @ 44.0 | 0.938 @ 43.3 | **0.875** @ 44.9 |
| 3 | 0.812 @ 55.1 | **1.000** @ 43.3 | **0.750** @ 53.3 |

Full rows: `RSI_HO24_PILOT_RESULTS.json`.

## 4. Why this is inconclusive, not a win

1. **The "oracle" is not an upper bound.** At k=3 the true-k policy is *worse*
   (0.750) than the plug-in estimate (1.000). Knowing the true noise level
   changes the entropy/cost objective, and a more permissive likelihood can
   select less discriminative probes. "More accurate noise knowledge" is not
   monotone in outcome under this plug-in rule.
2. **Passive is near ceiling at low noise**, leaving little room for an effect.
3. **The estimator is crude** (range of six repeats), and the sample is two
   seeds. It cannot support a claim about online estimation.

## 5. What the pilot teaches

The pilot isolates a real design flaw: a **plug-in** noise estimate is not the
right object. The policy should average over noise levels (Bayesian model
averaging) rather than plug in a point estimate, and the "oracle" baseline must
use the *same* selection rule with the true model, not a different plug-in.

## 6. Exact next experiment

**Bayesian model averaging over (hypothesis, noise level).** Maintain a joint
posterior over `(h,k)`, compute the predictive distribution by summing over `k`,
and select probes by expected information per cost. Compare:

1. joint Bayesian policy (average over k),
2. plug-in `k_hat` policy,
3. true-k plug-in (the baseline that failed here),
4. passive.

Use a harder regime (lower budget or a larger hypothesis space) so passive is
not at ceiling, and preregister that the joint policy beats the true-k plug-in.
Falsifier: the joint policy does not beat the plug-in policies at equal cost.

## 7. Limits

Pilot only; 2 seeds; no preregistration; no confirmatory claim; no external
replication (0). The result is a design diagnosis, not evidence about AGI or RSI.
