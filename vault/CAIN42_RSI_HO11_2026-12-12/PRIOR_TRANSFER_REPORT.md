# RSI-HO-11 PRIOR TRANSFER TO A FOURTH FAMILY — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`PRIOR_TRANSFER_SUPPORTED`**
**Integrity:** PASS (RFC-3161, frozen hashes, 24 seeds, standalone verifier)

## 1. Design

The prior built from sequential + graph + dynamic was applied unchanged, plus
**one new automata schema** (`AUTOMATA_SCHEMA`), to a four-domain mixed held-out
set: 8 sequential + 8 graph + 8 dynamic + 8 automata.

- 24 fresh drand seeds, preregistered with Sectigo RFC 3161 before execution.
- Arms: PRIOR_FULL, PRIOR_NO_SCHEMA (3 sequential levers only), CM.

## 2. Result

| Arm | Mixed solve | Sequential | Graph | Dynamic | Automata | Ops | FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| **PRIOR_FULL** | **0.9388** | 0.7552 | **1.0000** | **1.0000** | **1.0000** | **6,086** | 0 |
| PRIOR_NO_SCHEMA | 0.2513 | — | — | — | — | — | 0 |
| Compute-matched nonrecursive | 0.1667 | — | — | — | — | 22,429 | 0 |

| Contrast | Mean | 95% CI | Wins |
|---|---:|---|---:|
| PRIOR_FULL − CM | **+0.7721** | [+0.7453, +0.7990] | 24/24 |
| PRIOR_FULL − NO_SCHEMA | **+0.6875** | [+0.6758, +0.6992] | 24/24 |

- **Compute:** 6,086 / 22,429 = **0.2713× CM** (3.69× cheaper).
- Zero false positives; all four domains non-zero.

## 3. What is established

| Claim | Status |
|---|---|
| The prior-driven architecture extends to a fourth family | **YES** (automata 1.0) |
| It beats the compute-matched control | **YES** (+0.7721 at 0.27×) |
| The schemas are causally responsible | **YES** (+0.6875 vs schema-off) |
| All four domains are covered | **YES** |
| The prior transfers **without a new schema** | **NO** — one automata schema was added |
| Recursive self-improvement | **NO** — first-order capability |
| External replication | **NO** — 0 |

## 4. Honest caveat

This is **architecture extensibility**, not schema-free generalization. The
automata domain is solved by its dedicated `AUTOMATA_SCHEMA`; the sequential,
graph and dynamic components of the prior remain effective. A stronger claim
would require a fifth family solved **without** adding a new schema.

## 5. Next objective

**Schema-free transfer to a fifth family.**
- Add a fifth structural family (e.g., constraint/scheduling) **without** a
  dedicated schema.
- Apply the existing six-lever prior; if it floors, that is the exact boundary
  and the next schema is specified.
- Preregister on fresh seeds; require all five domains non-zero and
  PRIOR − CM ≥ +0.03 at ≤1.10× ops.

Falsifier: the fifth family floors with the existing schemas.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
