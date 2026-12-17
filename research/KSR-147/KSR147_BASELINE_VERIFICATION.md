# KSR-147 — baseline verification

**DRAFT — NOT APPROVED — NOT PREREGISTERED — NOT EXECUTED**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Status tags: VERIFIED / REPRODUCED / PARTIAL / FAILED / BLOCKED / HUMAN APPROVAL REQUIRED / NOT TESTED.

## 1. Artifact integrity

`KSR146_SHA256SUMS.txt` verified: all artifacts match **except** `KSR146_BASELINE_RECONSTRUCTION.md`
(current `5d6e10…` vs recorded `bf7344…`). Content remains correct; the drift is from a post-manifest
edit (concurrent session). **PARTIAL** — flagged, not silently ignored.

## 2. R7 reproduction

`KSR146_R7_SIMULATION_ENGINE/r7_engine.py` re-run reproduces the reported figures (e.g. A_deff_est
coverage 0.944 at ρ=0.05; C_deff_ub ≥0.95; B_deff_floor 1.000). **REPRODUCED.**

## 3. The +0.2 ICC margin — does it generalize? NO.

`r7_generalization.py` (seeded, vectorized) holds out the KSR-146 calibration grid (μ=0.01,
ρ∈{0.05,0.1,0.3}, C∈{100,200}, sizes 2–20) and tests a broader grid (μ∈{0.005,0.01,0.02},
ρ∈{0.3,0.5}, C∈{50,200}, uniform/small sizes, plus Beta-mixture misspecification):

| method | min coverage over held-out grid | verdict |
|---|---:|---|
| A_est (point ICC, R6) | **0.700** | FAILED (definitively invalid) |
| C_plus02 (+0.2 margin) | **0.921** | **FAILED — does not generalize** |
| B_floor (ICC floor 0.5) | **0.961** | VALID (conservative) |

The +0.2 margin under-covers at **ρ=0.5** (e.g. μ=0.005, ρ=0.5, C=200: coverage **0.921**). It was
calibrated only up to ρ=0.3 and overfits that range.

## 4. Key correction (R12)

- **The +0.2 margin must NOT be used** for confirmatory claims. It is an overfit to its calibration grid.
- **The ICC floor 0.5 is the only robustly valid simple method** in the tested family (min coverage 0.961),
  at the cost of over-coverage (wide intervals → low gate power). This must be accepted and disclosed.
- The **permutation safeguard is confirmed not responsible** for the coverage improvement: in KSR-146 the
  validity came from the conservative ICC, and the +0.2 margin itself now fails at ρ=0.5.

## 5. Scorer / random-state verification

The SELFMOD-1 corrected scorer (Outcome B at `arms.SELF_MOD.records`) and the `random_state=rng` fix are
re-verified: re-runs are hash-stable; Outcome A (NOT ESTABLISHED) unchanged. **REPRODUCED.**

## 6. Status

Baseline reproduced; the R7 conclusion is **revised**: only the conservative ICC floor is currently
defensible, and it still requires independent methodological review. The +0.2 margin is rejected.
