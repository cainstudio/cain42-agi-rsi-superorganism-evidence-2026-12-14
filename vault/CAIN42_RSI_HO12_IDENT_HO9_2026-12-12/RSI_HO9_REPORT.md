# RSI-HO-9 — SUBSTRATE IDENTIFIABILITY AND CAUSAL FLAG ATTRIBUTION

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SUBSTRATE_IDENTIFIABILITY_NOT_SUPPORTED`**
**Prereg SHA-256:** `efd785f67ff8fa848c198e884dbce731beb4f517de6ac1311c6fc0cfaacfb0ef`
**RFC 3161:** verified (https://timestamp.sectigo.com)
**Wall time:** 139.68 s

> **Reading note.** This verdict is frozen exactly as computed. Three of its
> gate failures are implementation bugs, documented in
> `RSI_HO9_POSTHOC_ADDENDUM.md`: rank orientation, unconditional identity, and
> a floor-arm-inflated spread. The substantive ranking, causal and selector
> estimands are reported there and replicated on fresh seeds in RSI-HO-10.

## 1. What this cycle tested

RSI-HO-8 ended with 8/10 candidates tied at 0.328125 and concluded that
*evaluation resolution* was the bottleneck. This cycle tested the competing
explanation: the candidate architectures are **behaviourally degenerate** on a
homogeneous integer family, so the tie is exact equivalence, not coarseness.
It then measured whether a modality-heterogeneous substrate restores selectable
signal and whether a dev-seeded selector generalizes to held-out instances.

## 2. Substrate A — the HO8 family is degenerate (H1, H7)

- Effective modal classes: **3** (largest class = 80% of the 10 arms).
- Within-class per-task identity: **99%** of 168 arm-seed pairs.
- Spread: **0.3073**.
- H1 (degeneracy): **NOT SUPPORTED**.
- H7 (HO8 S1-vs-S4 'Top-1 miss' is within-class, Thompson pool A2): **96%** of seeds — **SUPPORTED**.

| arm | dev mean | modal mechanism |
|---|---:|---|
| `R1_RS_C8_A2_S3` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R2_RS_C10_A2_S4` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R3_RS_C8_A3_S3` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R4_RS_C12_A3_S5` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R5_RS_C6_A1_S2` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R9_RS_TS_C12_A3_S5` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R6_S_C14_A3_S2` | 0.3255 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R10_RS_C10_A2_S6` | 0.3255 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `R7_R_C10_A2_S4` | 0.3177 | el_three_stage_pipeline_synth |
| `R8_N_C8_A2_S3` | 0.0260 | (none) |

### A2 — the exact HO8 Thompson pool

