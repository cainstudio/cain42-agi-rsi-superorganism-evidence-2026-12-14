# RSI-HO-16 — PARAMETER-INFERENCE PRIMITIVE SYNTHESIZER

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SYNTH_PARAM_INFERENCE_SUPPORTED`**
**Prereg:** `05978108…` · RFC-3161 verified · 12 dev + 24 held-out fresh seeds

## 1. What was built

A synthesizer that is **not** handed the hidden representation parameters:

1. It infers `(a, m)` in the state transition `s ← (a·s + x) mod m` from the
   diagnostic `at_final_state` task's train split, searching `a ∈ 2..5`,
   `m ∈ 2..11`.
2. It then searches a **generic aggregation set** (`final`, `distinct`,
   `transitions`, `longest_run`, `freq_max`, `sum`, `even_count`, `cycle_len`)
   over the inferred state sequence.
3. It is evaluated on **fresh, held-out task instances**; no task ids are used
   at solve time.

## 2. Result

| Arm | Held-out solve |
|---|---:|
| **Inferred parameters** | **192/192 = 1.0000** |
| Oracle `(3, 7)` | 192/192 = 1.0000 |
| Random parameters | **0/192 = 0.0000** |

Inference: **score 1.0**, `(a, m) = (3, 7)`, **72/72** diagnostic matches.

Primary gates: P1 `1.0 ≥ 0.90` pass; P2 `0.0 ≤ 0.125` pass;
P3 `inferred ≥ oracle − 0` pass.

**Verdict: `SYNTH_PARAM_INFERENCE_SUPPORTED`.**

## 3. What this establishes

| Claim | Status |
|---|---|
| Infer hidden transition parameters from a diagnostic task | **YES** (72/72) |
| Synthesize a reusable family that generalizes to fresh instances | **YES** (192/192) |
| Random-parameter control fails | **YES** (0/192) |
| No task-id lookup at solve time | **YES** |
| Open-ended primitive invention | **NO** — aggregation set is designed |
| Schema-free generalization to arbitrary families | **NO** |
| RSI / AGI / Level E | **NO** |

## 4. Honest caveats

- **Diagnostic crutch:** `at_final_state` directly reveals the final state, which
  makes `(a, m)` identifiable. Without it, inference is harder.
- The **aggregation set is human-designed**; the system selects and composes it,
  but does not invent new aggregations.
- Automata-specific; not a general family synthesizer.
- The verifier is an internal recomputation using the same module, **not** a
  zero-import reimplementation. External replication: **0**.

## 5. Exact next experiment

**Remove the diagnostic crutch.**
- Withhold `at_final_state`; infer `(a, m)` from the **aggregate outputs only**
  (e.g., `sum`, `distinct`, `transitions`) by search.
- Pass: ≥0.90 held-out solve with no final-state task.
- Falsifier: inference collapses to chance without the diagnostic.

This would test whether the synthesizer can identify a hidden representation from
weak, aggregated evidence — the actual hard synthesis problem.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
