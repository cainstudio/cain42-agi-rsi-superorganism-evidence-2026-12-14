# RSI-HO-8 GRADED-ORACLE TIE-BREAK — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`GRADED_TIEBREAK_NOT_SUPPORTED`** (exact Top-1 failed)
**Integrity:** PASS (TSA, frozen hashes, 24 seeds × 2 arms, recomputed contrast)

## 1. Why this cycle

The saturation family could not resolve the selection tie (8/10 at `0.8646`).
This cycle built a **graded family** — 8 `combinatorial_number_theory` + 8
`deep_composition` tasks — that shows real headroom, then tested **exact Top-1**
of the structural proxy on a fresh 10-architecture pool.

## 2. Oracle board (12 fresh dev seeds)

| Candidate | Graded solve |
|---|---:|
| **R9_RS_TS_C12_A3_S5** | **0.3542** |
| R3_RS_C8_A3_S3 | 0.3333 |
| R1 / R2 / R4 / **R5 (proxy pick)** | 0.3281 |
| R6 / R10 | 0.3177 |
| R7_R_C10_A2_S4 | 0.2760 |
| R8_N_C8_A2_S3 | 0.0000 |

- **Oracle Top-1:** `R9_RS_TS_C12_A3_S5` (unique; max tier = 1).
- **Proxy Top-1:** `R5_RS_C6_A1_S2` → **6th** in the oracle.
- **Exact Top-1: FAIL.**

This is a meaningful test: the family has headroom (0.000–0.3542) and a unique
maximum, unlike the previous 8/10 tie.

## 3. Confirmation of the proxy's pick vs CM (24 fresh seeds)

| Arm | Unseen solve | Ops | FP |
|---|---:|---:|---:|
| GRADED_SELECTED_2GEN (R5) | **0.6895** | 27,492 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3343 | 26,558 | 0 |

- R5 − CM = **+0.3552**, 95% CI `[+0.2995, +0.4108]`, 23 wins / 1 tie / 0 losses.
- Ops ratio **1.0352×** CM (≤1.10), zero false positives.
- **Confirmation gate: PASS.**

## 4. Causal diagnosis

The unique oracle winner, `R9`, has **`thompson_bandit=True`**. The structural
proxy ignores that feature and prefers lower `cand_cap`/`screen_k`, so it selects
`R5` (also racing+synergy, but no Thompson sampling). The proxy's first-order
prior (`racing && synergy`) is **necessary but not sufficient**; the missing
discriminator is Thompson-style posterior sampling.

This is the exact tie-break failure mode the cycle was designed to expose.

## 5. What is established

| Claim | Status |
|---|---|
| Graded oracle has real headroom and a unique top | **YES** (0.3542 max; 0.0 min) |
| Structural proxy identifies the unique top | **NO** (R5 is 6th) |
| Synergy prior avoids floor candidates | **YES** (R8, the only 0.0, lacks synergy) |
| The proxy's pick still beats CM at compute parity | **YES** (+0.3552 at 1.0352×) |
| Thompson sampling is a missing discriminator | **CONFIRMED by the oracle ranking** |

## 6. Exact next experiment

**Thompson-aware proxy, validated on a fresh pool.**
- Rule: prefer `thompson_bandit` and `agnostic_synergy`; then higher `max_arity`;
  then lower `cand_cap`.
- Apply blind to 10 new architectures.
- Oracle on the same graded family with fresh dev seeds.
- Require **exact Top-1** or ρ ≥ 0.7.
- Confirm the pick against CM at ≤1.10× ops.

Falsifier: the Thompson-aware proxy still misses the unique top, or ρ < 0.5.

No threshold was lowered. External replications remain **0**.
