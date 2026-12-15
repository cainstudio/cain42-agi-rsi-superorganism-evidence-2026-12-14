# RSI-HO-21 — THE HIDDEN SPLIT IS NOT DISTRIBUTION-ROBUST: SOLVE RATES ARE INFLATED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-21-EVALUATOR-SHIFT-AUDIT`
**Preregistration SHA-256:** `6ebd69c8f99d4083…`
**RFC-3161 timestamp:** verified
**Verdict:** **`EVALUATOR_BLIND_SPOT_CONFIRMED · REPAIR_NOT_CONFIRMED`**
**Integrity:** standalone verifier PASS (aggregates, per-arm replay, flags, verdict, tamper)

---

## 1. Why this audit

Every solve-rate claim in this programme is certified by the same evaluator: a
candidate must match `train + adv + test` and an 8-example `hidden_eval` drawn
from the **same distribution**. A pilot found wrong programs that pass all four
and then fail on distribution-shifted inputs. If that happens inside the real
search, reported solve rates overstate true correctness.

This is a verification-critical question, so it was preregistered and run on the
composition DSL (depth-4 targets, 2,411-atom catalog).

## 2. Part A — the blind spot exists

24 tasks, full catalog classification:

| Quantity | Value |
|---|---:|
| atoms passing train + adv + test | 3,307 |
| of those, passing the 8-example hidden split | 3,149 |
| **of those, failing a labelled shift battery** | **120** |
| **false-accept rate** | **3.81 %** |

A1 (≥ 2 %) **PASSES**. About one in twenty-six atoms that the evaluator would
accept is not the target function.

## 3. Part B — the impact is large, and the repair is incomplete

72 tasks per arm; the same search order in both arms (paired); every accepted
program verified on 132 fresh labelled probes that **include** the shift battery.

| Arm | reported | **true** | **over-report** | mean ops | flagged |
|---|---:|---:|---:|---:|---:|
| STANDARD (existing evaluator) | 0.6806 | **0.5139** | **+0.1667** | 1,447 | 6 |
| SHIFT (+ labelled shift battery) | 0.6667 | **0.5833** | **+0.0833** | 1,559 | 136 |

* **B1 PASSES**: the existing evaluator over-reports by **+16.7 percentage
  points** (68.1 % reported vs 51.4 % true).
* **B2 FAILS**: the shift battery cuts the over-report from 16.7 pp to 8.3 pp
  and *raises* true solve from 51.4 % to 58.3 % (because the search rejects
  wrong atoms and keeps looking), but does not reach the ≤1 pp criterion.
* The SHIFT arm's "flagged" count (136) is a definitional artifact: every
  shift-split rejection is counted as a false positive by the wrapper.

**Verdict: `EVALUATOR_BLIND_SPOT_CONFIRMED · REPAIR_NOT_CONFIRMED`.**

## 4. What this means for the programme

1. **Reported solve rates produced with a same-distribution hidden split are
   optimistic.** On this family the inflation is 16.7 pp — larger than most of
   the effect sizes the programme reports.
2. **Distribution shift is the causal factor**, not noise: the look-alikes agree
   on 19 in-distribution examples and diverge on long/large/constant/
   alternating/zero inputs.
3. **A labelled shift battery is necessary but not sufficient.** It raises true
   capability (51.4 → 58.3 %) while only halving the over-report.
4. **Search should continue past a failed candidate**, not stop at the first
   acceptance. The SHIFT arm's true-solve gain comes precisely from that.

### Cross-check against this cycle's own results

* **HO-20** is unaffected: the selected atom in every cell was verified to be
  the exact `mod_m` function, so 1.000 is a true-solve rate.
* **HO-19** solve rates are *potentially* optimistic by the same mechanism.
  Its structural findings (behaviour-set equality, build-cost comparison) are
  unaffected because they do not depend on the evaluator.
* This audit does **not** claim any prior result is fabricated — only that the
  certification instrument is weaker than the claims resting on it.

## 5. Required verification upgrade (proposal, not yet adopted)

1. Hidden evaluation must include **labelled out-of-distribution probes**
   (length, magnitude, constants, alternation), not only same-distribution
   samples.
2. The search must **continue after a rejected candidate** until a program
   passes both splits or the budget is exhausted.
3. Re-run the headline capability numbers under the upgraded evaluator and
   publish the deltas. Expected: several reported solve rates fall.

## 6. Limitations

* One DSL family; the 16.7 pp inflation is family-specific (collapse-prone
  reducers such as `max`/`distinct` over sign/mod atoms make many programs
  behaviourally close). The *mechanism* is general; the magnitude is not.
* The shift battery is a fixed 12-input battery; a richer battery may close more
  of the gap.
* 72 tasks per arm; over-report CIs are not bootstrapped here (the per-task rows
  are published for reanalysis).
* External replication: **0**.

## 7. Exact next objective — HO-22

**Adversarial hidden-split construction.** Instead of a fixed shift battery,
generate hidden probes *against the accepted candidate*: search for inputs where
two accepted atoms disagree, and use those as the discriminator. Acceptance:
over-report ≤ 1 pp at ≤ 2× the standard evaluator's ops, on 72 fresh tasks, with
the true-solve rate not falling below the STANDARD true-solve rate.

Falsifiable prediction: active disagreement search reduces the over-report by at
least an order of magnitude, because it targets exactly the equivalence class
the hidden split is blind to.

## 8. Evidence index

* `RSI_HO21_PREREGISTRATION.json` / `.tsr`
* `RSI_HO21_RESULTS.json` — Part A rows and all 144 Part B rows
* `verify_ho21_offline.py`
* `cain/ho10_power/phase_ho21_evaluator_audit.py`
