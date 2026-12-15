# RSI-HO-31 — CALIBRATION CURVE: MY BUDGET-DEPENDENCE HYPOTHESIS IS FALSIFIED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-31-CALIBRATION-CURVE`
**Preregistration SHA-256:** `1fd360ffc785cf2d…`
**RFC-3161 timestamp:** verified
**Verdict:** **`CALIBRATION_CURVE_NOT_SUPPORTED`**
**Integrity:** standalone verifier PASS (per-budget recomputation, rho, three gates, verdict, no-false-accept check, tamper)

---

## 1. Hypothesis under test

HO-29 measured a 22 pp reported-vs-true gap at 3,200 checks; HO-30 measured
6.25 pp at 51,200. I hypothesised the inflation **decreases** with budget and
that a fitted curve could convert historical reported numbers into calibrated
estimates.

8 fresh seeds × 6 depth-4 calibrated tasks, each run at four budgets with both
evaluators.

## 2. Result — the hypothesis fails

| budget | OLD reported | OLD true | **gap** | false accepts | UNION gap |
|---:|---:|---:|---:|---:|---:|
| 800 | 0.0625 | 0.0625 | **0.0000** | 0 | 0.0000 |
| 3,200 | 0.1875 | 0.1458 | **+0.0417** | 2 | 0.0000 |
| 12,800 | 0.5000 | 0.4583 | **+0.0417** | 2 | 0.0000 |
| 51,200 | 0.8333 | 0.7500 | **+0.0833** | 4 | 0.0000 |

* **V1 FAIL** — `Spearman(budget, gap) = +0.949`. The gap **rises** with budget
  on this family, it does not fall.
* **V2 PASS** — the calibrated evaluator is **gap-free at every budget**
  (0.0000 at 800, 3,200, 12,800 and 51,200).
* **V3 FAIL** — the span across budgets is 8.3 pp, below the required 10 pp.

**Verdict: `CALIBRATION_CURVE_NOT_SUPPORTED`.**

## 3. What this corrects

1. **The budget-dependence is not a simple decreasing curve.** HO-30's inference
   — "inflation shrinks with budget" — does not hold on this family. The gap is
   non-decreasing (0 → 4.2 → 4.2 → 8.3 pp). More budget means more candidates
   examined and more look-alike acceptances, not fewer.
2. **HO-29's 22 pp cannot be extrapolated across task recipes.** HO-29 used the
   uncalibrated 4-op recipe; HO-31 uses the depth-4 family calibrated against
   L2. Cross-family conversion is invalid.
3. **The practical correction is not a formula but a re-measurement.** The one
   thing that holds uniformly is V2: with the union battery the gap is exactly
   zero at every budget tested. The honest procedure for historical numbers is
   therefore **re-run them under the battery**, not apply a fitted offset.

## 4. A measurement subtlety I must disclose

At budget 800, OLD accepted 3 programs (all "true" by the 140-probe truth set)
while UNION accepted 2. The battery rejected one program that the truth set
called correct. The likely explanation is that the program fails on some union
input **outside** the 140-probe truth set, i.e. it was genuinely wrong and my
truth metric under-detected it.

Consequence: in HO-29/30/31 the truth set (`_ground`) is **not a superset of the
union battery**. Ground truth should be defined as `ground ∪ battery` so that a
correct rejection can never be scored as a lost solve. This does not change the
V2 conclusion (the battery is at least as strict as any truth set it is compared
to), but it can bias the OLD arm's true rate upward by a few pp.

## 5. Honest limits

* 48 tasks per budget; gaps of 2/48 and 4/48 have wide binomial CIs.
* One family, one depth; budgets chosen a priori.
* The truth-set issue in §4 is unresolved in this record and is the first fix
  for the next study.
* External replication: **0**.

## 6. Exact next objective — HO-32

**Truth-set repair and a clean calibration measurement.** Define ground truth as
`ground ∪ battery ∪ fresh` probes (a superset of everything the evaluator
checks), re-run the four-budget sweep, and report `gap(budget)` with bootstrap
CIs. Acceptance: with the superset truth, the OLD gap is measured without the
§4 bias, and the battery gap remains 0.00 at every budget. This settles whether
the non-monotone shape is real or an artifact of the truth-set asymmetry.

## 7. Evidence index

* `RSI_HO31_PREREGISTRATION.json` / `.tsr`
* `RSI_HO31_RESULTS.json` — 384 rows across 4 budgets × 2 arms
* `verify_ho31_offline.py`
* `cain/ho10_power/phase_ho31_calibration_curve.py`
