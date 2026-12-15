# RSI-INV-3 — active boundary identification closes the parameter-ambiguity gap

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Study:** `RSI-INV-3-ACTIVE-ID` · **Prereg SHA-256:** `a2c3a3cc…` (RFC-3161 frozen before confirmation)
**Verdict:** **`ACTIVE_IDENTIFIABILITY_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ (H5 vacuous)
**External replications:** 0 · **Model calls:** 0

## 1. Why this study

INV-2 and INV-2-GENERALIZE established a genuine length-gated scaling primitive, but its
residual failures were **parameter-identifiability** failures: when the visible inputs
contain no length separating `T` from `T−1`, the passive fit picks the first consistent `T`
and hidden boundary inputs expose the error (3/384 in the generalization study, all `T=7`
cases where `T=6` was chosen). This study asks whether a few **active membership queries at
boundary lengths** can resolve what passive fitting cannot.

## 2. Design

Family `LEN_SCALE(T,k,reducer)`. Visible lengths are deliberately gapped around the true
threshold: `{3,4,5,6,10,11,12,20,21,22}`; hidden inputs include the boundary bands
`{7,8,9,13..19}`. Candidate grid: `T ∈ 6..19`, `k ∈ {±4,±5}`.

| arm | rule |
|---|---|
| PASSIVE | first exact fit on train+adv+test (smallest `T`), the INV-2 rule |
| ACTIVE | version-space pruning: find a probe length where surviving candidates disagree, query its true label, prune, repeat (≤6) |
| ACTIVE_R | same number of queries at random lengths |
| ORACLE | true `(T,k)` |
| ABLATE | no primitive |

Queries are oracle labels on fresh training-distribution inputs; `hidden_eval` is never
queried. One label is charged per query; `hidden_eval` is used only for scoring.

## 3. Result (12 fresh seeds × 4 thresholds × 2 reducers = 96 tasks)

| arm | hidden solve | mean queries |
|---|---:|---:|
| **PASSIVE** | **0.2604** | 0 |
| **ACTIVE** | **1.0000** | **2.15** |
| ACTIVE_R (random queries) | 0.3542 | 2.15 |
| ORACLE (true params) | 1.0000 | 0 |
| ABLATE | 0.0000 | 0 |

Per-threshold passive → active: `T=7` 1.00→1.00 (1.04 queries), `T=9` 0.00→1.00 (2.79),
`T=14` 0.04→1.00 (0.96), `T=18` 0.00→1.00 (3.79).

* **H1 ✅** on ambiguous tasks ACTIVE > PASSIVE: **71/0, p = 4.2e-22**.
* **H2 ✅** ACTIVE 1.000 ≥ 0.95.
* **H3 ✅** ACTIVE > ACTIVE_R: **12/12 seeds, p < 0.05** (0.354 for random probes).
* **H4 ✅** mean 2.15 queries ≤ 3.
* **H5 (vacuous)** all 96 tasks are ambiguous by construction (`n_unambiguous = 0`); the
  no-regression clause is not tested.
* False positives: **0**. **Verdict: `ACTIVE_IDENTIFIABILITY_SUPPORTED`.**

## 4. What this establishes

1. **Passive fitting is data-limited, not logic-limited.** When the checks do not straddle
   the threshold, no passive rule can identify it; this is the exact INV-2 failure mode.
2. **Active boundary queries close the gap.** Two to three labels per task recover the true
   threshold; hidden solve goes from 0.260 to 1.000.
3. **The choice of probe matters.** Random queries with the same budget reach only 0.354;
   boundary-disagreement probes reach 1.000.
4. **The hidden set is untouched.** All queries are training-distribution labels; the
   protected evaluation remains independent.

## 5. What this does not show

* All tasks are ambiguous by construction, so **H5 is vacuous**; no unambiguous regression
  control was run. This is a design gap, stated plainly.
* The queries are oracle labels; the study does not model label cost beyond one op each.
  The active rule is standard version-space pruning, applied here to primitive parameter
  identification, not a new learning algorithm.
* Constructed family (`sum`, `max_prefix_zero`); one host, one team;
  **external replications: 0**. No AGI/RSI/Level-E claim.

## 6. Next objective

Three falsifiable steps: (a) apply ACTIVE to the **natural** INV-2 failure cases
(`T=7, max_prefix_zero`) rather than the constructed gap; (b) add an unambiguous task subset
to test H5 for real; (c) integrate active queries into the invention loop under a **label
budget**, and compare against passive fitting at equal total cost. (c) is the step from
"active identification" to "label-efficient autonomous invention".

## Evidence

`INV3_DEV.json` (dev: passive wrong, active correct, 1–4 queries) ·
`INV3_PREREGISTRATION.json/.tsq/.tsr` (frozen before confirmation) · `INV3_RESULTS.json`
(96 raw rows) · `verify_inv3_offline.py` (zero CAIN imports; recomputes all means, H1/H3
sign tests, queries, flags and verdict; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/inv3_active_id.py`.
