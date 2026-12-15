# RSI-HO-31 RECALL AUDIT — 16.7 % OF THE CALIBRATED FAMILY IS UNIDENTIFIABLE; THE GAP IS REAL BUT CAPABILITY IS UNDERSTATED

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** independent adversarial audit (read-only over HO-31 raw rows)
**Evidence:** `HO31_RECALL_AUDIT.json`
**Reproduce:** `python3 -m cain.ho10_power.audit_ho31_recall`

> **Scope.** Does not change the frozen HO-31 verdict. It applies the HO-25
> catalog-recall audit to the evaluator-calibration thread and re-estimates the
> gap on identifiable tasks.

## 1. Question

HO-29/30/31 measure a "reported (accepted) vs true (generator oracle)" gap.
HO-31's tasks are chosen by `calibrated_depth4_specs` to **defeat the depth-3
catalog** — exactly the hard depth-4 compositions that a `_PROBES`-deduped
depth-4 catalog is most likely to collapse. Two competing hypotheses:

- **H1 contamination:** recall-defective tasks (truth absent) produce look-alike
  false accepts → the gap is inflated by task construction.
- **H2 genuine:** the gap comes from identifiable tasks; recall defects merely
  depress absolute rates.

## 2. Result

### 2.1 Prevalence on this family is 6.7× the random-family rate

| task family | recall-defect rate |
|---|---:|
| random depth-4 (HO-25c, 320 tasks) | 2.50 % |
| **calibrated depth-4 (HO-31, 48 tasks)** | **16.67 %** (8 / 48) |

Reproducing HO-31's exact generation (`calibrated_depth4_specs(seed,6,l2,'ho19')`,
data seed `seed+777`), **8 of 48 truths are absent from the P=4 depth-4 catalog**.

### 2.2 H1 is rejected — false accepts are all on valid tasks

| | tasks |
|---|---|
| false accepts (OLD) | 4 tasks: `(26004533,0), (26045745,1), (26045745,5), (26082424,3)` |
| of which recall-defect tasks | **0** |
| of which valid tasks | **4** |

All 8 recall-defect tasks are simply **unsolvable** (accepted = false in both
arms; they contribute 0/0). Excluding them **increases** the OLD gap slightly:

| budget | OLD gap (all) | OLD gap (**identifiable only**) | UNION gap (all / identifiable) |
|---:|---:|---:|---:|
| 800 | 0.0000 | 0.0000 | 0.0 / 0.0 |
| 3,200 | 0.0417 | **0.0500** | 0.0 / 0.0 |
| 12,800 | 0.0417 | **0.0500** | 0.0 / 0.0 |
| 51,200 | 0.0833 | **0.1000** | 0.0 / 0.0 |

So the reported-vs-true gap is a **genuine evaluator miscalibration on
identifiable tasks**, not a recall artifact. The UNION battery remains **gap-free
(0.0 at every budget)** even on identifiable tasks.

### 2.3 H2 holds — absolute capability is understated

At budget 51,200: `reported_all = 0.8333`, `true_all = 0.75`, but on the 40
identifiable tasks `reported = 1.000`, `true = 0.900`. The **~17 % invalid-task
rate caps every reported/true rate at 40/48 = 0.833** and depresses the absolute
true rate by **≈10–15 pp**.

## 3. What this establishes

| Claim | Status |
|---|---|
| Calibrated depth-4 family has 16.7 % recall defects | **YES** (8/48) |
| The reported-vs-true gap is caused by recall defects | **NO** (H1 rejected) |
| The gap is larger on identifiable tasks (0.10 vs 0.083 @51k) | **YES** |
| UNION battery is gap-free on identifiable tasks | **YES** (0.0) |
| Absolute capability numbers are understated by ≈10–15 pp | **YES** |
| HO-30 "robust" decision is threatened | **NO** — understatement makes it *conservative* |

## 4. Actionable correction for the loop

- **The gap conclusion (HO-29/31) stands and is slightly stronger.**
- **Absolute capability claims on this family must precheck identifiability.**
  Report capability on identifiable tasks (or ship a truth-fit precheck) —
  otherwise ~1-in-6 tasks silently cap performance.
- P=32 dedupe (HO-25d) or the generator precheck (HO-25c) both apply; on a family
  with 16.7 % defects the precheck is strongly preferred (no catalog growth).

## 5. Compute (honest)

One P=4 depth-4 catalog build; 48 tasks × (spec calibration + `|l3|×` visible/
hidden/ground matches) ≈ a few million atom-input evaluations; raw-row
re-analysis. Single core, minutes. All charged.

## 6. Honest limits

- 48 tasks; the "identifiable" denominator is 40; binomial CIs are wide
  (8/48 defect rate 95 % CI ≈ [8 %, 29 %]).
- One family, one depth; the defect classification uses vis+hid+`_ground`.
- Read-only audit; no re-run of the solver under P=32 (that is the next study).
- Internal; **external replication = 0**.

## 7. Exact next objective — HO-33

**Identifiability-gated capability on the calibrated depth-4 family.** Preregister:
apply the truth-fit precheck to `calibrated_depth4_specs`, re-measure OLD/UNION
reported+true over 4 budgets on identifiable tasks only, with bootstrap CIs.
Acceptance: prechecked true capability exceeds the unfiltered figure by ≥8 pp,
UNION gap stays 0.0, and the defect rate after precheck is 0. Falsifier: precheck
does not raise capability ⇒ defective tasks were not actually unsolvable.
