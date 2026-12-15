# RSI-HO-9 — Substrate Identifiability and Causal Flag Attribution

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `SUBSTRATE_IDENTIFIABILITY_NOT_SUPPORTED`
**Post-hoc addendum:** `RSI_HO9_POSTHOC_ADDENDUM.md` (corrects three implementation
bugs; does **not** change the frozen verdict).

## What was run

- Fresh drand beacon round recorded in `RSI_HO9_PREREGISTRATION.json`.
- Board A: 10 HO8 arms × 24 dev seeds on the homogeneous graded family.
- Board A2: the exact 10-arm HO8 Thompson pool × 24 dev seeds (for H7).
- Board B: full 2^4 V7 flag factorial (16 arms) × 24 dev seeds and 24 disjoint
  held-out seeds on the modality-heterogeneous family.
- 1,248 runs; 28,416,426 actual operations; 0 flagged false positives.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho9.py .
```

It verifies the RFC 3161 token against
`RSI_HO9_PREREGISTRATION_CANONICAL.json`, the prereg hash, every reported arm
mean, the modality class structure, conditional per-task identity, Spearman,
the k=12 selector including the ops tie-break, held tier/regret, the
modality_diag effect, and the false-positive total.

## Re-execute the study

From the repository root:

```bash
python3 -m cain.meta_evo_v8.phase_rsi_ho9
```

The script refuses to run if any frozen code hash changed.

## Result in one paragraph

The HO8 8/10 tie is exact behavioural degeneracy: 80% of arms end at the same
two-lever mechanism, and whenever two arms hold the same mechanism their
per-task outcomes are identical (693/693 conditional pairs). The HO8
S1-vs-S4 "Top-1 miss" is within-class at 96% of seeds. On the multimodal
substrate, dev-to-held rank correlation is 0.980 (95% CI 0.824–0.988) and
`modality_diag` is a large causal lever (+0.148, CI 0.121–0.174). The frozen
binary verdict is negative because two auxiliary gates were mis-specified
(raw spread ratio and rank orientation); see the addendum.

## Limits

Fresh instances of the same five domains, not a new distribution. No external
replication (0). Tasks constructed by this programme. A seal proves integrity
at sealing time, not scientific truth.
