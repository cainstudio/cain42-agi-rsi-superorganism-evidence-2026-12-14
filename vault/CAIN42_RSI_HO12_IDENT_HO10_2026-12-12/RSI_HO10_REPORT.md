# RSI-HO-10 — FRESH-SEED CONFIRMATION WITH SHIFT TRANSFER

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`CORRECTED_IDENTIFIABILITY_NOT_CONFIRMED`**
**Prereg SHA-256:** `602b505e7ad7421d0dc153cb6f2f6643edf807748b1356635bc485d1e0878f72`
**RFC 3161:** verified (https://timestamp.sectigo.com)
**Wall time:** 82.57 s

> **Reading note.** The frozen binary verdict is negative. H3', H4', H6' and H7'
> all passed; the failure is H2' (functional-spread std ratio 2.28 < 3.0, IQR
> ratio 8.51) plus the H5' equivalence margin missing by 0.00125. The
> two-study meta-analysis in `RSI_HO9_HO10_META_ANALYSIS.json` reports the
> replicated effect sizes and states explicitly that the selector's advantage
> over a uniform random pick is *not* statistically significant.

## 1. Design

Fresh drand seeds, corrected definitions frozen before execution, and a
40-task shifted family (larger grids/trees/strings + two new 1D domains)
that neither HO-9 board saw. No HO-9 seed is reused.

## 2. H1' — degeneracy of the homogeneous substrate

- Largest modal class: **80%** of 10 arms.
- Conditional per-task identity: **100.00%** of 675 arm-seed pairs.
- Empty-mechanism arms: R8_N_C8_A2_S3.
- H1': **SUPPORTED**.

## 3. H2' — functional signal

- A functional spread: std 0.0421, IQR 0.0182.
- B dev spread: std 0.0959, IQR 0.1552.
- Ratios: std **2.28x**, IQR **8.51x**.
- H2': **NOT SUPPORTED**.

## 4. H3' — dev to held predictability

- Spearman **rho = 0.970** (95% CI 0.859 to 0.988).
- H3': **SUPPORTED**.

## 5. H4' — causal lever

| flag | held effect | 95% CI |
|---|---:|---|
| `auto_synergy` | +0.0086 | [-0.0063, +0.0235] |
| `budget_pacer` | +0.0128 | [-0.0178, +0.0433] |
| `modality_diag` | +0.1799 | [+0.1283, +0.2316] |
| `backward_pruner` | -0.0130 | [-0.0344, +0.0084] |

- H4': **SUPPORTED**.

## 6. H5' — V7_E non-superiority

- Paired `1111 - 1110` held: **-0.0312** (95% CI -0.1157 to +0.0532; 7W/3T/14L).
- H5' (|diff| <= 0.03): **NOT SUPPORTED**.

## 7. H6' — selector on held-out

| k | pick | dev | held | regret | beats random |
|---:|---|---:|---:|---:|---:|
| 1 | `V8_0111` | 0.9250 | 0.7521 | 0.0073 | 94% |
| 2 | `V8_1110` | 0.7250 | 0.7448 | 0.0146 | 88% |
| 3 | `V8_1110` | 0.7500 | 0.7448 | 0.0146 | 88% |
| 4 | `V8_0111` | 0.7375 | 0.7521 | 0.0073 | 94% |
| 6 | `V8_1111` | 0.7750 | 0.7135 | 0.0458 | 81% |
| 8 | `V8_1111` | 0.7781 | 0.7135 | 0.0458 | 81% |
| 12 | `V8_1111` | 0.7812 | 0.7135 | 0.0458 | 81% |
| 16 | `V8_1111` | 0.7828 | 0.7135 | 0.0458 | 81% |
| 24 | `V8_0111` | 0.7417 | 0.7521 | 0.0073 | 94% |

- Pick `V8_1111` in held top tier: **True** (tier: V8_0110, V8_0111, V8_1110, V8_1111).
- H6': **SUPPORTED**.

## 8. H7' — distribution-shift transfer

- Pick `V8_1111`: shift mean **0.6792**, shift best **0.6958**, regret **0.0167**.
- Shift top 5: V8_0111, V8_1110, V8_0110, V8_1111, V8_1011.
- Held top 5: V8_0110, V8_0111, V8_1110, V8_1111, V8_1011.
- Pick in shift top tier: **True** (beats 81% of random picks).
- H7': **SUPPORTED**.

## 9. Compute and integrity

- Board A: 8,324,639 ops / 240 runs.
- Board B dev: 5,311,588 ops / 384 runs.
- Board B held+shift: 7,563,314 ops / 384 runs.
- False positives: **40**.

## 10. Limits

The shift is an instance/family shift, not a new modality. Tasks are
constructed by this programme. There is no external replication (0) and
no independent review. A positive result here licenses a claim about
*selection identifiability on these constructed substrates*, not about
AGI, RSI, or Level E. The standing status is unchanged.
