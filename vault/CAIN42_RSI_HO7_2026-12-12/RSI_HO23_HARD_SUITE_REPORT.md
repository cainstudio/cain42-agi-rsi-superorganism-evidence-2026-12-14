# HARDER DISTRIBUTION-SHIFT SUITE — 1.000 SOLVE AT 0.25× OPS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Predeclared shift

Same public domain functions, harder inputs:

- training/test length **24–40** (was 6–12)
- value range **−50..50** (was ≈ −12..12)
- hidden-eval length **32–56**, wider values
- all 8 unseen domains, 16 fresh seeds

## 2. Result

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| **ALL + new atoms** | **1.0000** | **9,754** | 0 |
| CM (budget 760) | 0.3672 | 39,570 | 0 |

- **+0.6328** (95% CI +0.5979 to +0.6677), **16/16 wins**
- Ops ratio: **0.2465×**
- **`HARD_SUITE_PASS`**, zero false positives

Per-domain solve is **1.00 on all eight domains**, including the adversarial and
program-transformation families.

## 3. Interpretation

The solved programs are **exact algorithms**, not scale-fitted heuristics: once
the atom set covers a template, longer and wider inputs do not break it. The
architecture is scale-robust, and the current template suite is saturated.

## 4. Honest boundary

This is **not** a new function-class benchmark. It reuses the same public
templates with harder inputs, so it tests input-scale generalization, not novel
structure. A genuinely harder evaluation requires new function classes that are
not expressible by the current atoms — a benchmark-design task, to be
predeclared separately.

## 5. Evidence

- `RSI_HO23_HARD_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO23_HARD_RESULTS.json`
- `verify_ho23_hard.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/hard_suite.py`, `ho23_hard_suite_eval.py`
- External replication: **0**
