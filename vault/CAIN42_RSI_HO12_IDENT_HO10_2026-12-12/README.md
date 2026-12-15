# RSI-HO-10 — Fresh-Seed Confirmation with Distribution-Shift Transfer

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `CORRECTED_IDENTIFIABILITY_NOT_CONFIRMED`
**Meta-analysis:** `RSI_HO9_HO10_META_ANALYSIS.json`
**Combined report:** `RSI_HO9_HO10_EVOLUTION_REPORT.md`

## What was run

- Fresh drand beacon round recorded in `RSI_HO10_PREREGISTRATION.json`.
- Board A: 10 HO8 arms × 24 fresh dev seeds (degeneracy and functional spread).
- Board B: 16-arm flag factorial × 24 fresh dev seeds and 24 fresh held-out
  seeds.
- Shift: every held-out run is also evaluated on a 40-task family that neither
  HO-9 board saw (larger grids/trees/strings + two unseen Partition-3 1D
  domains: `physics_conservation_ode`, `information_theory_coding`).
- 1,008 runs; 21,199,541 actual operations; 40 hidden-eval violations were
  **rejected** by the independent evaluator and **0** were accepted as solves.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho10.py .
```

Recomputes all arm means on held and shift boards, Spearman, the k=12
selector, held/shift tier and regret, the modality_diag effect, the
1111-vs-1110 paired contrast, the functional-spread ratios, and the
false-positive count.

## Tamper tests

`TAMPER_TEST_RESULTS.json` records four adversarial mutations (two per study:
a result value and a prereg seed). All four were detected by the standalone
verifiers.

## Re-execute the study

```bash
python3 -m cain.meta_evo_v8.phase_rsi_ho10
```

## Result in one paragraph

The corrected claims replicated on fresh seeds: dev→held Spearman 0.970
(95% CI 0.859–0.988); the dev-seeded selector lands in the held-out top tier
(regret 0.046) and in the shift top tier (regret 0.017); `modality_diag` is
causal (+0.180, CI 0.128–0.232); `auto_synergy` and `backward_pruner` are null.
The frozen binary verdict is negative only because the functional-spread
standard-deviation ratio was 2.28 against a preregistered 3.0 threshold (the
IQR ratio was 8.51) and the 1111-vs-1110 equivalence margin missed by 0.00125.
The two-study meta-analysis finds rank predictability p=5.2e-8 and a pooled
`modality_diag` effect of +0.154, while the selector's advantage over a
*uniform random pick* is not statistically significant (p=0.236) because four
of sixteen arms occupy the top tier.

## Limits

Instance/family shift, not a new modality. No external replication (0). Tasks
constructed by this programme. No independent review. Nothing here establishes
AGI, RSI, or Level E.
