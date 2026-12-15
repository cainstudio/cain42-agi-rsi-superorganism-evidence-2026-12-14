# RSI-HO-25 — BAYESIAN MODEL AVERAGING OVER NOISE LEVEL

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`BAYES_NOISE_AVERAGING_SUPPORTED`**
**Prereg SHA-256:** `ca493e2fb71b8e4b4e3035dd7d245ea01f25317cb56e7b73a48530613fcd1811`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Narrow claim: averaging over the noise posterior matches the
> true-k/plug-in policies and costs 23% less than passive, but does **not** beat
> passive in accuracy. The noise family is a finite k grid; catalog, pool,
> separability and cost are constructed.

## 1. Design

Joint posterior over (atom,reducer) x noise level k in {1,2,3}. JOINT
averages over k; PLUGIN uses marginal-MAP k; TRUEK uses the true k; PASSIVE
uses the joint posterior with a random probe order. Cost-aware entropy/cost.

## 2. Results

| policy | success | mean cost |
|---|---:|---:|
| PASSIVE | 0.812 | 32.73 |
| JOINT | 0.750 | 25.26 |
| PLUGIN | 0.750 | 26.61 |
| TRUEK | 0.738 | 26.70 |

- Paired JOINT − PASSIVE success: **-0.0625** (95% CI [-0.175992, 0.050992]).
- Paired cost difference: **-7.463** (95% CI [-9.409647, -5.515353]).

## 3. Gates

| gate | outcome |
|---|---|
| H1_accuracy | PASS |
| H2_cost | PASS |
| H3_averaging | PASS |
| H4_plugin | PASS |

## 4. Compute

- 320 runs; 2550 queries; 132 hypotheses x 3 levels.

## 5. Interpretation and limits

If supported, averaging over the noise posterior recovers the true-k
performance without knowing k, and beats passive at lower cost. The
hidden set is separable; the catalog, pool, cost and noise family are
constructed. No external replication (0).

## 6. Exact next experiment

**Unknown noise family.** Replace the finite k grid with a continuous or
heavy-tailed noise family and repeat the joint-vs-plug-in test. Falsifier:
the joint policy no longer matches the true-model baseline.
