# RSI-HO-9 — POST-HOC ANALYSIS ADDENDUM

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**This addendum does not change the frozen preregistered verdict:**
`SUBSTRATE_IDENTIFIABILITY_NOT_SUPPORTED`. It records three implementation bugs and their
corrected values, then motivates a fresh-seed confirmatory study.

## 1. H1 — within-class identity (implementation bug)

- Original unconditional identity: **98.81%**
  (largest modal class 80% of arms).
- Conditional on the two arms actually holding the same mechanism: **100.00%** of 693 arm-seed pairs (A), **100.00%** of 713 (A2).
- The two unconditional disagreements occur on seeds where the arm had
  left its modal mechanism. Conditional identity is exact.
- Corrected H1: **SUPPORTED** (post-hoc).

## 2. H6 — selector rank orientation (implementation bug)

| quantity | value |
|---|---:|
| pick | `V8_0111` |
| original ascending rank | 13.5 |
| corrected rank (1 = best) | 3.5 |
| held mean | 0.6792 |
| held oracle best | 0.7271 |
| regret | 0.0479 |
| beats random fraction | 88% |

Corrected H6: **SUPPORTED** (post-hoc).

## 3. H2 — spread is inflated by the deliberately broken arm

| board | range | std | IQR |
|---|---:|---:|---:|
| A raw | 0.3073 | 0.0962 | 0.0078 |
| A functional (no empty mechanism) | 0.0156 | 0.0057 | 0.0078 |
| B dev | 0.3156 | 0.1071 | 0.1083 |
| B held | 0.2583 | 0.0851 | 0.1531 |

The preregistered raw 2x criterion fails (ratio 1.03). Functionally,
the homogeneous board is near-degenerate (range 0.016 among working
arms) while the multimodal board spans 0.26. The criterion was badly
chosen; that is a design error, not evidence against the substrate
hypothesis. It is tested properly in RSI-HO-10.

## 4. H5 — V7_E is held-out top, but not distinctly

- Corrected held-out rank of `V8_1111`: **1.0/16**.
- `V8_1111` minus `V8_1110`: **+0.0021** (paired 95% CI -0.0829 to +0.0871; 11W/1T/12L).
- The preregistered claim that V7_E is not optimal is **falsified**.
- The stronger claim that V7_E is distinctly better than the 3-flag
  arm is **not supported**.

## 5. H4 — one causal lever, not four

- `modality_diag`: +0.1475 (CI +0.1208..+0.1743).
- `budget_pacer`: dev +0.0419, held -0.0137 — sign inconsistent, **NOT ESTABLISHED**.
- `auto_synergy`: +0.0108; `backward_pruner`: +0.0066 — null.

## 6. Top-tier membership

- 4/16 arms are within 0.05 of the held-out best.
- Selector pick in top tier: **True**.

## 7. What this addendum does not do

It does not convert a failed preregistered study into a success. The
corrected claims require a fresh-seed, preregistered confirmation with
the corrected definitions fixed *before* execution. That is RSI-HO-10.
