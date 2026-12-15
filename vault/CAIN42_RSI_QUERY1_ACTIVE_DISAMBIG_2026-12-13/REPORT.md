# RSI-QUERY-1 — active experiment design resolves underdetermined programs in ≤3 queries

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-QUERY-1-ACTIVE-DISAMBIGUATION` · **Prereg SHA-256:** `535e32c9f088d3d0…` (RFC-3161 frozen before test)
**Verdict:** **`PARTIAL`** — Q1 ✅ Q2 ❌ Q3 ✅ Q4 ❌ Q5 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

ABSTAIN-1 made the stack able to say "underdetermined". That is safe but passive. The next
question is the active one: when the version space is ambiguous, **can the system choose the
input whose label resolves it fastest**, rather than waiting for a random example?

This is a genuinely new capability for the program — designing its own discriminating
experiment — and it is the natural successor to abstention.

## 2. Mechanism

Same 104-program space (`IDENTITY` + `LEN_SCALE(T,k,red)`) and the same task construction as
ABSTAIN-1, with a larger query pool (3 random inputs per length) and a **held-out check set**
(4 disjoint inputs per length) used only to judge identification. `hidden_eval` is never read.

Arms:
- `NONE` — fit only; identified iff already behaviourally unique (ABSTAIN-1).
- `random` — query a uniformly random admissible input.
- `max_distinct` — query the input with the most distinct predicted behaviours.
- `split_entropy` — query the input minimising the largest behaviour class.
- `pairwise` — query the input separating the most behaviour-class pairs.

A query costs one label from the true function at a system-chosen input and is charged. The
loop stops when one behaviour class remains on the check set or the budget (5) is exhausted.

## 3. Result — 8 fresh drand seeds × 48 tasks = 384 tasks

Ambiguous tasks (n = 192), identification rate by budget:

| arm | b=1 | b=2 | b=3 | b=5 | mean queries (b5) | post-ID error |
|---|---:|---:|---:|---:|---:|---:|
| NONE | 0.000 | 0.000 | 0.000 | 0.000 | 0 | — |
| random | 0.083 | 0.167 | 0.234 | 0.333 | 4.23 | 0.000 |
| max_distinct | 0.000 | 0.526 | **1.000** | **1.000** | 2.47 | 0.000 |
| split_entropy | 0.000 | 0.526 | **1.000** | **1.000** | 2.47 | 0.000 |
| **pairwise** | 0.000 | 0.750 | **1.000** | **1.000** | **2.25** | **0.000** |

All tasks (n = 384), budget 5: `NONE` 0.354, `random` 0.555, active strategies **1.000**;
identifiable tasks go from 0.708 (`NONE`) to **1.000** with 0.35 mean queries.

- **Q1 ✅** `pairwise` identifies **1.000** of ambiguous tasks within 3 queries.
- **Q2 ❌** `pairwise` mean queries 2.25 vs `random` 4.23 = **0.532×**, just above the 0.50
  gate. The gate is the wrong comparison: `random`'s mean is truncated at the budget while it
  still fails to identify 67 % of tasks.
- **Q3 ✅** post-identification error **0.000** for every active strategy.
- **Q4 ❌** at budget 1, active strategies identify **0.000** vs random 0.083. This is a real
  effect, not noise: a maximally-splitting query leaves several classes, so it cannot isolate a
  single program in one step; random occasionally lands on an input where the true value
  happens to be unique.
- **Q5 ✅** pairwise mean ops 363.9 vs fit-only 339.8 = **1.07×**; queries are cheap.
- **Verdict: `PARTIAL`.**

## 4. Interpretation

1. **The capability is real.** Split-based querying takes identification from 0.234 (random,
   3 queries) to **1.000** — a 4.3× improvement — at 0.35–2.25 queries and no extra cost.
2. **Greedy splitting is the wrong objective for the first query.** Q4 fails for a principled
   reason: maximising the immediate split is not the same as minimising the expected depth to a
   singleton. A decision-tree/elimination criterion that maximises the probability of a
   singleton (`P(one class)`) would dominate the split heuristics in the 1–2 query regime. This
   is the exact next test.
3. **Abstention plus one-to-three queries is a complete, cheap protocol:** detect ambiguity,
   design a discriminating input, resolve, commit. Coverage on the full task set rises from
   0.354 (abstain) to 1.000 (abstain + active queries) with zero silent errors.
4. **The preregistered Q2/Q4 gates were badly chosen** (a truncated mean and a one-query
   regime where the greedy criterion cannot win). The verdict is reported as `PARTIAL` exactly
   as frozen; the Q1/Q3/Q5 endpoints are the ones the mechanism was designed for.

## 5. Honest limits

Constructed two-regime distribution; one 104-program space; the oracle label is the true
function (simulating an experiment interface, not a human); the query pool and check set are
random inputs, not adversarially chosen; 8 seeds; one host, one team; **0 external
replications**. The mechanism resolves *within the given hypothesis space*; it cannot discover
that the space itself is wrong.

## 6. What this changes

The architecture now has a closed loop: **fit → detect underdetermination → design the
discriminating experiment → identify → commit**. No prior V8 study had the *detect* step, and
none had the *design* step. For autonomous RSI this is the minimal scientific loop: knowing
what you do not know and what observation would settle it.

## 7. Gates

| gate | status |
|---|---|
| E. Superior selection | **PASS (bounded)** — 0 silent errors, coverage 0.354 → 1.000 with queries |
| G. Capability per compute | **PASS (bounded)** — 1.07× fit cost for full identification |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 8. Exact next objective

**Preregister an elimination-based query criterion** that maximises the probability of
reaching a singleton in one step, and test it against `pairwise` at budgets 1–3 on fresh seeds.
Primary endpoint: identification rate at budget 1 and 2. Prediction: the elimination criterion
beats 0.000/0.750 at budgets 1/2 while `pairwise` remains better at longer budgets. If it
does, the 1-query failure of QUERY-1 is explained and repaired; if not, the 1-query regime is
reported as unreachable.

## Evidence

`cain/meta_evo_v10/abstain_version_space.py` (`build_task_q`, `pick_query`, `active_identify`) ·
`run_query1.py` (prereg + run) · `QUERY1_PREREGISTRATION.json` / `.tsq` / `.tsr` ·
`QUERY1_RESULTS.json` (384 tasks × 5 arms × 4 budgets) · `verify_query1_offline.py` →
**QUERY1 VERIFIED**. Seal: RFC-6962 Merkle + internal Ed25519.
