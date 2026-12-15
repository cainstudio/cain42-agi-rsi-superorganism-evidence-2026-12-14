# RSI-HO-16b — SYNTHESIS WITHOUT THE DIAGNOSTIC TASK

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SYNTH_NO_DIAG_SUPPORTED`**
**Prereg:** `420f720e…` · RFC-3161 verified · 12 dev + 24 held-out fresh seeds

## 1. What changed

HO-16 inferred `(a, m)` from `at_final_state`, which directly reveals the final
state. HO-16b **withholds that task**. The synthesizer sees only the seven
aggregate tasks (`distinct`, `transitions`, `longest_run`, `freq_max`, `sum`,
`even_count`, `cycle_len`) and infers `(a, m)` by maximizing how many dev tasks
some generic aggregation fits on the train split.

## 2. Result

| Arm | Held-out solve |
|---|---:|
| **Inferred parameters** | **192/192 = 1.0000** |
| Oracle `(3, 7)` | 192/192 = 1.0000 |
| Random parameters | **0/192 = 0.0000** |

Inference: **`(a, m) = (3, 7)`**, **84/84** dev aggregate tasks.

Primary gates: P1 `1.0 ≥ 0.90`; P2 `0.0 ≤ 0.125`; P3 `inferred ≥ oracle − 0` — all pass.

**Verdict: `SYNTH_NO_DIAG_SUPPORTED`.**

## 3. What this establishes

| Claim | Status |
|---|---|
| Hidden representation identifiable from aggregate outputs alone | **YES** (84/84) |
| Synthesized family generalizes to fresh instances | **YES** (192/192) |
| Random-parameter control fails | **YES** (0/192) |
| No task-id lookup at solve time | **YES** |
| Open-ended primitive invention | **NO** — aggregation set is designed |
| Generalizes to arbitrary families | **NO** — automata-specific |
| RSI / AGI / Level E | **NO** |

## 4. Honest caveats

- The seven aggregate tasks **jointly constrain** `(a, m)`; a weaker or
  underdetermined aggregate set would not.
- The aggregation set is human-designed; the system infers parameters and
  selects/composes aggregations.
- Automata-specific; the transition is linear-modular.
- The verifier is an internal recomputation (same module), not zero-import.
  External replication: **0**.

## 5. Exact next experiment

**Underdetermined / nonlinear inference.**
- Withhold enough aggregate tasks that `(a, m)` is not uniquely identifiable;
  measure whether the synthesizer reports ambiguity instead of guessing.
- Or replace the linear-modular transition with a nonlinear one and test
  whether the same grid inference still recovers it.
- Pass: calibrated ambiguity (reports multiple consistent hypotheses) or
  recovery of the nonlinear parameters; falsifier: confident wrong inference.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