| arm | dev mean | modal mechanism |
|---|---:|---|
| `S1_TS_RS_C12_A3_S5` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S2_TS_RS_C10_A2_S4` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S3_TS_RS_C8_A2_S3` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S6_RS_C8_A3_S3` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S7_RS_C10_A2_S4` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S9_TS_RS_C14_A3_S6` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S10_TS_RS_C6_A1_S2` | 0.3333 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S4_TS_S_C12_A3_S5` | 0.3255 | el_stage1_beam_abstraction, el_two_stage_compositional_synth |
| `S5_TS_C10_A2_S4` | 0.3229 | el_three_stage_pipeline_synth |
| `S8_N_C8_A2_S3` | 0.0417 | (none) |

## 3. Substrate B — heterogeneity restores signal (H2, H3)

- Dev spread **0.3156** vs A **0.3073** (ratio 1.03x).
- Effective modal classes: **5** (vs A 3).
- Dev → held-out Spearman **rho = 0.980** (95% seed-bootstrap CI 0.824 to 0.988).
- H2 (substrate signal): **NOT SUPPORTED**.
- H3 (predictability): **SUPPORTED**.

| arm | dev | held-out |
|---|---:|---:|
| `V8_1111` | 0.7406 | 0.7271 |
| `V8_1110` | 0.7281 | 0.7250 |
| `V8_0110` | 0.7344 | 0.6792 |
| `V8_0111` | 0.7729 | 0.6792 |
| `V8_1011` | 0.6135 | 0.6542 |
| `V8_0010` | 0.6062 | 0.6479 |
| `V8_0011` | 0.6062 | 0.6479 |
| `V8_1010` | 0.6062 | 0.6479 |
| `V8_0000` | 0.5240 | 0.5687 |
| `V8_0001` | 0.5240 | 0.5687 |
| `V8_1000` | 0.5240 | 0.5687 |
| `V8_1001` | 0.5240 | 0.5687 |
| `V8_1101` | 0.5052 | 0.5010 |
| `V8_0101` | 0.4635 | 0.4979 |
| `V8_0100` | 0.4573 | 0.4854 |
| `V8_1100` | 0.4615 | 0.4688 |

## 4. Causal flag attribution (H4) — held-out main effects

| flag | effect | 95% CI |
|---|---:|---|
| `auto_synergy` | +0.0108 | [-0.0089, +0.0305] |
| `budget_pacer` | -0.0137 | [-0.0428, +0.0155] |
| `modality_diag` | +0.1475 | [+0.1208, +0.1743] |
| `backward_pruner` | +0.0066 | [-0.0128, +0.0260] |

- H4 (modality_diag positive, budget_pacer negative, others null): **NOT SUPPORTED**.

## 5. V7_E consolidation is not optimal (H5)

- `V8_1111` (all four V7 mechanisms) held-out **0.7271**, rank 16.0/16.
- Best single-flag arm held-out **0.6479**.
- H5: **NOT SUPPORTED**.

## 6. Selector generalisation (H6)

| k dev seeds | pick | dev | held-out | held rank | regret | beats random |
|---:|---|---:|---:|---:|---:|---:|
| 1 | `V8_1110` | 0.7500 | 0.7250 | 15.0 | 0.0021 | 94% |
| 2 | `V8_0010` | 0.6750 | 0.6479 | 10.0 | 0.0792 | 69% |
| 3 | `V8_0110` | 0.6167 | 0.6792 | 13.5 | 0.0479 | 88% |
| 4 | `V8_0110` | 0.6813 | 0.6792 | 13.5 | 0.0479 | 88% |
| 6 | `V8_0111` | 0.7250 | 0.6792 | 13.5 | 0.0479 | 88% |
| 8 | `V8_0111` | 0.7250 | 0.6792 | 13.5 | 0.0479 | 88% |
| 12 | `V8_0111` | 0.7542 | 0.6792 | 13.5 | 0.0479 | 88% |
| 16 | `V8_0111` | 0.7609 | 0.6792 | 13.5 | 0.0479 | 88% |
| 24 | `V8_0111` | 0.7729 | 0.6792 | 13.5 | 0.0479 | 88% |

- H6 at k=12: held rank 13.5/16, regret 0.0479, beats 88% of random picks — **NOT SUPPORTED**.

## 7. Compute (actual, selection charged in full)

- Board A: 8,748,536 ops over 240 runs.
- Board A2: 8,814,588 ops over 240 runs.
- Board B dev: 5,373,100 ops over 384 runs.
- Board B held: 5,480,202 ops over 384 runs.
- Selection board (k=12) + selected deployment: 3,082,803 ops.
- Total false positives: 0.

## 8. What is and is not established

| claim | status |
|---|---|
| HO8 tie is behavioural degeneracy, not instrument coarseness | NOT SUPPORTED |
| A heterogeneous substrate restores selectable signal | NOT SUPPORTED |
| Dev-to-held selection is predictable | SUPPORTED |
| modality_diag is the causal lever; two flags are inert | NOT SUPPORTED |
| V7_E all-on consolidation is dominant | NOT FALSIFIED |
| A dev-seeded selector generalises | NOT SUPPORTED |

Limitations preserved: the held-out split is fresh *instances* of the same
five domains, not a new distribution or a new modality; there is no external
replication (still 0); tasks are constructed by this programme; the engine
source is not independently reviewed. Nothing here changes the standing
AGI/RSI/Level-E status.

## 9. Exact next experiment

**Distribution-shift transfer.** The selector is validated only on fresh
instances. Next: build a *sixth* modality or a shifted task generator (new
primitives and length/depth distributions) never used for dev or held-out,
and require the dev-seeded selector to retain rank <= 4/16 and regret <= 0.05.
Falsifier: rank > 4 or regret > 0.05 under shift, which would show the signal
is instance-specific and the selection claim does not transfer.
