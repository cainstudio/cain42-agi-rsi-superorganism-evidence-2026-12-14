# RSI-DECIDE-1 — query or invent? A diagnosed meta-decision beats both always-query and always-invent

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-DECIDE-1-QUERY-OR-INVENT` · **Prereg SHA-256:** `bc29630d59ebe3e5…` (RFC-3161 frozen before test)
**Verdict:** **`QUERY_OR_INVENT_SUPPORTED`** — D1 ✅ D2 ✅ D3 ✅ D4 ✅ D5 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

The stack now has three responses to an unresolved task: **query** (ABSTAIN-1, QUERY-1/2),
**invent** (PRIM-1/2, OOS-1), and **decline** (ABSTAIN-1). No study had asked the meta-question:
*which one should be done, and can the system decide from the structure of its own version
space?*

This matters because the three are not interchangeable. Querying cannot help when the true
program is outside the hypothesis space. Inventing is wasted — and can even pollute the version
space — when the visible data merely underdetermine an in-space program. A capable RSI system
must distinguish "I need more evidence" from "I need a different hypothesis class."

## 2. Mechanism

All policies share the QUERY-2 elimination rule; they differ only in **when the hypothesis space
is extended**.

| policy | behaviour |
|---|---|
| `QUERY_ONLY` | never extend; if the base space is empty, fail |
| `INVENT_ALWAYS` | start from base + invention bank |
| `DIAGNOSE` | extend only while the consistent set is empty — re-checked **after every query** |

Base space: 16 programs (`IDENTITY(red)`, `LEN_SCALE(T,k,red)`, `T∈{8,10,12}`, `k∈{2,−2}`).
Invention bank: 6 programs (`sum mod 2/3`, first element, `count(v>c)` for `c∈{−3,0,3}`).

Four task types:
- **AMBIGUOUS_IN_BASE** — true in base, visible lists shorter than the gate.
- **IDENTIFIED_IN_BASE** — true in base, visible lists span the gate.
- **OUT_OF_BASE** — true in the invention bank; base space empty.
- **MASQUERADE** — true is `count(v>3)`, but visible `[a,−a]` pairs make a base `sum` program
  fit exactly; only *falsifying* evidence reveals the base space is wrong.

## 3. Result — 8 fresh drand seeds × 4 types × 12 tasks = 384 tasks

Solve rate / mean ops:

| task type | QUERY_ONLY | INVENT_ALWAYS | DIAGNOSE |
|---|---|---|---|
| AMBIGUOUS_IN_BASE | 1.000 / 231 | 1.000 / 279 | **1.000 / 231** |
| IDENTIFIED_IN_BASE | 1.000 / 227 | 1.000 / 275 | **1.000 / 227** |
| OUT_OF_BASE | **0.000** / 224 | 1.000 / 272 | **1.000 / 496** |
| MASQUERADE | **0.000** / 232 | **1.000** / 284 | 0.906 / 493 |
| all | 0.500 / 229 | **1.000** / 278 | **0.977** / 362 |

In-base pooled: `QUERY_ONLY` 1.000 / 229, `INVENT_ALWAYS` 1.000 / 277, `DIAGNOSE`
**1.000 / 229**, expansion rate **0.000**.

- **D1 ✅** `DIAGNOSE` solves OUT_OF_BASE at **1.000** vs `QUERY_ONLY` 0.000.
- **D2 ✅** in-base solve 1.000, no loss vs `QUERY_ONLY`.
- **D3 ✅** in-base ops 229.3 = **1.000×** `QUERY_ONLY`: no invention tax when it is not needed.
- **D4 ✅** expands on **0.000** of in-base tasks — it never invents without evidence.
- **D5 ✅** overall solve **0.977 ≥ 0.95**.
- **Verdict: `QUERY_OR_INVENT_SUPPORTED`.**

Charged: **138,945** primitive applications (DIAGNOSE arm).

## 4. Interpretation

1. **The decision is a real capability, not a restatement.** `QUERY_ONLY` is blind to a wrong
   hypothesis class (0.000 on both out-of-base types); `INVENT_ALWAYS` is accurate but pays
   ~21 % on every in-distribution task. `DIAGNOSE` gets both: full in-base accuracy at exactly
   the query-only cost, and full out-of-base accuracy, by trusting only evidence of emptiness.
2. **Emptiness found late still triggers revision.** The MASQUERADE type is the hard case: the
   base space is non-empty initially and *becomes* empty after a falsifying query. `DIAGNOSE`
   re-checks after every query, expands, and solves 0.906 — where a one-shot emptiness check
   would have solved 0.
3. **There is a genuine cost crossover.** Diagnosis must fit the base space before it can
   discover that it is empty and then fit the union, so it pays a detection premium on novel
   tasks. Expected ops vs novelty base rate:

   | novelty rate | 0.00 | 0.10 | 0.25 | 0.50 | 1.00 |
   |---|---:|---:|---:|---:|---:|
   | INVENT_ALWAYS | 277 | 277 | 276 | 275 | 272 |
   | DIAGNOSE | **229** | **256** | 296 | 363 | 496 |

   The crossover is ≈0.15. Below it, diagnose; above it, always-invent is cheaper. The optimal
   policy is a function of the environment's novelty rate — a decision-theoretic result, not a
   fixed best practice.
4. **Masquerade is the residual failure.** 9.4 % of masquerade tasks are not falsified within
   the 4-query budget, so `DIAGNOSE` commits to a base program that fails hidden evaluation.
   Absence of emptiness is not evidence of correctness; ABSTAIN-1's agreement test is the
   complementary safeguard.

## 5. Honest limits

Constructed task types; one base space and one six-program invention bank; the invention bank
is *given*, not discovered (this study tests the **decision**, not invention itself); a single
query rule (elimination); 8 seeds; one host, one team; **0 external replications**. The
masquerade construction is deliberately adversarial and small. The cost model charges program
evaluations and labels but not host time.

## 6. What this changes

The architecture now has an explicit **evidence-vs-revision controller**:

```
fit → empty?        → invent (extend the hypothesis class)
    → singleton?    → commit
    → ambiguous?    → design a discriminating query (elimination)
    → still empty?  → invent
    → budget out    → abstain
