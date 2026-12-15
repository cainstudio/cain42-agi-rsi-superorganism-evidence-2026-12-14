# RSI-HO-29 — CALIBRATED EVALUATION IN THE LOOP: 22 pp GAP REMOVED, TRUE CAPABILITY UP

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-29-CALIBRATED-LOOP`
**Preregistration SHA-256:** `cff933557f0c0e23…`
**RFC-3161 timestamp:** verified
**Verdict:** **`CALIBRATED_EVAL_SUPPORTED · COST_OK`**
**Integrity:** standalone verifier PASS (per-arm reported/true/gap/false-accepts/ops, four conditions, verdict, tamper)

---

## 1. What this cycle tested

HO-21 found that same-distribution hidden evaluation over-reports true
correctness. HO-22…28 built and confirmed a repair (balanced disagreement
witnesses over `pool ∪ short`) but always measured it **as an evaluator**. This
is the first test of the repair **inside the real search loop**, where a
rejected look-alike forces the search to continue.

100 fresh depth-4 tasks, budget 3,200 candidate checks per task:

* **OLD** — `IndependentBlindedEvaluatorV4` (train + adv + test + 8 hidden).
* **UNION_BATTERY** — OLD plus all 204 labelled union probes; failure = reject,
  search continues.

Ground truth: agreement with the generator's function on 140 fresh probes.

## 2. Result

| arm | reported | **true** | `reported − true` | false accepts | ops |
|---|---:|---:|---:|---:|---:|
| OLD | 0.6700 | **0.4500** | **+0.2200** | **22** | 1,629 |
| **UNION_BATTERY** | 0.5800 | **0.5800** | **0.0000** | **0** | 2,228 |

* **E1 PASS** — calibration gap exactly **0.000** (≤1 pp).
* **E2 PASS** — true solve **0.580 ≥ 0.440** (actually *higher* than OLD).
* **E3 PASS** — cost **1.37×**, far below the 5× bound (the battery only runs on
  candidates that already passed the hidden split).

**Verdict: `CALIBRATED_EVAL_SUPPORTED · COST_OK`.**

## 3. What this establishes

1. **The inflation is 22 percentage points inside the loop** — larger than
   HO-21's 16.7 pp, and 22 of 100 "solves" were wrong programs.
2. **The repair eliminates it exactly** — reported equals true, zero false
   accepts, verified independently.
3. **Calibration improves capability.** The search that rejects a false
   acceptance continues and finds a correct program: true solve rises from
   45 % to 58 % while *reported* solve falls from 67 % to 58 %. The honest
   number is both lower and better.
4. **The cost is small** — 1.37×, because the battery is only invoked on
   candidates that already passed the hidden split.

This closes the loop from "our instrument over-reports" to "the fixed instrument
gives a better and honest number".

## 4. Consequence for the programme's published numbers

Any solve rate produced on this DSL family with the 8-example hidden split is
optimistic by roughly 20 pp. That includes several composition and candidate-
generation results. The affected numbers are **not fabricated**; they were
measured with an instrument now shown to be miscalibrated. They must be re-run
under the calibrated evaluator before being cited as capability.

## 5. Honest limits

* One DSL family; tasks self-constructed by the same programme.
* The battery labels are oracle labels from the generator — legitimate in a
  generated-task lab, but a real deployment needs a held-out labelled generator.
* 100 tasks; the calibration gap estimate has a binomial CI of roughly ±9 pp at
  n=100 for each arm, so "0.000" is exact *in this sample*, not an infinite-
  sample guarantee.
* Cost 1.37× is specific to this family where hidden acceptance is rare.
* External replication: **0**.

## 6. Exact next objective — HO-30

**Re-audit a published headline claim under the calibrated evaluator.** Take the
candidate-generation result (PROPOSED 0.5938 vs RANDOM 0.0781, HO-18) and re-run
it with the union battery in place of the hidden split, on fresh seeds. Report
the calibrated solve rates, the gap for each arm, and whether the treatment
advantage survives.

Acceptance: the direction and rough magnitude of the advantage survive
(treatment − control ≥ +0.20 calibrated), **or** an explicit statement that the
published advantage was partly an evaluation artifact. Either outcome is
publishable and the second would require correcting the public claim.

## 7. Evidence index

* `RSI_HO29_PREREGISTRATION.json` / `.tsr`
* `RSI_HO29_RESULTS.json` — 200 rows with candidate-ops and probe-ops separated
* `verify_ho29_offline.py`
* `cain/ho10_power/phase_ho29_calibrated_loop.py`
