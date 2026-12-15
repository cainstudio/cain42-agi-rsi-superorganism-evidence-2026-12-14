# RSI-HO-11 PRIOR-DRIVEN ACQUISITION — CONFIRMATORY REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`PRIOR_ACQUISITION_SUPPORTED`**
**Integrity:** PASS (RFC-3161, frozen hashes, 24 seeds, standalone verifier)

## 1. Design

A fixed structural prior — derived from the development greedy search — is
instantiated directly, with **zero selection ops**:

```
el_stage1_beam_abstraction, el_two_stage_compositional_synth,
el_three_stage_pipeline_synth, el_graph_bfs, el_dynamic_schema
```

- Mixed held-out set: 8 sequential + 8 graph + 8 dynamic tasks.
- 24 fresh drand seeds, preregistered with Sectigo RFC 3161 before execution.
- Arms: PRIOR_FULL, PRIOR_NO_SCHEMA (3 sequential levers only),
  COMPUTE_MATCHED_UNIVERSAL_NONREC.

## 2. Result

| Arm | Mixed solve | Sequential | Graph | Dynamic | Ops | FP |
|---|---:|---:|---:|---:|---:|---:|
| **PRIOR_FULL** | **0.9167** | 0.7500 | **1.0000** | **1.0000** | **5,790** | 0 |
| PRIOR_NO_SCHEMA | 0.3229 | — | — | — | — | 0 |
| Compute-matched nonrecursive | 0.1962 | — | — | — | 16,626 | 0 |

| Contrast | Mean | 95% CI | Wins | Holm p |
|---|---:|---|---:|---:|
| PRIOR_FULL − CM | **+0.7205** | [+0.6863, +0.7547] | 24/24 | ≈0 |
| PRIOR_FULL − NO_SCHEMA | **+0.5938** | [+0.5742, +0.6133] | 24/24 | ≈0 |

- **Compute:** 5,790 / 16,626 = **0.3483× CM** (2.87× cheaper).
- Zero false positives; all three domains non-zero.

## 3. What is established

| Claim | Status |
|---|---|
| Prior-driven acquisition beats the compute-matched control | **YES** (+0.7205 at 0.35×) |
| The schema levers are causally responsible | **YES** (+0.5938 vs schema-off) |
| All three domains are covered | **YES** (0.75/1.0/1.0) |
| Zero false positives | **YES** |
| Selection cost is zero | **YES** (prior instantiated directly) |
| The prior was learned/autonomous | **NO** — hand-specified from dev |
| Recursive self-improvement | **NO** — first-order capability |
| Independent external replication | **NO** — 0 |

## 4. Honest caveats

- The prior lever set was derived from the development greedy search; this is a
  **feature-prior validation** on fresh seeds, not blind discovery.
- CM lacks the new schemas, so the CM gap partly reflects representation
  advantage; the **schema-off ablation** is the cleaner causal control and it
  passes (+0.5938).
- Constructed tasks, 24 seeds, internal evaluation. No external replication.

## 5. Next objective

**Test whether the prior transfers to a new structural family it was not
designed for.** Add a fourth family (e.g., automata/state transitions) not used
to build the prior, apply the same five levers plus a new automata schema,
preregister on fresh seeds, and require:
`PRIOR_FULL − CM ≥ +0.03` at ≤1.10× ops, 0 FP, all four domains non-zero.

Falsifier: the prior does not transfer, or the new family floors.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
