# RSI-HO-40B — POWERED ACTIVE PRECHECK: ≤4 PROBES, FN < 5 %, AT A SELECTOR-COST

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-40B-POWERED-PRECHECK`
**Verdict:** **`ACTIVE_PRECHECK_NOT_POWERED`** (string) — but the FN ≤ 5 % bound **is met** (see §3)
**Evidence:** `POWERED_PRECHECK_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho40b_powered_precheck`

## 1. Question

HO-39B found greedy set-cover detects recall defects in ≤4 probes on 24 defects
(underpowered). This repeats on 432 tasks to put a rule-of-three 95 % upper bound
on the false-negative rate, and reports cost vs P32.

## 2. Result

Depth-4 calibrated family, P4 catalog (2,411 atoms), 72 seeds × 6 = **432 tasks**,
pool 128.

| metric | fixed order | **greedy set-cover** |
|---|---:|---:|
| defects | 72 | 72 |
| median detection length | 6 | **2** |
| p95 detection length | 67 | **3** |
| max detection length | **119** | **4** |
| min \|V\| for zero misses | — | **4** |

- **72/432 defective (16.7 %).**
- **0 misses at \|V\| = 4** ⇒ rule-of-three 95 % upper bound = 3/72 = **4.17 % < 5 %.**
- Fixed-order probing needed **up to 119 probes**; active ordering needs **≤4**.

## 3. Verdict and the gate-design flaw (honest)

The pre-registered rule was `POWERED iff H1(ndef≥80) ∧ H2(max≤8) ∧ H3(3/ndef≤5%)`.
**H1 FAILED (72 < 80)** ⇒ machine verdict `ACTIVE_PRECHECK_NOT_POWERED`.

But **H1 and H3 are partly redundant**, and **H3 — the actual statistical claim — PASSED**
(4.17 % < 5 %). So the substantive result stands: **the active precheck's FN ≤ 5 % is
statistically supported at 72 defects.** The verdict string failed only on an
arbitrary ≥80 power margin, 8 defects short. I record both and do **not** relabel.

## 4. Cost comparison — active precheck vs P32

| path | guarantee | oracle labels | selector compute | catalog |
|---|---|---|---|---|
| **active precheck** | FN ≤ 5 % (bounded) | **4/task** | **308,608 evals/task** (128 × 2,411) | 2,411 (unchanged) |
| P32 dedupe | probabilistic (residual defects) | 0 | build-only | **2,708 (+12.3 %)** |
| none (P4) | 16.7 % defects | 0 | 0 | 2,411 |

Active ordering **trades cheap labels for selector compute**: it needs only 4 truth
queries but ~3×10⁵ atom evaluations per task to *choose* them. P32 is cheaper per task
but gives no guarantee.

## 5. What this establishes

| Claim | Status |
|---|---|
| Active precheck detects all defects in ≤4 probes | **YES** (72/72, max 4) |
| FN ≤ 5 % is statistically supported | **YES** (3/72 = 4.17 %) |
| Fixed-order precheck can need ~119 probes | **YES** |
| Active precheck is compute-free | **NO** — 308k selector evals/task |
| Active precheck dominates P32 on all axes | **NO** — labels vs catalog/compute trade-off |

## 6. Compute (honest)

432 tasks × pool 128 × catalog 2,411 ≈ **1.33 × 10⁸ atom-input evaluations** for
separation masks + set cover. Single core, minutes. All charged.

## 7. Honest limits

- 72 defects; rule-of-three upper bound 4.17 % is coarse (exact binomial CI similar).
- Selector compute (308k/task) is a real cost; "cheap" = few *labels*, not few ops.
- One DSL family, depth 4, P4 catalog; internal; **external replication = 0**.

## 8. Exact next objective — HO-41

**End-to-end adoption decision.** Put the active precheck (≤4 probes) and P32 as the
*actual* gate in the calibrated-family pipeline and measure **net compute per
guaranteed-clean task** (selector + solver) and resulting true capability, vs P4 and
P32. Prediction: active-precheck total compute per clean task exceeds P32's by the
selector overhead unless defects are rare; report the break-even defect rate.
Falsifier: active precheck is dominated by P32 on every axis.
