# RSI-HO-30 — DEPTH-4 RE-AUDIT: THE PUBLISHED 0.812 SURVIVES; INFLATION IS BUDGET-DEPENDENT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-30-DEPTH4-REAUDIT`
**Preregistration SHA-256:** `6af7319aa859411c…`
**RFC-3161 timestamp:** verified
**Verdict:** **`PUBLISHED_CLAIM_ROBUST`**
**Integrity:** standalone verifier PASS (per-arm recomputation, R0, verdict logic, no-false-accept check, tamper)

---

## 1. The falsification attempt

HO-19 published that the self-extended depth-4 catalog reaches **0.812** held-out
solve at a 51,200-check budget. HO-29 then showed the evaluator used for that
number over-reports true correctness by **22 pp inside the loop** (at a 3,200
budget).

This study re-ran HO-19's strongest arm on **fresh seeds** with both evaluators
— a deliberate attempt to falsify my own published success.

R0: OLD reported within 0.10 of 0.812. R1: calibrated true vs 0.762 (= 0.812 − 0.05).

## 2. Result

| arm | reported | **true** | `reported − true` | false accepts | ops |
|---|---:|---:|---:|---:|---:|
| OLD | 0.8438 | **0.7812** | **+0.0625** | 4 / 64 | 16,935 |
| **UNION_BATTERY** | 0.8125 | **0.8125** | **0.0000** | 0 | 18,930 |

* **R0 PASS** — the re-run reproduces the published figure (0.8438 vs 0.812,
  difference 0.032).
* **Calibrated = 0.8125 > 0.762** → **`PUBLISHED_CLAIM_ROBUST`**.
* The union battery costs **1.12×** and recovers **2 additional true solves**
  (0.781 → 0.8125) by continuing past false acceptances.

## 3. The new finding — inflation scales with budget

| budget | in-loop gap | source |
|---:|---:|---|
| 3,200 | **22.0 pp** | HO-29 |
| 51,200 | **6.25 pp** | HO-30 |

At low budget the search frequently accepts a look-alike early; at high budget
it more often reaches the exact atom before a look-alike is accepted, so the
inflation shrinks. **Therefore the correction to historical numbers is
budget-specific, not a single constant.**

This is good news with a caveat:
* HO-19's claim stands at its own budget;
* low-budget results elsewhere in the programme are inflated by up to ~20 pp and
  must be re-measured;
* no result is fabricated — the instrument's bias varies with search depth.

## 4. Honest limits

* One DSL family; 8 seeds × 8 tasks = 64 tasks, so the gap estimate (4/64) has
  a wide binomial CI (±~7 pp).
* Only the strongest arm was re-audited; other arms (S4_SCRATCH, shallower
  catalogs) were not.
* The 0.8125 calibrated value is point-identical to the published 0.812 **in
  this sample**, which is suggestive but not proof of equality in expectation.
* External replication: **0**.

## 5. Exact next objective — HO-31

**Calibration curve across budgets.** Run the same depth-4 family at
budgets ∈ {800, 3,200, 12,800, 51,200} with both evaluators and fit
`gap(budget)`, so that any historical reported number on this family can be
converted to a calibrated estimate. Acceptance: the gap is monotone decreasing
in budget with a bootstrap CI, and the fitted curve predicts HO-29's 22 pp at
3,200 within ±5 pp.

This converts a single audit into a reusable correction instrument for the
programme's back catalogue.

## 6. Evidence index

* `RSI_HO30_PREREGISTRATION.json` / `.tsr`
* `RSI_HO30_RESULTS.json` — 128 rows with candidate-ops and probe-ops separated
* `verify_ho30_offline.py`
* `cain/ho10_power/phase_ho30_depth4_reauth.py`
