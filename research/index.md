# CAIN-42 — research index

**Central navigation for the CAIN-42 research program · FIRME AI CORPORATION**

| AGI | RSI | Second-order RSI | LEVEL E | External replication |
|:---:|:---:|:---:|:---:|:---:|
| **NOT ESTABLISHED** | **EXPERIMENTAL** | **NOT ESTABLISHED** | **NOT ESTABLISHED** | **0 / NOT OBTAINED** |

Status legend used across this index:

- **PROPOSED** — a hypothesis or design is written down.
- **IMPLEMENTED** — code exists and runs.
- **TESTED** — a controlled run produced a result.
- **REPRODUCED** — the result was re-derived internally from raw artifacts.
- **INDEPENDENTLY VERIFIED** — a second, independent internal codebase reaches the same result.
- **EXTERNALLY REPLICATED** — an outside party reproduced it. **(never claimed here; 0 so far.)**

A claim is only labeled with a status its underlying evidence supports. If a result was produced by a
concurrent session, that provenance is stated; authorship is not reassigned.

---

## Latest verified findings

- **KSR-146 R7 "+0.2 ICC margin" does NOT generalize** (INDEPENDENTLY VERIFIED, three engines). At ICC
  0.5–0.6 coverage falls to 0.88–0.92, below the 0.95 bar. See [KSR-147](KSR-147/).
- **The permutation/cluster-t safeguard adds no measurable coverage** (INDEPENDENTLY VERIFIED).
- **The conservative ICC floor 0.5 is valid only up to ρ=0.5 and has zero gate power** (INDEPENDENTLY
  VERIFIED).
- **SELFMOD-1 negative result preserved:** +0.025, p=0.44; human HAND (0.20) beat SELF_MOD (0.1667).
  First-order self-improvement NOT ESTABLISHED.

## Current research status

| Research dimension | Current status |
|---|---|
| First-order self-improvement | NOT ESTABLISHED by SELFMOD-1 |
| Second-order RSI | NOT ESTABLISHED |
| R6 statistical method | DISPROVEN |
| KSR-146 R7 calibration | NOT VALIDATED FOR GENERAL USE |
| R7 independent generalization | FAILED UNDER TESTED CONDITIONS |
| Conservative ICC floor | PROMISING, POWER COST DISCLOSED |
| Improvement mechanisms A–J | DESIGNED, NOT EXPERIMENTALLY VALIDATED |
| External replication | 0 / NOT OBTAINED |
| AGI | NOT ESTABLISHED |
| LEVEL E | NOT ESTABLISHED |

## Statistical methodology

- [KSR-147: R7 independent generalization disclosure](KSR-147/KSR147_R7_INDEPENDENT_GENERALIZATION_DISCLOSURE.md)
- [KSR-147: statistical limitations](KSR-147/KSR147_STATISTICAL_LIMITATIONS.md)
- [KSR-147: reproducibility](KSR-147/KSR147_REPRODUCIBILITY.md)
- [Correction register](../SCIENTIFIC_CORRECTIONS.md)

## Experiments

- **SELFMOD-1** (first-order self-modification): NOT ESTABLISHED. See [KSR-147 baseline
  verification](KSR-147/KSR147_BASELINE_VERIFICATION.md).
- **Second-order RSI:** no controlled result yet; mechanisms A–J are DESIGNED, not validated.

## Failed and negative findings (preserved)

- R6 deff-CP under-coverage (DISPROVEN).
- KSR-146 +0.2 ICC margin (dev-overfit, NOT GENERALIZED).
- SELFMOD-1 null (HAND > SELF_MOD; machinery plateau 2→5→6→6).
- Reproducibility defect in `r6_methods.py` (unseeded RNG).

## Reproducibility and independent verification

- [KSR-147 evidence + scripts](KSR-147/)
- Clean-room instructions in [KSR-147 reproducibility](KSR-147/KSR147_REPRODUCIBILITY.md).

## Research history

- **KSR-144** — preregistration design; identified R6 estimator risk.
- **KSR-145** — baseline + scoring + R6 disproof + decision register.
- **KSR-146** — reconstruction, R7 calibration, scorer/random-state corrections, mechanism designs.
- **KSR-147** — independent verification of R7; generalization failure established.

## Open scientific questions

1. Can any estimator be both valid (≥0.95 coverage) and adequately powered in the clustered rare-failure
   regime at feasible cluster counts?
2. Does cluster-count escalation (C ≥ 500) restore the reliability gate, and at what cost?
3. Is the ANOVA ICC downward bias removable with a better (shrinkage / UCB / Bayesian) ICC estimator?
4. Do the improvement mechanisms A–J produce causal, transferable, persistent second-order gains?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · LEVEL E: NOT ESTABLISHED · EXTERNAL REPLICATION: 0 / NOT OBTAINED.**
