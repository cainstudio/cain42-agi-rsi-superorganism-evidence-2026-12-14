# RSI-BUDGET-1 — a version-space budget rule prevents the fixed-budget collapse, but `log2(C0)` is not always sufficient

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BUDGET-1-ADAPTIVE` · **Prereg SHA-256:** `e334a6bf74dde870…` (RFC-3161 frozen before test)
**Verdict:** **`PARTIAL`** — A1 ✅ A2 ✅ A3 ✅ A4 ✅ **A5 ❌**
**External replications: 0 · Model calls: 0**

## 1. Why this study

QUERY-3 showed that the number of designed queries needed to identify an underdetermined
program grows with the hypothesis space, so a **fixed** query budget must eventually fail.
This study preregistered the natural rule and tested it on three nested spaces spanning a
**50× range** of candidate count:

> `B = ceil(log2 C0)`, where `C0` is the number of behaviour classes on the unlabelled check
> set *before any query* — an observable quantity.

## 2. Result — 8 fresh drand seeds × 288 tasks/space = 6,912 tasks

| space | programs | C0 median / max | adaptive ident | fixed b=1 | fixed b=2 | fixed b=3 | mean needed | mean planned |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| S1 | 28 | 5 / 8 | 0.9983 | 0.8724 | 0.9957 | **1.0000** | 1.13 | 2.49 |
| S2 | 444 | 73 / 106 | **0.9991** | 0.0000 | 0.0000 | 0.8459 | 3.18 | 6.43 |
| S3 | 1,412 | 241 / 375 | **0.9996** | 0.0000 | 0.0122 | 0.8472 | 3.17 | 7.80 |

Post-identification error **0.000** in every space. Charged: **6,912 tasks, 11,370,200
primitive applications**.

- **A1 ✅** adaptive identification ≥ 0.95 in every space (0.9983 / 0.9991 / 0.9996).
- **A2 ✅** fixed b=2 collapses at scale: **0.000** (S2) and **0.012** (S3).
- **A3 ✅** the planned budget covers the queries actually needed in **0.9983 / 0.9991 / 1.000**
  of tasks — above the 0.99 gate.
- **A4 ✅** post-identification error 0.000.
- **A5 ❌** in S1 the adaptive rule is 0.0017 *below* fixed b=3 (0.9983 vs 1.0000): the
  `ceil(log2 C0)` ceiling is not always deep enough.
- **Verdict: `PARTIAL`** (exactly as frozen; no threshold was moved).

## 3. Interpretation

1. **Fixed budgets do not fail gracefully.** At 444 programs, a 2-query budget identifies
   **nothing**; at 1,412 programs it identifies 1.2 %. The adaptive rule is not a refinement —
   it is the difference between working and not working once the space grows.
2. **`log2(C0)` is a *near*-ceiling, not a theorem.** The greedy elimination tree can be
   deeper than `log2(C0)` when splits are unbalanced, which happened in 0.17 % of the smallest
   space. A one-query margin (`ceil(log2 C0) + 1`) would make it safe; that margin is the
   obvious correction, but it was not the frozen rule and is reported as the next test.
3. **The ceiling is loose.** Actual queries are 1.13 / 3.18 / 3.17 against planned
   2.49 / 6.43 / 7.80 — roughly **2–2.5× slack**. Each label is far more informative than the
   worst-case binary split, so the effective query complexity is **sub-logarithmic** in `C0`.
   The rule is safe but over-provisioned; the loop's early exit is what keeps the real cost low.
4. **`C0` is the right observable.** It can be computed from the consistent set and unlabelled
   probes alone, before spending any label, and it separates the regimes cleanly
   (5 → 73 → 241 classes).

## 4. Honest limits

Synthetic nested spaces; one criterion (elimination) and one task construction; 8 seeds;
identification on a random check set; `hidden_eval` never read; one host, one team;
**0 external replications**. The spaces stop at 1,412 programs; beyond that the rule is
extrapolated. The 0.17 % S1 truncation is a real rule failure, not noise, but it is rare and
the fix is untested here.

## 5. What this changes

The reliability layer no longer uses a constant query budget. It now has a **computed ceiling**
that prevents the fixed-budget collapse across a 50× space range, with a measured slack factor
(≈2–2.5×) and one known edge case. This is the deployable form of QUERY-3's scaling law.

## 6. Gates

| gate | status |
|---|---|
| E. Superior selection | **PASS (bounded)** — adaptive 0.999 vs fixed-2 0.000/0.012 at scale |
| G. Capability per compute | **PASS/PARTIAL** — safe ceiling, but 2–2.5× loose in queries |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 7. Exact next objective

**Replace the loose ceiling with an expected-depth estimator, and add the one-query margin.**
Preregister: (a) `B = ceil(log2 C0) + 1` must cover 100 % of tasks in S1–S3; (b) a myopic
expected-depth estimate `E[T] = 1 + Σ_part p_part · E[T | part]` computed over behaviour
classes predicts the actual queries with mean absolute error ≤ 1.0; (c) an adaptive stop that
halts when the expected remaining classes ≤ 1 reduces mean queries below the ceiling without
losing identification. Endpoint: identification ≥ 0.99 at ≤ 0.7× the current planned budget on
all three spaces.

## Evidence

`cain/meta_evo_v10/adaptive_budget.py` · `run_budget1.py` (prereg + run) ·
`BUDGET1_PREREGISTRATION.json` / `.tsq` / `.tsr` · `BUDGET1_RESULTS.json` (6,912 rows) ·
`verify_budget1_offline.py` → **all 8 seeds recomputed exactly** (`SEED <s> OK` × 8) and
`--consistency` confirms the published aggregate is the mean of the per-seed summaries.
Seal: RFC-6962 Merkle + internal Ed25519.
