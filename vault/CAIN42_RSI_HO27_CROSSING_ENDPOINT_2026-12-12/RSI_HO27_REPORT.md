# RSI-HO-27 — CROSSING ENDPOINT: THE ACQUISITION EFFECT IS REAL BUT SMALL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-27-CROSSING-ENDPOINT`
**Preregistration SHA-256:** `fe3d8a63b5b248a8…`
**RFC-3161 timestamp:** verified
**Verdict:** **`CROSSING_NOT_SUPPORTED · COST_OK`**
**Integrity:** standalone verifier PASS (crossings, curves, summaries, ratio + bootstrap CI, flags, verdict, tamper)

---

## 1. Why this study

HO-22 and HO-26 used a fixed-k difference against a control that also improves
with more queries — a structurally biased endpoint. HO-27 retired it and
preregistered the correct one: **queries to reach ≤1 % over-report** per task,
censored at 12, compared with a paired cluster bootstrap.

## 2. Frozen result

| arm | median crossing | mean (censored) | reached ≤1 % | evals |
|---|---:|---:|---:|---:|
| FIXED | 0 | 3.042 | 0.812 | 4,781 |
| UNION_RANDOM | 0 | 4.188 | 0.771 | 19,903 |
| UNION_MAXDIST | 0 | 1.604 | 0.958 | 19,903 |
| **UNION_BALANCED** | 0 | **1.479** | **0.958** | 19,903 |

* **C1 PASS** (median 0 ≤ 5) — but the median is **0 for every arm**, because
  28 of 48 tasks are already below the 1 % threshold at k=0. The endpoint is
  uninformative on this distribution.
* **C2 FAIL** — balanced / max-distinct ratio = **0.922**, bootstrap CI
  [0.775, 1.053]; required ≤0.667 with upper CI <1.0.
* **C3 PASS** — 19,903 ≤ 4.5 × 4,781.
* **Verdict: `CROSSING_NOT_SUPPORTED · COST_OK`.**

## 3. Post-hoc conditional analysis — the informative subset

*(Labelled exploratory; reproducible via `conditional_crossing_analysis.py`.)*

Restricting to the **20 tasks whose initial over-report exceeds 1 %**:

| arm | mean crossing | median | reached ≤1 % |
|---|---:|---:|---:|
| FIXED | **7.30** | 5.5 | 11 / 20 |
| UNION_RANDOM | 10.05 | 13 (censored) | 9 / 20 |
| UNION_MAXDIST | 3.85 | 2.5 | 18 / 20 |
| **UNION_BALANCED** | **3.55** | **2.0** | **18 / 20** |

Ratios: balanced/fixed **0.486**, max-distinct/fixed 0.527, balanced/max-distinct **0.922**.

So, on the tasks that actually need repair:
* **union witness selection is ~2× faster than fixed-pool selection**
  (3.55 vs 7.30 queries) and reaches the threshold on 18/20 versus 11/20;
* **balanced acquisition is only 8 % faster than max-distinctness** — not the
  2× that the HO-25 pilot suggested.

## 4. Correction to HO-26

HO-26 reported that balanced reached the ≤1 % target "at k=4 — half the queries
of max-distinctness (k=8)". That statement was based on where the **aggregate
curve** crossed the threshold in that particular sample. The per-task conditional
estimate here is **8 % faster, not 2×**. The HO-26 verdict was already negative,
and this correction removes the over-strong phrasing from its interpretation.

The acquisition-function hypothesis (HO-25 → HO-26) is therefore **partially
supported**: the correct criterion is better, but the margin is small and the
dominant effect is **union space + any disagreement-based selection vs fixed-pool
uniform selection** (~2×).

## 5. Honest limits

* The 1 % threshold makes 58 % of tasks trivially satisfied at k=0; a threshold
  set below the initial error of every task would be more informative, or
  crossing should be computed only on informative tasks **by design**.
* The conditional analysis is post-hoc; HO-28 must preregister it.
* One DSL family; 48 tasks; censoring at 12.
* External replication: **0**.

## 6. Exact next objective — HO-28

**Informative-subset crossing, preregistered.** Select tasks with initial
over-report > 1 % *before* analysis (by the fixed-pool baseline), then compare
union-directed vs fixed-pool selection on queries-to-≤1 %, with a paired
bootstrap and a target of ≥1.5× fewer queries.

Acceptance: union (either acquisition) reaches the threshold in ≥1.5× fewer
queries than fixed with CI excluding 1.0, on ≥40 informative tasks. This tests
the one effect that survived at size (~2×) instead of the one that did not
(balanced vs max-distinct, 8 %).

## 7. Evidence index

* `RSI_HO27_PREREGISTRATION.json` / `.tsr`
* `RSI_HO27_RESULTS.json` — 624 task × arm rows with full per-k curves
* `RSI_HO27_ADDENDUM_CONDITIONAL.json` + `conditional_crossing_analysis.py`
* `verify_ho27_offline.py`
* `cain/ho10_power/phase_ho27_crossing_endpoint.py`
