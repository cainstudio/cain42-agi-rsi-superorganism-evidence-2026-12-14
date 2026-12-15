# RSI-QUERY-2 — elimination-designed queries identify an underdetermined program in one step

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-QUERY-2-ELIMINATION-DESIGN` · **Prereg SHA-256:** `2196cd8d99c17a31…` (RFC-3161 frozen before test)
**Verdict:** **`ELIMINATION_QUERY_SUPPORTED`** — E1 ✅ E2 ✅ E3 ✅ E4 ✅ E5 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

QUERY-1 (`2c115f2cf`) showed the stack can resolve underdetermination in ≤3 queries, but
**0 % within one query**: maximising the immediate split leaves several behaviour classes.
That is a design flaw, not a limitation of active learning. This study preregisters the
endpoint-aligned criterion — choose the input that maximises the probability of leaving a
**single behaviour class** — and tests it head-to-head with the split heuristics.

## 2. Mechanism

Same 104-program space (`IDENTITY` + `LEN_SCALE(T,k,red)`), the same tasks, the same held-out
check set (4 disjoint inputs per length) for judging identification, and `hidden_eval` never
read.

For each admissible input `x`, partition the consistent set by predicted value:

- `elim` scores `Σ_part (|part|/|V|) · 1{one behaviour class remains in part}` and queries the
  argmax. It is the exact expected probability of a one-step identification under a uniform
  posterior over programs.
- `min_classes` minimises `Σ_part (|part|/|V|) · (#classes in part)`.

Controls: `random`, `max_distinct`, `pairwise` (the QUERY-1 winner).

## 3. Result — 8 fresh drand seeds × 48 tasks = 384 tasks

Ambiguous tasks (n = 192), identification rate by budget:

| arm | b=1 | b=2 | b=3 | b=5 | mean queries (b5) |
|---|---:|---:|---:|---:|---:|
| random | 0.073 | 0.146 | 0.203 | 0.318 | 4.29 |
| max_distinct | 0.000 | 0.526 | 1.000 | 1.000 | 2.47 |
| pairwise (QUERY-1) | 0.000 | 0.750 | 1.000 | 1.000 | 2.25 |
| **elim** | **0.615** | **0.948** | 0.995 | **1.000** | **1.44** |
| min_classes | 0.000 | 0.818 | 1.000 | 1.000 | 2.18 |

Full task set, budget 2: `random` 0.458, `pairwise` 0.875, **`elim` 0.971**.

- **E1 ✅** `elim` identifies **0.615** in one query vs `pairwise` 0.000 (+0.615, far above
  the +0.20 gate).
- **E2 ✅** at budget 2, `elim` 0.948 ≥ `pairwise` 0.750.
- **E3 ✅** post-identification error **0.000** for every strategy.
- **E4 ✅** one `elim` query (0.615) beats three random queries (0.203).
- **E5 ✅** full task set at budget 2: **0.971 ≥ 0.95**.
- **Verdict: `ELIMINATION_QUERY_SUPPORTED`.**

Charged: **48,600** primitive applications (elim arm). `elim` is not only more accurate at
short budgets, it is **36 % cheaper in queries** than `pairwise` at budget 5 (1.44 vs 2.25).

## 4. Interpretation

1. **The objective matters more than the search.** The same hypothesis space, the same
   admissible inputs, and the same cost: choosing queries to maximise the probability of
   *finishing* rather than the amount of *splitting* turns a 1-query identification rate from
   0.000 into 0.615 and reduces mean queries by 36 %. QUERY-1's one-query failure was a
   criterion error, now explained and repaired.
2. **One well-designed experiment beats three random ones** (E4). That is the practical value
   of experiment design: each label is expensive, so the first question should be chosen to
   settle the matter.
3. **The closed loop is now cheap and complete:** detect underdetermination (ABSTAIN-1) →
   choose the eliminating input (QUERY-2) → identify within 1.44 queries on average → commit
   with zero silent errors.
4. **`min_classes` is a worse proxy than `elim`**, despite being the obvious information-
   theoretic surrogate: minimising expected classes is not the same as maximising the chance
   of being done. The endpoint-aligned score wins.

## 5. Honest limits

Constructed two-regime distribution; one 104-program space; the label comes from the true
function (an experiment interface, not a human); the query pool is random inputs, not
adversarially chosen; 8 seeds; one host, one team; **0 external replications**. The criterion
is optimal only under a uniform posterior over the current version space and only for
single-step lookahead; a two-step lookahead could do better, and the mechanism cannot discover
that the hypothesis space itself is wrong.

## 6. What this changes

The experiment-design primitive is now *criterion-correct*: `elim` is a reusable, cheap
decision rule (“pick the input most likely to finish the job”) that applies to any finite
version space, not just this DSL. Combined with ABSTAIN-1, the architecture can distinguish
“solved”, “unknown” and “ask this” — the three states a trustworthy autonomous scientist needs.

## 7. Gates

| gate | status |
|---|---|
| E. Superior selection | **PASS (bounded)** — 0 silent errors; 1.44 queries mean |
| G. Capability per compute | **PASS (bounded)** — 48.6k ops, 36 % fewer queries than split design |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 8. Exact next objective

**Test the design loop outside its own hypothesis space.** Take a *different* finite hypothesis
space (e.g. the PRIM-6 grammar table's 24 policies) and apply `elim` to choose which policy to
evaluate next. If `elim` there also beats the available information heuristics, the primitive
generalises beyond this DSL; if not, it is specific to the LEN_SCALE space and that bound must
be reported.

## Evidence

`cain/meta_evo_v10/query2_elimination.py` · `run_query2.py` (prereg + run) ·
`QUERY2_PREREGISTRATION.json` / `.tsq` / `.tsr` · `QUERY2_RESULTS.json` (384 tasks × 5 arms
× 4 budgets) · `verify_query2_offline.py` → **QUERY2 VERIFIED**.
Seal: RFC-6962 Merkle + internal Ed25519.
