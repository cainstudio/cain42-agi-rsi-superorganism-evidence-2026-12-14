# Post-seal addendum — concurrent RSI-OBS-1, and the correct scope of extremal validation

**Status:** post-seal addendum. Not part of `MERKLE_MANIFEST.json`; it does not modify the frozen
preregistration, results, report or sealed hashes.

## What landed concurrently

`RSI-OBS-1` (commit `64a217845`, sealed) measures the **observability law** for class error:

- random probing detects a support-mass `f` error with probability `1-(1-f)^r`;
- a single **extremal** probe detects an **aligned tail** at 1 label (1.000 vs 0.160 for 8 random
  probes; McNemar p = 4.0 × 10⁻¹⁴⁶);
- the same extremal probe detects **0.000** on an **interior band** (the difference is not at the
  support boundary);
- at `f = 0` (hidden-only coincidence) every observable probe fails.

Its addendum (`CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/ADDENDUM_CONCURRENT_SCHEMA1.md`) places
the two lines in sequence:

```
observability (OBS-1)  ->  detection / abstention  ->  schema invention (SCHEMA-1)
```

## Correction to this package's H4 interpretation

SCHEMA-1's H4 failed because the wrong schema (`guard:3`) differs from `count>60` only on inputs
with `max|x| > 60`. In OBS-1 terms that is an **aligned tail**, and the fixed validation probes
`[-40],[-5]` lie inside the band. The unsealed pilot's fix — validation at `[64]` — works
precisely because the family is aligned. It is **not** a general fix:

- an interior band (e.g. truth differs only for `max|x| ∈ (20,25]`) would not be detected by
  `[64]`, by construction of OBS-1's counterexample;
- only a probe drawn into the band (or enough random mass) detects it.

Therefore the correct statement of the pilot is: *extremal validation closes the aligned-tail
misspecification gap at one label; it does not solve misaligned schema misspecification.* The
RSI-SCHEMA-2 design must include a misaligned-band family, and `EXTREMAL_VALIDATION` must not be
presented as a universal repair.

## What SCHEMA-1 adds to OBS-1

OBS-1 ends at detection/abstention. SCHEMA-1 shows that, **conditional on the residual being
observed and the schema being adequate**, the parameter can be inferred and the task solved:
3,072/3,072, 0 false commits, 1.09× BASE ops. H4 and `NEG_SCHEMA` bound that condition. The
composition is the architecture, not either study alone.

## Corrected next objective (aligned with OBS-1, no duplicate)

1. **Cost-aware probe policy.** Choose among extremal, random-`r`, and visible-support probes
   using a label-free estimate of support mass and alignment; primary endpoint: detection per
   label on a mixed tail/band family, beating the best fixed policy on protected held-out
   families. (OBS-1 owns the law; this is the policy.)
2. **Triggered schema invention.** Invoke SCHEMA-1's constraint inference only after a detected
   witness; compare with always-invent and blind enumeration, compute-matched, with a
   withheld-witness control.
3. **Hard boundary controls.** `f = 0` coincident and wrong-schema/misaligned must still defeat
   every arm. No mechanism may claim to solve them without hidden leakage.

The pilot's one-probe result is feasibility for arm 2, not a result for arm 1.

No AGI / RSI / Level-E change.
