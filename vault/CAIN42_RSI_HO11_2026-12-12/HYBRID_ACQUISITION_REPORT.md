# RSI-HO-11 HYBRID TARGETED ACQUISITION — REPORT (CORRECTED)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`HYBRID_ACQUISITION_CAPABILITY_POSITIVE_COMPUTE_NOT_MATCHED`**
**Evidence:** `HYBRID_ACQUISITION_PILOT.json` (corrected ledger)

## 1. Correction notice

The first version of this report quoted **0.1822× CM**. That figure was
**final-evaluation ops only** and excluded the greedy/schema acquisition cost.
The corrected end-to-end ledger is below. The old claim is retracted; it is
preserved in commit `01a7b0662` and corrected in this commit.

## 2. Corrected result (3 seeds, 0 FP)

| Arm | Mixed solve | Sequential | Graph | Dynamic | Acq ops | Eval ops | Total ops | vs CM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hybrid targeted** | **0.9861** | 0.9583 | **1.0000** | **1.0000** | 48,931 | 3,010 | **51,942** | **3.14×** |
| Compute-matched nonrecursive | 0.2361 | — | — | — | — | 16,518 | 16,518 | 1.00× |

- **Capability:** +0.7500 absolute.
- **Compute:** **3.1446× CM** end-to-end → **fails the 1.10× compute gate.**
- Levers acquired: `el_stage1_beam_abstraction`,
  `el_two_stage_compositional_synth`, `el_three_stage_pipeline_synth`,
  `el_graph_bfs`, `el_dynamic_schema`.

## 3. What is established

| Claim | Status |
|---|---|
| Hybrid targeted acquisition covers all three domains | **YES** (0.958/1.0/1.0) |
| It beats the compute-matched control in capability | **YES** (+0.75) |
| It is compute-matched | **NO** — 3.14× CM |
| Zero false positives | **YES** |
| The schemas are causally responsible | **YES** (schema-off ablation: graph +16/24, dynamic +11/24) |
| Recursive self-improvement | **NO** — first-order capability |
| Confirmatory / external | **NO** — 3-seed pilot |

## 4. Why the compute gate fails

The acquisition is a search: 4 greedy rounds × 9 sequential levers × 8 tasks,
plus graph/dynamic schema tests, all charged. The **capability** is high and the
**final evaluation** is cheap (3,010 ops), but the **selection cost** is 48,931
ops. This is the same pattern as the cold-start selector: capability gained by
search, not by a cheaper policy.

## 5. Exact next experiment

**Amortized or prior-driven acquisition, confirmatory.**
- Replace the 36-evaluation greedy search with a **structural prior** (e.g.,
  enable the three composition levers and the two schema levers directly for
  their domains) and charge **zero** selection ops.
- Preregister on 24 fresh drand seeds with arms: prior-driven hybrid,
  greedy hybrid, generic-only, schema-off, CM.
- Primary: prior-driven hybrid − CM ≥ +0.03 at **≤1.10× end-to-end ops**, 0 FP,
  all three domains non-zero.
- If the prior-driven arm matches the greedy arm's capability at ≤1.10×, the
  acquisition mechanism is both capable and compute-matched.

Falsifier: the prior-driven arm loses capability or still exceeds 1.10×.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
