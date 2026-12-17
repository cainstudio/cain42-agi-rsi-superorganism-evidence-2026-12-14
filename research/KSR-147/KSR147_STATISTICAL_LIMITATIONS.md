# KSR-147 — statistical limitations

**DRAFT — NOT APPROVED — NOT PREREGISTERED — NOT EXECUTED**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. The reliability gate is not currently validatable at the intended cluster counts

The prespecified requirement — a one-sided 95% upper bound on a clustered binary false-identification
rate with empirical coverage ≥ 0.95 — is **not met by any tested closed-form estimator** at the intended
cluster counts (C ≈ 100–200) in the rare-failure + high-ICC regime. Details in
`KSR147_R7_INDEPENDENT_GENERALIZATION_DISCLOSURE.md`.

## 2. The +0.2 ICC margin is an empirical overfit

It was chosen on a grid with ρ ≤ 0.3. It fails at ρ ≥ 0.5. The margin has **no statistical
justification** as a universal constant; it is an observed calibration artifact. This is the central
limitation and the reason the KSR-146 "R7 valid" claim is corrected.

## 3. The ICC floor 0.5 is valid only up to ρ = 0.5, and has zero power

Any fixed floor fails when the true ICC exceeds the floor (observed at ρ=0.6). And at the intended
cluster counts the floor-0.5 bound is so wide that it rejects every detector (gate power 0.000 at true
rates 0.1%–0.5%). A gate with zero power cannot certify a low-rate detector.

## 4. Cluster-count escalation is expensive but is the only path seen so far

The +0.2 margin reaches ≥0.95 coverage at high ICC only at C ≥ 500, roughly an order of magnitude more
clusters than the current design assumes. This may be infeasible for the intended experiment and must be
traded off explicitly.

## 5. Monte-Carlo noise

Reported coverage/power values are binomial Monte-Carlo estimates (1 500–2 000 trials), with standard
error ≈ 0.005–0.01 near 0.95. Differences of <0.02 between runs are noise, not signal. The findings
reported here are robust across runs; the exact third-decimal values are not.

## 6. DGP scope

The simulations cover Beta-binomial clustered data with unequal/skew cluster sizes, logit-normal rates,
and a two-component mixture. They do **not** cover: time-varying ICC, cluster sizes correlated with
rates, or adaptive/feedback-dependent clustering. Validity beyond the tested DGP family is not claimed.

## 7. Internal only

All of this is internal verification. No external party has reproduced any KSR-144/145/146/147 number.
Internal verification, including multi-engine agreement, is not external replication.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
