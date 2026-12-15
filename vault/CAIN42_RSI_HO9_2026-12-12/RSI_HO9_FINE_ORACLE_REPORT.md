# RSI-HO-9 FINE-ORACLE SELECTOR — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`FINE_ORACLE_SELECTOR_NOT_SUPPORTED`**
**Integrity:** PASS (TSA, frozen hashes, 24 seeds × 2 arms, recomputed contrast)

## 1. Why this cycle

Prior selection cycles tied because the oracle was coarse. This cycle evaluated
on **48 tasks** (3 fresh instances per type, 1/48 resolution), applied the
Thompson-aware proxy blind to a fresh 10-architecture pool, and required:
`max tier ≤ 3` **and** (`exact Top-1` or `ρ ≥ 0.7`) **and** a CM confirmation.

## 2. Oracle board (8 fresh dev seeds, 48 tasks)

| Candidate | Fine solve |
|---|---:|
| T1 / T2 / **T3 (proxy pick)** / T6 / T7 / T9 / T10 | **0.3646** (7-way tie) |
| T4_TS_S_C12_A3_S5 | 0.3490 |
| T5_TS_C10_A2_S4 | 0.2969 |
| T8_N_C8_A2_S3 | 0.0000 |

- **Oracle Top-1:** `T1`; **max tier = 7/10**.
- **Proxy Top-1:** `T3` — in the tier, not exact. **Exact Top-1: FAIL.**
- **ρ = 0.43**; **tier size 7 > 3** → the fine-grain criterion fails.

## 3. Confirmation vs CM (24 fresh seeds)

| Arm | Unseen solve | Ops | FP |
|---|---:|---:|---:|
| FINE_SELECTED_2GEN (T3) | **0.6538** | 25,224 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3452 | 26,132 | 0 |

- T3 − CM = **+0.3085**, 95% CI `[+0.2107, +0.4064]`, 21 wins / 0 ties / 3 losses.
- Ops ratio **0.9652×** CM (≤1.10), zero false positives.
- **Confirmation gate: PASS.**

## 4. The decisive finding: task *count* does not create discrimination

Expanding from 16 to 48 tasks did **not** break the tie: seven architectures
solve the **same** 17–18 of 48 tasks. The top candidates are **behaviorally
equivalent** on this family. More instances of the same task types add
resolution but not *structural* discrimination.

This is the central result of five selection cycles:

| Cycle | Oracle | Tier | Exact |
|---|---|---|---|
| HO-7 OOS | 8 cnt | 6/10 | fail |
| HO-7 tie-aware | 8 cnt | 8/10 | tie-aware pass |
| HO-8 graded | 16 mixed | 1/10 | fail |
| HO-8 Thompson | 16 mixed | 8/10 | fail |
| **HO-9 fine** | **48 mixed** | **7/10** | **fail** |

The selector is no longer the bottleneck. **Candidate behavioral diversity and
task structural diversity** are.

## 5. What is established

| Claim | Status |
|---|---|
| Finer task count resolves selection | **NO** (7/10 tie) |
| Thompson-aware pick beats the compute-matched control | **YES** (+0.3085 at 0.9652×) |
| The top candidates differ behaviorally on this family | **NO** — they tie |
| Exact successor identification is identifiable here | **NO** — underdetermined |
| The next lever is more proxy features | **NO** — it is structural diversity |

## 6. Exact next experiment

**Structural diversity, not scale.**

1. Build task families that require **different mechanism combinations**
   (e.g., graph fixpoint + streaming, dual-register + CEGIS) rather than more
   instances of the same types.
2. Build candidate architectures that differ on **mechanism**, not parameter
   settings (e.g., a non-parametric causal selector, a program-synthesis
   selector).
3. Preregister a **continuous secondary metric** (adaptation ops to a fixed
   solve threshold) as the primary oracle, with exact Top-1 or ρ ≥ 0.7.
4. Confirm the selected successor against CM at ≤1.10× ops.

Falsifier: structural diversity still yields a ≥5-way tie, or ρ < 0.5.

No threshold was lowered. External replications remain **0**.
