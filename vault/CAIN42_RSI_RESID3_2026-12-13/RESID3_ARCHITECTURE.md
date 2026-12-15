# RSI-RESID-3 Architecture

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## Scope

This cycle is a **targeted falsification + soundness** study, not a full re-architecture. It tests two mechanisms:

1. **In-step static-gap controller (H1).** `V3_INSTEP` tries exact quotient/peeling first and, on a miss, calls the noise-robust solver in the *same step*; a mode bit skips exact after a noisy step. It is compared with `STATIC_NOISE` (always noise-robust) and `STATIC_EXACT` on a new 42-step, 8-phase stream.
2. **Structural residual audit (H2).** A post-certificate audit of residuals:
   - parity and mod-3 class mean shifts, normalized by residual scale;
   - residual regression t-statistics on parity, mod-3 indicators, and all six base features;
   - lag-1 autocorrelation;
   - matched visible pairs with close polynomial features but different parity.

Thresholds were dev-calibrated and frozen before the confirmatory run.

## Three-level placement

- **Level 1:** existing residual/term primitives from RESID-2.
- **Level 2:** the solver-mode policy (exact vs noise-robust) and the structural acceptance policy.
- **Level 3:** the in-step fallback rule is a candidate third-order change; it **failed** to beat the static L2 arm. No third-order claim is made.

## H1 failure is architectural

Per-phase operations show the static noise-robust arm is already cheap on clean phases (`P1` 489, `P6` 121, `P8` 728 ops). The in-step fallback only adds an exact probe on noisy/trap steps (`P3` 23,341→26,610; `P7` 20,632→24,512) without solving a task static misses. The RESID-2 static gap is a **solve-rate gap on Lineage B/traps**, not an adaptation-lag or clean-phase-waste problem.

## H2 audit is statistical, not a proof

The audit detects 36/40 traps at 10.2% false rejection. It is a detector over residual structure; it does not certify semantic equivalence. Four balanced-parity traps remain undetected.

## Not implemented / not tested

`MULTI_REGIME_COMPOSITIONAL_MEMORY` (H3), `RESIDUAL_DISCOVERY_SEARCH_V3` (H4), and `INVERSE_FREE_TYPED_RESIDUAL_ENGINE` (H5) were not built or re-run in this cycle. H6/H7 remain predecessor-partial. They require separate preregistrations; no new evidence is claimed.
