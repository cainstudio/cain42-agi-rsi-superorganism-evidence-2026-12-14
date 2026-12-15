# RSI-HO-28 — INFORMATIVE-SUBSET CROSSING: ALL FOUR GATES PASS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-28-INFORMATIVE-CROSSING`
**Preregistration SHA-256:** `a5c0b78d728d987a…`
**RFC-3161 timestamp:** verified
**Verdict:** **`UNION_SPEED_SUPPORTED · COST_OK · SPECIFICITY_OK`**
**Integrity:** standalone verifier PASS (informative-set rule, crossings, arm stats, bootstrap CI, four gates, verdict, tamper)

---

## 1. What this cycle tested

HO-27 showed the per-task crossing endpoint is dominated by tasks already below
the 1 % threshold. Its post-hoc analysis suggested the surviving effect was
**union witness selection vs fixed-pool selection (~2×)**, not balanced vs
max-distinctness (8 %). HO-28 preregistered exactly that, on a **preregistered
informative subset**.

**Informative rule (frozen before contrast):** a task is informative iff the
FIXED arm's over-report at k=0 exceeds 1 %. This conditions on a pre-treatment
covariate (baseline error) — standard for a treatable-subset analysis, and
disclosed. Target ≥40 informative tasks; otherwise `NOT_EVALUABLE`.

100 fresh tasks (50 seeds × 2) → **42 informative**, so the study is evaluable.

## 2. Result on the informative subset

| arm | mean queries to ≤1 % | median | reached | cost |
|---|---:|---:|---:|---:|
| FIXED | **4.238** | 2.0 | 34 / 42 | 4,394 |
| UNION_RANDOM | 9.214 | 12.0 | 22 / 42 | 18,293 |
| UNION_MAXDIST | 2.881 | 2.0 | 40 / 42 | 18,293 |
| **UNION_BALANCED** | **2.214** | **2.0** | **41 / 42** | 18,293 |

* **D1 PASS** — balanced/fixed crossing ratio **0.522**, bootstrap CI
  **[0.398, 0.700]** (≤0.667 and upper CI <1.0).
* **D2 PASS** — reached rate 0.976 vs 0.810, a **+16.7 pp** gain (≥15 pp).
* **D3 PASS** — cost 18,293 ≤ 4.5 × 4,394 = 19,773 (the union space is
  intrinsically 4.2× the pool).
* **D4 PASS** — balanced 0.522 ≤ max-distinct 0.680, so the acquisition choice
  is not worse and is in fact better.

**Verdict: `UNION_SPEED_SUPPORTED · COST_OK · SPECIFICITY_OK`.**

## 3. What this establishes

On tasks that actually require repair, a labelled **union witness** policy cuts
the number of oracle queries needed to certify a program to ≤1 % residual error
by **1.9×** (4.24 → 2.21), and certifies **97.6 %** of such tasks versus 81.0 %
for fixed-pool selection. Random union probes are *worse than fixed-pool*
selection (9.21 queries), so the gain is specifically from
**disagreement-directed witness selection over a broader input space**, not from
probing more.

The balanced acquisition is also measurably better than max-distinctness on this
larger sample (0.522 vs 0.680), resolving the HO-27 ambiguity in its favour.

## 4. Thread summary — the evaluator repair line

| Study | Claim | Outcome |
|---|---|---|
| HO-21 | hidden split over-reports by 16.7 pp | negative for the programme's certification |
| HO-22 | witness search reduces it 11× | frozen gate missed (bad gate) |
| HO-23 | fixed pool plateaus at 3 % | negative, mechanism found |
| HO-24 | a new single space does not help | negative + separability addendum |
| HO-25 | union + max-distinct plateaus at 2.1 % | negative, acquisition identified |
| HO-26 | balanced meets ≤1 % at k≈5 | frozen gap gate missed; substance present |
| HO-27 | crossing endpoint; effect ~2× vs fixed, 8 % balanced-vs-maxdist | mixed; phrasing corrected |
| **HO-28** | **preregistered informative subset** | **all gates PASS, 1.9× fewer queries** |

The thread now has a confirmed, mechanism-backed repair:
**balanced disagreement witnesses over `pool ∪ short`**, at a 4.2× evaluation cost
for a ~1.9× query reduction.

## 5. Honest limits

* One DSL family; tasks are self-constructed by the same programme.
* The union costs 4.2× the fixed pool in candidate evaluations; it is a
  query-efficiency win, not a total-compute win.
* Two of 100 tasks (1 of 42 informative) remain uncertified at k≤12.
* Selection on baseline error means the effect is stated *for treatable tasks*,
  not for all tasks.
* External replication: **0**.

## 6. Exact next objective — HO-29

**Calibrated evaluation inside the search loop.** The repair has only been
measured as an evaluator; it has never been used to *produce* solves. HO-29 will
run the actual budgeted search with the repaired evaluator, so that a rejected
look-alike causes the search to continue, and measure end-to-end:

1. **calibration**: reported minus true solve rate, target |Δ| ≤ 1 pp
   (HO-21 measured 16.7 pp with the old evaluator);
2. **true capability**: true solve rate must be ≥ the old evaluator's true rate
   (a rejected false positive should free the budget for a correct program);
3. **cost**: total evaluations ≤ 5× the old evaluator.

Prediction: calibration reaches ≤1 pp and true solve rises, because continuing
past a false acceptance is strictly better than stopping on it.

## 7. Evidence index

* `RSI_HO28_PREREGISTRATION.json` / `.tsr`
* `RSI_HO28_RESULTS.json` — 400 task × arm rows with full per-k curves
* `verify_ho28_offline.py`
* `cain/ho10_power/phase_ho28_informative_crossing.py`
