# RSI-HO-7 FINAL — Q1 META-5200 vs COMPUTE-MATCHED CONTROL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**Combined preregistered verdict: `HO7_FINAL_SELECTOR_NOT_SUPPORTED`.**

The specific compute-matched comparison requested — Q1_META5200 vs the
compute-matched nonrecursive control — **passes**. The combined selector gate
fails only because the treatment costs **1.178×** the HO6 selector, above the
preregistered 1.10× cap.

## Results (48 fresh drand seeds, 5 untouched domains, 0 FP)

| Arm | Unseen mean | Full ops | FP |
|---|---:|---:|---:|
| Q1_META5200 | 0.4191 | 25,924 | 0 |
| Q1_STATIC | 0.4965 | 25,679 | 0 |
| HO6_SELECTED | 0.3065 | 22,008 | 0 |
| COMPUTE_MATCHED | 0.3492 | 26,008 | 0 |

| Hypothesis | Effect | 95% CI | Holm p | Compute | Result |
|---|---:|---|---:|---:|---|
| **P1: Q1_META5200 − compute-matched CM** | **+0.0699** | **+0.0022 to +0.1377** | **0.0379** | **0.997×** | **PASS** |
| P2: Q1_META5200 − HO6 selected | +0.1126 | +0.0235 to +0.2017 | 0.0167 | **1.178×** | capability pass, **compute fail** |
| P3: Q1_META5200 − Q1 static | −0.0774 | −0.1838 to +0.0290 | 0.928 | 1.009× | not significant |

## What this means

- The requested **compute-matched superiority over the nonrecursive control is
  demonstrated**: +0.0699 with a confidence interval above zero, at 0.997× the
  control's operations, zero false positives.
- The selector is **not yet fully fixed** in the combined sense: it costs 1.178×
  the HO6 selector. The 1.10× gate is not lowered.
- Q1 static is numerically higher than Q1_META5200 (0.4965 vs 0.4191) but the
  paired difference is not significant; the meta wrapper is not adding reliable
  capability on this seed set.

## Exact next experiment

A preregistered **Q1_META4300** (or a direct Q1 instantiation with a cheaper
meta loop) that keeps the CM advantage and brings HO6-relative compute to
≤1.10×. Do not reuse these seeds; freeze a new preregistration.

## Evidence

- `RSI_HO7_FINAL_PREREGISTRATION.json` + RFC-3161 `.tsr`
- `RSI_HO7_FINAL_RESULTS.json` (48 seeds × 4 arms, raw rows)
- `verify_ho7_final.py`
- External replication: **0**
