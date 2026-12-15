# RSI-HO-11 FIVE-DOMAIN PRIOR — CONFIRMATORY REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`PRIOR_5DOM_SUPPORTED`**
**Integrity:** PASS (RFC-3161, frozen hashes, 24 seeds, standalone verifier)

## 1. Design

Added a constraint/scheduling **primitive family** (`CONSTRAINT_SCHEMA`, 8/8 on
its own tasks) and a corresponding lever. The prior then covers five domains:

```
sequential+graph+dynamic+automata+constraint
```

- Mixed held-out set: 8 tasks per domain (40 total).
- 24 fresh drand seeds, preregistered with Sectigo RFC 3161 before execution.
- Arms: PRIOR_FULL, PRIOR_NO_SCHEMA (3 sequential levers), CM.

## 2. Result

| Arm | Mixed solve | Sequential | Graph | Dynamic | Automata | Constraint | Ops | FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **PRIOR_FULL** | **0.9583** | 0.7917 | **1.0** | **1.0** | **1.0** | **1.0** | **6,316** | 0 |
| PRIOR_NO_SCHEMA | 0.2354 | — | — | — | — | — | — | 0 |
| Compute-matched nonrecursive | 0.1094 | — | — | — | — | — | 28,877 | 0 |

| Contrast | Mean | 95% CI | Wins |
|---|---:|---|---:|
| PRIOR_FULL − CM | **+0.8490** | [+0.8284, +0.8695] | 24/24 |
| PRIOR_FULL − NO_SCHEMA | **+0.7229** | [+0.7074, +0.7385] | 24/24 |

- **Compute:** 6,316 / 28,877 = **0.2187× CM** (4.57× cheaper).
- Zero false positives; all five domains non-zero.

## 3. What is established

| Claim | Status |
|---|---|
| Five-domain prior-covered capability | **SUPPORTED** (0.9583) |
| Beats the compute-matched control | **YES** (+0.8490 at 0.22×) |
| Schemas are causally responsible | **YES** (+0.7229 vs schema-off) |
| All five domains covered | **YES** |
| **Schema-free** transfer | **NO** — the fifth family floored at 0.083 without its schema |
| Existing composition replaces a schema | **NO** (1/8) |
| Recursive self-improvement | **NO** — first-order capability |
| External replication | **NO** — 0 |

## 4. Honest caveat

This is **representation expansion**, not general learning. Each family is
covered because it has a dedicated schema. The architecture does not infer a new
family's schema from data; the agent designs it. The five-domain score is real,
but it does not establish schema-free generalization.

## 5. The next frontier

**Autonomous schema invention (not hand-design).**
- Withhold `CONSTRAINT_SCHEMA`.
- Let the inventor synthesize a program family from the failing constraint
  tasks under the frozen gate.
- Pass: the synthesized family solves ≥50% of the fifth family at matched ops.
- Fail: the inventor cannot produce a non-memorized family, which establishes
  the exact boundary of autonomous representation invention.

This is the only remaining path that tests whether CAIN can create the schema,
rather than having it specified.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
