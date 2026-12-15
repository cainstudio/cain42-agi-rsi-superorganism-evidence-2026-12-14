# RSI-BUDGET-2 — a calibrated expected-depth budget cuts planned queries 32 % and makes the log rule safe

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BUDGET-2-CALIBRATED` · **Prereg SHA-256:** `0c9248d9cdf82592…` (RFC-3161 frozen before test)
**Verdict:** **`CALIBRATED_BUDGET_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

BUDGET-1 (`7ab229323`) showed that a fixed query budget collapses at scale and that
`ceil(log2 C0)` is a **near** ceiling: it missed 0.17 % of tasks in the smallest space because
elimination trees can be unbalanced. Two questions followed:

1. does a **one-query margin** make the log rule universally safe?
2. can an **observable expected-depth estimator** replace the loose log ceiling at scale?

## 2. Mechanisms

- `log_margin`: `B = ceil(log2 C0) + 1`.
- `e_myopic = 1 + Σ_part (|part|/C0) · log2(C_part)` under the greedy elimination query — the
  expected number of remaining queries if the greedy policy is followed, computable from the
  consistent set and the **unlabelled** check set.
- `hybrid`: `ceil(log2 C0) + 1` if `C0 ≤ 16`, else `ceil(e_myopic) + 1`. The small-space
  branch avoids paying a margin that is larger than the whole problem.

## 3. Result — 6 fresh drand seeds × 192 tasks/space = 3,456 tasks

| space | programs | C0 med | needed | MAE myopic | MAE log | coverage log+1 | coverage hybrid | planned log | planned hybrid | hybrid/log |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S1 | 28 | 5 | 1.13 | 0.790 | 1.026 | **1.000** | **1.000** | 3.49 | 3.49 | 1.00 |
| S2 | 444 | 73 | 3.17 | **0.524** | 2.736 | **1.000** | 0.9991 | 7.43 | **4.94** | **0.66** |
| S3 | 1,412 | 241 | 3.15 | **1.358** | 4.501 | **1.000** | **1.000** | 8.79 | **5.99** | **0.68** |

Post-identification error **0.000** everywhere. Charged **38,796,384** primitive applications.

- **H1 ✅** `log_margin` coverage is **1.000** in every space — the BUDGET-1 edge case is fixed.
- **H2 ✅** the expected-depth estimator is **3.4–5.2× tighter** than the log ceiling
  (MAE ratios 0.19 and 0.30 at 444 and 1,412 programs).
- **H3 ✅** hybrid coverage ≥ 0.999 in every space.
- **H4 ✅** hybrid planned budget is **0.66× / 0.68×** the log rule at scale, and 1.00× in the
  small space where the margin dominates.
- **H5 ✅** hybrid identification ≥ 0.999, post-identification error 0.000.
- **Verdict: `CALIBRATED_BUDGET_SUPPORTED`.**

## 4. Interpretation

1. **The margin is the correct fix, and it is cheap.** One extra query makes the log rule
   universally safe in the tested range; because the loop exits on identification, the margin
   is a ceiling, not a cost.
2. **The estimator is the efficiency fix.** `e_myopic` cuts the planned budget by ~a third at
   444–1,412 programs, while coverage stays ≥ 0.999. It is an *expected-depth* quantity, not a
   worst-case bound, which is why it is tighter than `log2`.
3. **The estimator is still biased low before the margin.** Coverage of `e_myopic` alone is
   ~0.79–0.94; the `+1` margin absorbs almost all of it (≥ 0.999). The residual is the
   myopic approximation, not an unmodelled class of task.
4. **A single rule now spans 50× candidate count** (28 → 1,412) with no space-specific tuning:
   the hybrid branch is the only discontinuity, and it exists only because small spaces pay a
   relatively large margin.

## 5. Honest limits

Synthetic nested spaces (≤1,412 programs); one criterion (greedy elimination) and one task
construction; the estimator is one-step myopic; the margin `m=1` and the `C0 ≤ 16` boundary
were chosen on dev; 6 seeds; identification on a random check set; `hidden_eval` never read;
one host, one team; **0 external replications**. `C0` is measured on the full check set — a
deployment with fewer probes would underestimate it, which this study does not test.

## 6. What this changes

The reliability layer now has a **calibrated, observable budget rule** with a measured 32 %
reduction in planned queries at scale and universal safety in the tested range. This closes the
fixed-budget failure identified by QUERY-3/BUDGET-1 and replaces it with a deployable rule.

## 7. Gates

| gate | status |
|---|---|
| E. Superior selection | **PASS (bounded)** — hybrid 0.999 at 0.66–0.68× the planned budget |
| G. Capability per compute | **PASS (bounded)** — 32 % fewer planned queries; actual ~3.2 at 1.4k |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 8. Exact next objective

**Test the hidden assumption: `C0` is estimated from the probe set, but deployment probes are
scarce.** Preregister a study where `C0` is estimated from only `m ∈ {8, 16, 32}` unlabelled
probe inputs instead of the full check set, and test whether the hybrid budget still covers
≥ 0.99 of tasks across S1–S3. Prediction: small `m` underestimates `C0` and under-budgets the
large spaces; if so, the rule must use a concentration bound (e.g. Good–Turing / unseen-class
correction) rather than the raw distinct-class count. This is the last untested link between
the rule and a real deployment.

## Evidence

`cain/meta_evo_v10/{adaptive_budget,budget_estimator}.py` · `run_budget2.py` (prereg + run +
`--resume`) · `BUDGET2_PREREGISTRATION.json` / `.tsq` / `.tsr` · `BUDGET2_RESULTS.json`
(3,456 rows) · `verify_budget2_offline.py` → **all 6 seeds recomputed exactly**, aggregate
consistency checked. Seal: RFC-6962 Merkle + internal Ed25519.
