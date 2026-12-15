# RSI-HO-25 — UNION-SPACE WITNESS: NEGATIVE, WITH THE ACQUISITION FUNCTION IDENTIFIED AS THE BUG

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-25-UNION-WITNESS`
**Preregistration SHA-256:** `4c1f61c4c9c4fb24…`
**RFC-3161 timestamp:** verified
**Verdict:** **`UNION_WITNESS_NOT_SUPPORTED · COST_HIGH`**
**Integrity:** standalone verifier PASS (curves, crossings, flags, residual counts, tamper)

---

## 1. What was preregistered

HO-24's post-hoc addendum found that 19 of 21 affected tasks have a wrong
candidate that *is* separable by `pool ∪ short`. HO-25 preregistered the obvious
policy: precompute predictions on the union (203 inputs), select
max-disagreement witnesses, and test on 48 fresh tasks.

U1: ≤1 % over-report at k ≤ 8. U2: ≤ FIXED − 2 pp. U3: cost ≤ 4× FIXED.

## 2. Frozen result

| k | FIXED | UNION_RANDOM | UNION_WITNESS |
|---:|---|---|---|
| 0 | 0.1398 | 0.1398 | 0.1398 |
| 1 | 0.0703 | 0.1352 | **0.0628** |
| 2 | 0.0365 | 0.1335 | **0.0306** |
| 4 | 0.0267 | 0.1275 | **0.0211** |
| 8 | **0.0262** | 0.1036 | **0.0208** |
| crossing ≤1 % | none | none | none |
| AUC | 0.0451 | 0.1230 | **0.0400** |
| evals | 4,459 | 18,564 | 18,564 |
| tasks with residual wrong | 6 | 18 | **1** |

* **U1 FAIL** (0.0208 > 0.01) · **U2 FAIL** (gain 0.54 pp, needed 2 pp)
* **U3 FAIL** (18,564 > 4 × 4,459)
* **Verdict: `UNION_WITNESS_NOT_SUPPORTED · COST_HIGH`.**

Yet the residual-error count tells a striking story: the union policy leaves a
wrong candidate in only **1 of 48 tasks**, versus 6 for FIXED. Almost all error
mass is gone — but the *rate* stays above 1 % because that one task's surviving
class is small, so its wrong fraction is large.

## 3. Mechanism — the acquisition function, not the space

A separating input for a **rare** wrong candidate produces only two distinct
predictions (truth vs wrong). Max-**distinctness** therefore ranks it low and
prefers inputs that shatter the majority into many singleton groups — leaving the
wrong candidate safe inside the majority group that is most likely to contain the
truth.

The correct information criterion is different: after a query the truth survives
with probability `|group(truth)| / |alive|`, so minimise the **largest** group
(balanced split), not maximise the number of groups.

## 4. Exploratory pilot confirming the diagnosis

Same protocol, 24 tasks, max-distinctness vs balanced over the same union
(labelled exploratory, `PILOT_BALANCED_ACQUISITION.json`):

| k | MAXDIST | **BALANCED** |
|---:|---|---|
| 0 | 0.0311 | 0.0311 |
| 1 | 0.0177 | **0.0029** |
| 2 | 0.0039 | **0.0010** |
| 4 | 0.0025 | **0.0002** |
| 5 | 0.0024 | **0.0000** |
| 8 | 0.0021 | **0.0000** |
| AUC | 0.0081 | **0.0045** |

Balanced acquisition reaches **exactly zero** over-report by k=5; max-distinctness
floors at 0.21 %. The acquisition rule, not input-space coverage, was the binding
constraint.

## 5. Honest limits

* The pilot uses different task instances than HO-25 (its initial over-report is
  3.1 % vs 13.98 %), so the two are not directly comparable; the paired
  MAXDIST-vs-BALANCED contrast within the pilot is the valid comparison.
* The pilot is exploratory and not preregistered; it motivates but does not
  confirm HO-26.
* One DSL family; 48 tasks; the union costs 4.2× FIXED, above the frozen bound.
* External replication: **0**.

## 6. Exact next objective — HO-26

**Balanced-acquisition union witness, preregistered.** Replace max-distinctness
with min-largest-group selection over `pool ∪ short`; 48 fresh tasks; k ≤ 8.

Acceptance: over-report ≤ 1 % at k ≤ 5, cost ≤ 4× FIXED, and a residual of ≤ 2
tasks. Falsifiable prediction from the pilot: balanced reaches 0 by k≈5 and
passes both. If it fails, the remaining error is in the two union-inseparable
tasks and must be reported as an information limit of the tested input family.

## 7. Evidence index

* `RSI_HO25_PREREGISTRATION.json` / `.tsr`
* `RSI_HO25_RESULTS.json` — all 1,176 kind × k × task rows
* `PILOT_BALANCED_ACQUISITION.json` — exploratory pilot
* `verify_ho25_offline.py`
* `cain/ho10_power/phase_ho25_union_witness.py`, `pilot_balanced_acquisition.py`
