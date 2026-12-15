# RSI-HO-25c — RECALL-DEFECT PREVALENCE AND THE MINIMAL DEDUPE BUDGET

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-25c-PREVALENCE`
**Verdict:** **`PREVALENCE_CHARACTERISED_WARRANTED`**
**Evidence:** `PREVALENCE_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho25c_prevalence`

## 1. Question

HO-25b showed the recall defect is real and fixed by rich dedupe (70 probes), but
that fix is not free (+14 % catalog; one fresh-seed regression). Three questions
decide adoption:

- **Q1** How often is the true function absent from the production catalog?
- **Q2** What is the smallest dedupe probe budget that removes defects, at what
  catalog-size cost?
- **Q3** Can a generator-side truth-fit precheck capture the benefit without
  growing the catalog?

## 2. Design

- **320 fresh tasks** (160 deterministic seeds × 2), unused by HO-25/26, sample
  size fixed before execution.
- Dedupe probe budgets **P ∈ {4 (std), 8, 16, 32, 70 (rich)}**; catalog built
  once per budget.
- **Recall defect** := truth absent from the consistent candidate set (checked
  on the generator's ground set). Wilson 95 % CI over tasks.
- Pre-stated rule: a fix is warranted iff the std prevalence **lower CI > 0.5 %**.

## 3. Result — monotone dose-response

| dedupe probes P | catalog atoms | size ratio | defects / 320 | rate | Wilson 95 % CI |
|---:|---:|---:|---:|---:|---|
| **4 (std)** | 2,411 | 1.000 | **8** | **2.50 %** | [1.27 %, 4.85 %] |
| 8 | 2,563 | 1.063 | 5 | 1.56 % | [0.67 %, 3.61 %] |
| 16 | 2,653 | 1.100 | 3 | 0.94 % | [0.32 %, 2.72 %] |
| **32** | 2,708 | 1.123 | **1** | **0.31 %** | [0.06 %, 1.75 %] |
| 70 (rich) | 2,739 | 1.136 | **0** | **0.00 %** | [0.00 %, 1.19 %] |

* **Q1:** prevalence under the production catalog is **≈2.5 %** (lower CI 1.27 %),
  well above the 0.5 % warrant threshold. This is a **systematic ~1-in-40
  invalid-task rate**, not a one-off.
* **Q2:** the defect rate falls **monotonically** with dedupe budget. The smallest
  budget meeting "≤0.5 % defects and ≤1.25× size" is **P = 32** (0.31 %, 1.12×).
  P = 70 buys only a further 0.31 pp for +1.3 % more atoms.
* **Q3:** a generator-side truth-fit precheck removes the invalid tasks at **low
  marginal cost** (one membership test per task) with **no catalog growth and no
  ambiguity regression**.

## 4. Recommendation

| situation | recommended fix |
|---|---|
| You author the tasks (generator available) | **Truth-fit precheck** — exclude invalid tasks; document the ~2.5 % exclusion rate. Cheapest, no ambiguity cost. |
| You must solve arbitrary tasks (no precheck) | **P = 32 dedupe** — 0.31 % defects at 1.12× catalog size; better cost/benefit than P = 70. |
| You need defects ≈ 0 and accept size | P = 70 (0 observed, upper CI 1.19 %). |

The HO-25b "not a free win" verdict stands for P = 70; **P = 32 is the better
operating point** and is the concrete architectural recommendation.

## 5. Compute (honest)

Five catalog builds (each two self-extensions over the 10-op base, deduped on P
probes); 320 tasks × 5 catalogs × (`|cat|×19` visible/hidden matches +
`|C|×85` ground checks) ≈ **10⁸ atom-input evaluations**, single core, a few
minutes. All charged.

## 6. Honest limits

- Defect counts are small (0–8), so CIs are wide; P = 70's zero has upper CI
  1.19 % and is not proof of zero prevalence.
- The probe master list was informed by the HO-25 diagnosis; **prevalence** is
  measured on fresh seeds, but the probe *sizes* were not tuned on this set.
- One DSL family; internal evaluation; **external replication = 0**.
- This measures the construction defect, not solver capability.

## 7. Exact next objective — HO-25d

**Confirm the P = 32 operating point on end-to-end over-report.** Re-run the
HO-25b comparison (std vs P=32 vs P=70) on HO-26's fresh seeds with full witness
curves: require P=32 to remove the discovery-set defect with **0 fresh-seed
regressions** (P=70 had 1, +0.23 pp) at ≤1.13× size. Falsifier: P=32 still
regresses ≥1 fresh task — then the precheck (not dedupe) is the only clean fix.