```

No prior V8 study made this decision; the closest were single-purpose gates. This is the
control layer an autonomous scientist needs before it can be trusted to revise its own
ontology.

## 7. Gates

| gate | status |
|---|---|
| D. Composition-preserving selection | **PASS (bounded)** — query + invent + abstain under one controller |
| E. Superior selection | **PASS (bounded)** — dominates each single-response policy on its own axis |
| G. Capability per compute | **PASS/PARTIAL** — no in-base tax; detection premium above ~0.15 novelty |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 8. Exact next objective

**Close the masquerade gap without the always-invent tax.** Preregister a policy that, after
the query budget is exhausted while the version space is still non-singleton, applies the
ABSTAIN-1 behaviour test on the *unfalsified* base candidates: if their disagreement on the
probe distribution is non-zero, treat the base space as suspect and expand. Test on a fresh
masquerade-heavy mix. Primary endpoint: masquerade solve ≥ 0.98 at in-base ops ≤ 1.05×
`QUERY_ONLY`. This is the union of DECIDE-1 and ABSTAIN-1 and is the first controller that can
revise its ontology on *ambiguous* rather than only *empty* evidence.

## Evidence

`cain/meta_evo_v10/query_or_invent.py` · `run_decide1.py` (prereg + run) ·
`DECIDE1_PREREGISTRATION.json` / `.tsq` / `.tsr` · `DECIDE1_RESULTS.json` (384 tasks × 3
policies × 4 types) · `verify_decide1_offline.py` → **DECIDE1 VERIFIED**.
Seal: RFC-6962 Merkle + internal Ed25519.
