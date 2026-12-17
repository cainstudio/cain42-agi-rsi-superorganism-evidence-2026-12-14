# KSR-147 — R7 independent generalization disclosure

**Scientific correction record · DRAFT — NOT APPROVED — NOT PREREGISTERED — NOT EXECUTED**

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED**

This document corrects the KSR-146 R7 reliability-gate conclusion. It is a correction, not a rewrite:
the original KSR-146 artifacts are preserved unchanged, and this document supersedes only the
interpretation that the "+0.2 ICC margin" method is valid for general use.

All numbers below are SYNTHETIC (Monte-Carlo simulation) and are reproduced by the scripts listed in
`KSR147_REPRODUCIBILITY.md`. Three independent engines converge: the KSR-146 engine
(`KSR146_R7_SIMULATION_ENGINE/r7_engine.py`), `r7_generalization.py`, and `r7_independent_verify.py`.

## A. Original claim

KSR-146 (`KSR146_R7_STATISTICAL_VALIDATION.md`) reported that a design-effect-adjusted Clopper–Pearson
upper bound with a **conservative ICC (`+0.2` margin, capped 0.9)** achieved empirical coverage of
**0.969–0.997** in the tested boundary scenarios (μ = 1% true false-identification rate,
ρ ∈ {0.05, 0.1, 0.3}, C ∈ {100, 200}, cluster sizes 2–20). On that grid the claim is reproduced and is
not in dispute.

## B. New finding — the +0.2 margin does NOT generalize

Independent KSR-147 Phase 1 evaluation held out the KSR-146 calibration grid and tested broader
conditions. The +0.2 margin under-covers where the true intra-cluster correlation is high:

| scenario | +0.2 margin coverage | verdict (need ≥ 0.95) |
|---|---:|---|
| μ=0.01, ρ=0.5, C=100 | **0.920** | FAILED |
| μ=0.01, ρ=0.5, C=200 | 0.9355 | FAILED |
| μ=0.01, ρ=0.6, C=100 | **0.876** | FAILED |
| μ=0.01, ρ=0.6, C=200 | 0.932 | FAILED |
| μ=0.01, ρ=0.4, C=100 | 0.947–0.952 | marginal |
| μ=0.01, ρ=0.4, C=200 (skew sizes) | 0.9515 | marginal |

At the other extreme the same margin **over-covers**: at C=75 (fewer clusters) it reaches 1.000, because
with few clusters the ICC estimate is noisier and the fixed +0.2 addition overshoots. The margin is
**erratic, not calibrated**. It was fit on ρ ≤ 0.3 and overfits that range.

A conservative **ICC floor of 0.5** does better on the tested grid (minimum coverage 0.961 over
ρ ≤ 0.5), but it is **not universally valid either**: at ρ=0.6 it falls below nominal (0.928–0.945),
because any fixed floor is insufficient when the true ICC exceeds the floor. **No fixed ICC floor or
margin can be universally valid**, since the required conservatism is a function of the unknown true ICC.

## C. Safeguard finding

The KSR-145 R7 "two-part gate" paired deff-CP with a cluster-level permutation/cluster-t safeguard. In
every scenario tested, the safeguard provides **no measurable coverage improvement**: the two-part gate
equals the deff component alone to within Monte-Carlo noise. The safeguard's validity does not carry the
result; it is not a safeguard in the operational sense. The valid-looking coverage in KSR-146 came
entirely from the conservative-ICC deff component, which §B shows does not itself generalize.

## D. Root cause

The ANOVA ICC estimator has a **downward bias that grows as the true ICC increases** in the
rare-failure regime (μ ≈ 1%, most clusters have zero failures, so the between-cluster variance is
estimated from a handful of informative clusters). A fixed **additive** margin (+0.2) therefore cannot
be a universal correction: where the bias exceeds 0.2, the bound is too tight; where the bias is small,
the bound is wastefully wide. The cap at 0.9 does not help, because the failure mode is an estimate near
0, not an estimate near 0.9.

## E. Scientific consequence

**The KSR-146 R7 method (deff-CP with +0.2 ICC margin) must NOT be used for confirmatory claims.**
The reliability gate has no validated estimator at the intended cluster counts (C ≈ 100–200). The full
method landscape at the gate boundary (μ=0.01) is:

| method | min coverage (held-out) | gate power (P(bound ≤ 1%) at true rate 0.5%) | verdict |
|---|---:|---:|---|
| i.i.d. Clopper–Pearson | 0.64 | — | DISPROVEN (anti-conservative) |
| deff-CP, point ICC (R6) | 0.70 | 0.38 | DISPROVEN |
| deff-CP, **+0.2 margin** (KSR-146 "R7") | **0.876** | 0.07–0.16 | **NOT VALIDATED FOR GENERAL USE** |
| deff-CP, ICC floor 0.5 | 0.928 (fails at ρ=0.6) | **0.000** | valid only for ρ ≤ 0.5, and **zero power** |
| Bayesian beta-binomial (grid posterior) | 0.84 | — | FAILED |
| cluster-robust sandwich | 0.71 | — | FAILED |

The ICC floor 0.5 is the most conservative option that survives, but it is not usable as a gate: at
every tested true rate (0.1%–0.5%) it rejects *all* detectors (gate-pass rate 0.000). Increasing cluster
count does help the +0.2 margin reach 0.95, but only at **C ≥ 500** for ρ=0.5 and **C ≥ 500** for ρ=0.6
(0.960/0.960 at C=500), an order of magnitude beyond the current design.

## F. Next research direction

The gate requires a new statistical design, subject to independent methodological review and calibration,
before any confirmatory use. Directions under investigation:

1. **Cluster-count escalation** — with explicit power/coverage curves (this document: 0.95 coverage for
   the +0.2 margin requires C ≥ 500 at high ICC).
2. **Improved ICC estimators** — shrinkage / upper-confidence-bound / Bayesian ICC estimation to remove
   the downward bias rather than compensate for it with an arbitrary margin.
3. **Sensitivity-based calibration** — calibrate the bound against the *realized* estimated ICC and its
   uncertainty, rather than a fixed constant.
4. **Alternative cluster-aware procedures** — explicit one-sided tests of H0: rate ≥ 1% with controlled
   type-I error (cluster-level randomization inference / permutation inversion done properly), instead of
   inverting a point bound.
5. **Explicit power/coverage trade-off disclosure** — the clustered rare-failure regime appears to force a
   choice between valid coverage and usable power at these cluster counts; that trade-off must be stated
   as a design constraint, not hidden.

None of these is adopted here. This document only establishes what is NOT validated.

## Preservation note

The KSR-146 results, the KSR-145 R6 disproof, and all historical artifacts are preserved unchanged. The
original "+0.2 margin" tables remain in `KSR146_R7_STATISTICAL_VALIDATION.md` and
`KSR146_R7_SIMULATION_ENGINE/r7_results.json`; this disclosure is an additive correction that references
them, not a silent edit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED.**
