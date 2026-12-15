# RSI-HO-25d — P=32 DEDUPE IS THE CLEAN OPERATING POINT (0 FRESH REGRESSIONS)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-25d-ENDTOEND`
**Verdict:** **`P32_PREFERRED`**
**Evidence:** `ENDTOEND_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho25d_endtoend`

## 1. Question and pre-stated prediction

HO-25c found P=32 the minimal dedupe budget (≤0.5 % defects, ≤1.25× size) but did
not test end-to-end over-report. HO-25b's P=70 fix regressed one fresh task.
**Prediction (stated before running):** P=32 removes the discovery defect with
**0 fresh-seed regressions**; P=70 keeps its 1 regression. Falsifier: P=32 also
regresses a fresh task ⇒ precheck is the only clean fix.

## 2. Design

Full max-distinctness witness curves (`over = wrong/alive`, k ≤ 8) for three
catalogs on both sets:

| catalog | atoms | size ratio |
|---|---:|---:|
| std (P=4) | 2,411 | 1.000 |
| **P=32** | 2,708 | **1.123** |
| P=70 | 2,739 | 1.136 |

Sets: HO-25 discovery (48 tasks) + HO-26 fresh (48 tasks).

## 3. Results

### Discovery (HO-25, 48 tasks)

| catalog | k=8 mean | regressions vs std | improvements vs std | nonzero k=8 |
|---|---:|---:|---:|---|
| std | 0.020833 | — | — | 1 (task 26) |
| **P=32** | **0.000000** | 0 | 1 | **0** |
| P=70 | 0.000000 | 0 | 1 | 0 |

### Fresh (HO-26, 48 tasks) — the falsification set

| catalog | k=8 mean | **regressions** | improvements | nonzero k=8 |
|---|---:|---:|---:|---|
| std | 0.008681 | — | — | 2 (tasks 12, 26) |
| **P=32** | **0.007639** | **0** | 1 | 2 (12, 26) |
| P=70 | 0.007687 | **1** (task 40) | 1 | 3 (12, 26, 40) |

## 4. Interpretation

* **P=32 removes the recall defect end-to-end** (discovery k=8: 0.0208 → 0.000).
* **P=32 has zero fresh-seed regressions** and slightly improves the fresh mean
  (0.00868 → 0.00764). P=70's extra 31 atoms are what add the lone regression
  (task 40).
* The 2 residual fresh tasks (12, 26) are **genuine union-inseparable ambiguity**
  (truth present), *not* recall defects; dedupe correctly does not change them.

**Verdict `P32_PREFERRED`:** the HO-25b "not a free win" was a property of the
**P=70 budget**, not of dedupe. P=32 is the clean fix.

## 5. Recommendation (final for this thread)

| situation | fix |
|---|---|
| Author the tasks | **Truth-fit precheck** — exclude invalid tasks (≈2.5 %), no catalog growth |
| Solve arbitrary tasks | **P=32 dedupe** — removes recall defects, 0 regressions, 1.12× size |
| Do **not** use | P=70 as default (no benefit over P=32; adds 1 regression) |

Genuine union-inseparable ambiguity (≈2/48 tasks) is **outside** the dedupe fix
and belongs to the input-family-expansion thread (HO-24/26).

## 6. Compute (honest)

3 catalog builds; 96 tasks × 3 catalogs × (`|C|×204` union predictions + greedy
selection) ≈ few million atom-input evaluations, single core, minutes. All
charged.

## 7. Honest limits

- 48 + 48 tasks; one DSL family; internal evaluation; **external replication = 0**.
- The prediction and accept/reject rule were pre-stated in-code; this is a
  pre-stated internal confirmatory run, not an externally preregistered study.
- P=32's +12 % catalog size is a real build-cost increase; the precheck avoids it
  when the generator is available.
- The fresh set is HO-26's, re-used from HO-25b as the regression guard.

## 8. Exact next objective — HO-30

**Apply the P=32 catalog to the wider evaluator/active-probing thread** and test
whether it changes the HO-27/29 results, which used the std catalog. Preregister:
re-run one HO-27 (crossing) and one HO-29 (calibrated loop) arm under P=32; require
no regression and measure over-report/capability delta at ≤1.13× build cost.
Falsifier: P=32 regresses a task in those threads ⇒ keep std+catalog-precheck and
treat P=32 as benchmark-construction-only.
