# RSI-HO-32 — TRUTH-SET REPAIR: THE GAP RISES WITH BUDGET, THE REPAIR STAYS AT ZERO

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-32-TRUTH-REPAIR`
**Preregistration SHA-256:** `48b907852b7bbd49…`
**RFC-3161 timestamp:** verified
**Verdict:** **`TRUTH_REPAIR_SUPPORTED`**
**Integrity:** standalone verifier PASS (superset check, per-budget recomputation, bootstrap CI replay, classification, verdict, tamper)

---

## 1. What was repaired

HO-31 disclosed that its 140-probe "ground truth" was **not a superset** of the
204-probe union battery, so a program correctly rejected by the battery could be
scored as a true solve. HO-32 defines

> **TRUTH = ground ∪ battery ∪ fresh** (377 labelled probes, deduplicated)

which strictly contains every input any evaluator checks, and re-measures the
four-budget curve on the same depth-4 family (8 seeds × 6 tasks).

## 2. Result

| budget | OLD reported | OLD true | **gap** | 95 % CI | false accepts | UNION rep = true |
|---:|---:|---:|---:|---|---:|---:|
| 800 | 0.0208 | 0.0000 | **+0.0208** | [0.000, 0.062] | 1 | 0.0000 |
| 3,200 | 0.1250 | 0.1042 | **+0.0208** | [0.000, 0.062] | 1 | 0.1042 |
| 12,800 | 0.5417 | 0.4583 | **+0.0833** | [0.021, 0.167] | 4 | 0.5000 |
| 51,200 | 0.9167 | 0.7917 | **+0.1250** | [0.042, 0.229] | 6 | **0.8958** |

* **T1 PASS** — truth (377) strictly contains battery (204) in every cell.
* **T2 PASS** — the calibrated evaluator is **gap-free at every budget**
  (0.0000 at 800/3,200/12,800/51,200).
* Endpoint difference `gap(800) − gap(51,200)` = **−0.104 with CI [−0.188, −0.021]**,
  which excludes zero: **the gap significantly increases with budget.**

**Verdict: `TRUTH_REPAIR_SUPPORTED`.**

## 3. Corrections this forces

1. **HO-31's zero gap at 800 was an artifact.** With the superset truth, OLD
   accepted one wrong program at 800 (gap 2.1 pp). The suspicion I recorded in
   HO-31 §4 was correct.
2. **The gap at 51,200 is 12.5 pp, not the 6.25 pp of HO-30 or 8.3 pp of HO-31.**
   Those were under-estimates caused by the weaker truth set.
3. **The increasing-with-budget shape is real** (CI excludes zero), not noise:
   more budget means more candidates examined and therefore more look-alike
   acceptances, even though true capability also rises.
4. **HO-30's "published claim robust" verdict survives but with a thinner
   margin.** With the repaired truth, OLD's true rate at 51,200 is 0.792 versus
   the published 0.812 (difference 0.020), still inside the 0.05 threshold — but
   the earlier 0.8125 was generous.

## 4. What the repair buys

At 51,200 the calibrated evaluator raises **true** solve from **0.7917 (OLD) to
0.8958**, because rejecting a false acceptance lets the search continue, at a
compute cost of **1.16×** (16,104 vs 13,835 evaluations). Calibration and
capability move together.

## 5. Honest limits

* 48 tasks per budget; CIs are wide at the extremes (e.g. [0.042, 0.229] at
  51,200).
* One family, one depth, four a-priori budgets.
* The truth set is larger but still finite; a wrong program can in principle
  agree on all 377 probes. The measured gaps are therefore **lower bounds**.
* External replication: **0**.

## 6. Exact next objective — HO-33

**A complete, independently executable reproduction kit for the evaluator-repair
thread (HO-21…HO-32).** The programme has eleven studies, eleven sealed packages
and eleven zero-import verifiers, but no single command that a stranger can run
to reproduce the whole thread. HO-33 will produce:

* a self-contained directory with the 11 result files and 11 verifiers,
* one `verify_all.py` that runs every verifier and prints a single PASS/FAIL,
* a `README.md` with exact commands and expected outputs,
* a `Dockerfile` with no third-party dependencies,
* a signed manifest over the kit, tested end-to-end from a clean copy.

Acceptance: `verify_all.py` returns PASS on a fresh copy of the kit, and the kit
contains no CAIN imports. This is the prerequisite for the programme's first
genuine external replication attempt.

## 7. Evidence index

* `RSI_HO32_PREREGISTRATION.json` / `.tsr`
* `RSI_HO32_RESULTS.json` — 384 rows with truth/battery sizes recorded per cell
* `verify_ho32_offline.py`
* `cain/ho10_power/phase_ho32_truth_repair.py`
