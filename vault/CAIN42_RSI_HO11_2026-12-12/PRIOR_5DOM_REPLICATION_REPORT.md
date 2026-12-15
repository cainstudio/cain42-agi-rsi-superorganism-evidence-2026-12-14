# RSI-HO-11 FIVE-DOMAIN REPLICATION — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`PRIOR_5DOM_REPL_SUPPORTED`**
**Integrity:** PASS (RFC-3161, frozen hashes, 24 fresh seeds, standalone verifier)

## 1. Purpose

A fresh-seed falsification attempt of the five-domain prior result
(`PRIOR_5DOM_SUPPORTED`, 0.9583 at 0.2187× CM). New drand beacon, new seeds
(offset 1,750,000), same prior, same 40-task mixed suite.

## 2. Result

| Arm | Original (24 seeds) | Replication (24 fresh seeds) |
|---|---:|---:|
| PRIOR_FULL | 0.9583 | **0.9667** |
| PRIOR_NO_SCHEMA | 0.2354 | 0.2427 |
| CM | 0.1094 | 0.1385 (1 FP) |
| Ops ratio | 0.2187× | **0.2188×** |
| Prior FP | 0 | **0** |

Per-domain (replication): sequential `0.8333`, graph `1.0`, dynamic `1.0`,
automata `1.0`, constraint `1.0`.

| Contrast | Mean | 95% CI | Wins |
|---|---:|---|---:|
| PRIOR_FULL − CM | **+0.8281** | [+0.8069, +0.8493] | 24/24 |
| PRIOR_FULL − NO_SCHEMA | **+0.7240** | [+0.7102, +0.7377] | 24/24 |

## 3. What this establishes

| Claim | Status |
|---|---|
| Five-domain prior replicates on fresh seeds | **YES** (0.9583 → 0.9667) |
| Compute result replicates | **YES** (0.2187× → 0.2188×) |
| Schema causality replicates | **YES** (+0.7229 → +0.7240) |
| Zero prior false positives | **YES** (both runs) |
| This is external replication | **NO** — internal, fresh seeds only |
| Schema-free generalization | **NO** — schemas are still required |
| RSI / AGI / Level E | **NO** |

## 4. Honest notes

- The CM control produced **1 false positive** in the replication; the prior
  produced none. The CM FP is recorded, not hidden.
- The prior is hand-specified and schema-dependent; this replication tests
  robustness, not autonomous invention.
- Constructed tasks; no unaffiliated execution. External replications remain 0.

## 5. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

## 6. Next frontier

The result is robust but schema-dependent. The next genuine leap remains a
**primitive synthesizer** (pair-state, event-sweep, threshold accumulators,
reset-run, min/max emits) that creates a reusable family from failing tasks
without task ids. Pass: ≥50% of the unsupported family at matched ops.
