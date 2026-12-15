# RSI-HO-8 THOMPSON-AWARE PROXY — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`THOMPSON_PROXY_NOT_SUPPORTED`** (exact Top-1 failed; 8/10 tie)
**Integrity:** PASS (TSA, frozen hashes, 24 seeds × 2 arms, recomputed contrast)

## 1. Disclosure

The Thompson feature was added after the HO-8 oracle showed `R9`
(`thompson_bandit=True`) as the unique top. This cycle is a **feature-rule
validation** on a fresh 10-architecture pool and fresh dev seeds, not a blind
discovery.

## 2. Oracle board (12 fresh dev seeds, graded 8+8 family)

| Candidate | Graded solve |
|---|---:|
| S1_TS_RS_C12_A3_S5 | **0.3281** |
| S2 / S3 / **S4 (proxy pick)** / S6 / S7 / S9 / S10 | **0.3281** |
| S5_TS_C10_A2_S4 | 0.3021 |
| S8_N_C8_A2_S3 | 0.0625 |

- **Oracle Top-1:** `S1` (but the max tier is **8/10** at `0.3281`).
- **Proxy Top-1:** `S4` — **in the max tier**, but not the exact Top-1.
- **Exact Top-1: FAIL.**
- **Spearman ρ = 0.624** (up from 0.491 and 0.43 in prior cycles).

## 3. Confirmation vs CM (24 fresh seeds)

| Arm | Unseen solve | Ops | FP |
|---|---:|---:|---:|
| THOMPSON_SELECTED_2GEN (S4) | **0.7351** | 25,519 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3651 | 25,743 | 0 |

- S4 − CM = **+0.3700**, 95% CI `[+0.3177, +0.4223]`, **24 wins / 0 ties / 0 losses**.
- Ops ratio **0.9913×** CM (≤1.10), zero false positives.
- **Confirmation gate: PASS.**

## 4. The real bottleneck: oracle resolution, not proxy features

Three selection cycles now show the same pattern:

| Cycle | Proxy | ρ | Exact Top-1 | Max tier |
|---|---|---:|---|---|
| HO-7 OOS | racing+synergy, low cap | 0.43 | fail (N8 vs N1) | 6/10 |
| HO-7 tie-aware | same | 0.491 | tie-aware pass | 8/10 |
| HO-8 graded | same | — | fail (R5 vs R9) | 1/10 |
| **HO-8 Thompson** | + Thompson | **0.624** | fail (S4 vs S1) | **8/10** |

The Thompson feature improved rank correlation, but the **graded family still
coarse-grains**: 16 tasks, and 8 of 10 architectures solve the same **5/16**.
Exact Top-1 is underdetermined by the instrument. More proxy features cannot
recover a distinction the evaluation does not measure.

## 5. What is established

| Claim | Status |
|---|---|
| Thompson-aware proxy improves rank correlation | **YES** (ρ 0.49 → 0.62) |
| Thompson-aware proxy uniquely identifies the best | **NO** (8/10 tie) |
| Its pick beats the compute-matched control | **YES** (+0.3700 at 0.9913×, 24/24) |
| The current graded oracle can resolve selection | **NO** (coarse: many ties) |
| More proxy features are the next lever | **NO** — instrument resolution is |

## 6. Exact next experiment

**Build a finer-grained oracle, not another proxy.**

- Expand the graded family to **40–60 tasks** with calibrated difficulty
  (target 20–80% solve for the top candidates), or use a continuous metric
  (adaptation ops to a fixed solve threshold) with a preregistered tolerance.
- Re-run the existing proxy blind on a fresh pool; require **exact Top-1** or
  **ρ ≥ 0.7** with a **max tier ≤ 3**.
- Confirm the pick against CM at ≤1.10× ops.

Falsifier: even with a fine-grained oracle, the proxy's pick is outside the
max tier or ρ < 0.5.

No threshold was lowered. External replications remain **0**.
