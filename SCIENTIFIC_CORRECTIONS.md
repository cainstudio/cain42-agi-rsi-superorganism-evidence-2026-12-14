# CAIN-42 — public research correction register

**DRAFT — NOT APPROVED — NOT PREREGISTERED — NOT EXECUTED**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

This register records the complete correction trail across the KSR-144 → KSR-147 statistical-design line.
Historical claims are **never deleted**; they are preserved in their original artifacts and superseded
here. Each entry states the original claim, the new evidence, and where to reproduce both.

---

## C-1 — i.i.d. Clopper–Pearson assumed valid under clustering (KSR-144, pre-R6)

- **Original claim:** the reliability gate could use the i.i.d. binomial bound (n ≈ 299 negatives).
- **New evidence:** under clustered errors (ICC 0.3) the i.i.d. bound is anti-conservative — coverage
  0.75, false-acceptance 0.238 at the boundary (KSR-145 `r6_methods.py`, reproduced).
- **Discovered:** KSR-144 phase; quantified KSR-145.
- **Affected artifacts:** `KSR144_RELIABILITY_PROTOCOL.md`, `KSR144_PREREGISTRATION_DRAFT.md` (§8/§16).
- **Reproduce:** `python3 -I r6_methods.py` (KSR-145) → `r6_results.json`.
- **Consequence:** the gate was redesigned (R6, then R7). **Corrected interpretation:** i.i.d. bound is
  only a reference lower limit, never the gate.
- **Remaining uncertainty:** none for the core finding (robust across runs).

## C-2 — R6: design-effect-adjusted Clopper–Pearson proposed as the gate (KSR-144 → KSR-145)

- **Original claim:** deff-adjusted CP (ANOVA point ICC) would reach ≥0.95 coverage under clustering.
- **New evidence:** it does not. Best 0.919 at 500 clusters; boundary false-acceptance 0.124 at ρ=0.3.
  Min coverage 0.70 over the KSR-147 held-out grid.
- **Discovered:** KSR-145 (`KSR145_R6_METHODS_CALIBRATION.md`).
- **Affected artifacts:** `DESIGN_REVISION.md` R6/R7; the preregistration draft.
- **Reproduce:** KSR-145 `r6_methods.py`; KSR-147 `r7_generalization.py` (point ICC column).
- **Consequence:** R6 **DISPROVEN**; R7 redesign proposed.
- **Remaining uncertainty:** none for the disproof.

## C-3 — Scorer metadata-key defect (SELFMOD-1 Outcome B) (KSR-145 → KSR-146)

- **Original claim:** `outcome_B_machinery` was `null`.
- **New evidence:** the scorer read `arms.SELF_MOD.meta.records`; the runner wrote
  `arms.SELF_MOD.records`. The data was present. Corrected Outcome B: machinery curve 2→5→6→6.
- **Discovered:** KSR-145 (baseline inventory discrepancy #1); corrected KSR-146.
- **Affected artifacts:** `scorer.py`, `SELFMOD1_SCORING_VALIDATION.md`.
- **Reproduce:** `KSR146_CLEAN_ROOM_VERIFIER/verify.py` §3; corrected key path in
  `KSR146_SCORER_CORRECTION_AUDIT.md`.
- **Consequence:** Outcome A (primary, NOT ESTABLISHED) unchanged. Outcome B recovered.
- **Remaining uncertainty:** none; the primary result is unchanged by the correction.

## C-4 — Random-state reproducibility defect (KSR-145 `r6_methods.py`) (KSR-146)

- **Original claim:** `r6_methods.py` is "reproducible (fixed seed)".
- **New evidence:** it calls `scipy.stats.beta.rvs`/`binom.rvs` without `random_state`, drawing from the
  unseeded legacy global RNG. Three runs produced three different `r6_results.json` hashes. Same defect in
  KSR-144 `simulations.py`.
- **Discovered:** KSR-146 (`KSR146_BASELINE_RECONSTRUCTION.md` §2).
- **Affected artifacts:** `r6_results.json`, `simulations_summary.json`.
- **Reproduce:** run `r6_methods.py` twice; compare hashes.
- **Consequence:** conclusions are Monte-Carlo robust, but bit-reproducibility was overstated. All KSR-147
  engines pass every draw through a seeded `Generator`.
- **Remaining uncertainty:** none.

## C-5 — R7 "+0.2 ICC margin" reported valid (KSR-146) (KSR-147)

- **Original claim:** deff-CP with ICC +0.2 margin (capped 0.9) achieves 0.969–0.997 coverage at the
  boundary; "R7 valid with a conservative ICC".
- **New evidence:** the +0.2 margin under-covers at high ICC (0.920 at ρ=0.5, C=100; 0.876 at ρ=0.6,
  C=100). It is an overfit to its ρ≤0.3 calibration grid. The permutation/cluster-t safeguard contributes
  no measurable coverage. Only the ICC floor 0.5 survives (min 0.961 over ρ≤0.5), and it fails at ρ=0.6
  and has zero gate power.
- **Discovered:** KSR-147 Phase 1 (three independent engines).
- **Affected artifacts:** `KSR146_R7_STATISTICAL_VALIDATION.md`,
  `KSR146_R7_METHOD_COMPARISON.md`, D5 in the decision register.
- **Reproduce:** `r7_generalization.py`, `r7_independent_verify.py`, `r7_escalation_and_power.py` (this
  package).
- **Consequence:** the KSR-146 R7 method must not be used for confirmatory claims. The reliability gate
  remains without a validated estimator at the intended cluster counts.
- **Remaining uncertainty:** whether cluster-count escalation (C ≥ 500) or a better ICC estimator can
  restore both validity and power — open, under investigation.

## C-6 — Stale checksum entry (KSR-146 manifest) (KSR-147)

- **Original claim:** `KSR146_SHA256SUMS.txt` covers all KSR-146 artifacts.
- **New evidence:** `KSR146_BASELINE_RECONSTRUCTION.md` was edited by a concurrent session after the
  manifest was generated, so its recorded hash no longer matches. Content is correct; the manifest entry
  is stale.
- **Discovered:** KSR-147 Phase 1.
- **Affected artifacts:** `KSR146_SHA256SUMS.txt`.
- **Reproduce:** `sha256sum -c KSR146_SHA256SUMS.txt` (one FAILED line).
- **Consequence:** manifest must be regenerated or the delta recorded; no content corruption.
- **Remaining uncertainty:** none.

---

## Status of the reliability gate (net)

DISPROVEN: i.i.d. CP, R6 point-ICC deff-CP, KSR-146 +0.2 margin, Bayesian beta-binomial, sandwich,
cluster-permutation safeguard. Valid-only-in-a-limited-regime: ICC floor 0.5 (ρ ≤ 0.5, zero power).
Open: cluster-count escalation and improved ICC estimators. **No confirmatory use is authorized.**

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
