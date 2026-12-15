# RSI-HO-7 OUT-OF-SAMPLE STRUCTURAL-PROXY VALIDATION

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Strict verdict:** **`PROXY_OOS_NOT_SUPPORTED`** (exact Top-1 mismatch)
**Capability result:** proxy pick is in the top tier and **beats CM at 1.0592×**

## 1. Design

- 10 **new** architectures (N1–N10), absent from the frozen six-candidate pool.
- Structural proxy applied **blind** and frozen before the oracle:
  `sequential_racing && agnostic_synergy; lower cand_cap; lower screen_k; name`.
- Oracle: cold-start adaptation on `combinatorial_number_theory`, 6 fresh dev
  seeds (3401–3406), 3 generations, 5,200 ops/gen.
- Confirmation of the proxy's pick against CM: 24 fresh drand seeds, 2
  generations, 5 untouched domains.

## 2. Oracle board (fresh candidates)

| Candidate | Cold-start final | Gain | Levers |
|---|---:|---:|---:|
| **N1_RACE_SYN_CAP8** | **0.9792** | +0.3542 | 6.00 |
| N2_RACE_SYN_CAP12 | 0.9792 | +0.3542 | 6.00 |
| N4_SYN_NO_RACE_CAP14 | 0.9792 | +0.3542 | 6.00 |
| N7_RACE_SYN_TS_CAP16 | 0.9792 | +0.3542 | 6.00 |
| **N8_RACE_SYN_ARITY1_CAP6 (proxy pick)** | **0.9792** | +0.3542 | 6.00 |
| N9_SYN_NO_RACE_TS_CAP12 | 0.9792 | +0.1875 | 5.67 |
| N3_RACE_TS_CAP12 | 0.0417 | +0.0417 | 0.50 |
| N6_TS_NO_RACE_CAP8 | 0.0417 | +0.0417 | 0.33 |
| N5_RACE_ARITY1_CAP6 | 0.0000 | 0.0000 | 0.00 |
| N10_RACE_NO_SYN_CAP10 | 0.0000 | 0.0000 | 0.00 |

Proxy order: `N8, N1, N2, N7, N5, N10, N3, N9, N4, N6`.
Oracle order: `N1, N2, N4, N7, N8, N9, N3, N6, N5, N10`.

- **Exact Top-1:** proxy `N8` vs oracle `N1` → **MISMATCH**.
- **Top-tier containment:** the oracle's Top-1 is in the proxy's top 3.
- **Spearman ρ:** **0.43**.

## 3. Confirmation of the proxy's pick against CM

| Arm | Unseen 5-domain solve | Full ops | FP |
|---|---:|---:|---:|
| PROXY_SELECTED_2GEN (N8) | **0.7212** | 27,596 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3780 | 26,053 | 0 |

- N8 − CM = **+0.3433**, 95% CI `[+0.2787, +0.4078]`, 22 wins / 1 tie / 1 loss.
- Ops ratio = **1.0592×** CM (≤1.10), zero false positives.
- **Confirmation gate: PASS.**

## 4. Why the strict verdict is NOT_SUPPORTED

The frozen pass rule required `proxy Top-1 == oracle Top-1`. The oracle Top-1 is
`N1`; the proxy picked `N8`. That rule is **not** relaxed after the fact. The
proxy is therefore **not** validated in the strict sense, even though its pick
is in the max tier and passes the CM gate.

## 5. What the result actually shows

1. **The feature prior is partly validated.** Every top-tier candidate has
   `agnostic_synergy` or `sequential_racing`; the two zero-score candidates
   (`N5`, `N10`) lack synergy. The proxy never selects a floor candidate.
2. **The tie-break is not validated.** `N8`, `N1`, `N2`, `N4`, `N7` and `N9` all
   reach `0.9792`; ordering among them is not resolved by the current oracle.
   The proxy's "lower cand_cap" tie-break picked N8, which ties but is not
   uniquely best.
3. **Even a non-exact proxy yields a compute-matched winner.** Its pick beats CM
   by +0.3433 at 1.0592× ops.
4. **ρ = 0.43** is informative but far from a reliable selector.

## 6. Exact next experiment (preregistered design, not run)

**Tie-aware proxy validation on a fresh candidate pool with resolvable scores.**

- Generate another 10 architectures, including near-neighbours of the top tier.
- Oracle with **more seeds/tasks** so the six-way tie resolves (e.g., 12 dev
  seeds × 12 cnt tasks).
- Pre-register a tie-aware criterion: `proxy pick ∈ oracle max-score tier` and
  `oracle_max − proxy_pick_score == 0`.
- Confirm the proxy pick against CM at ≤1.10× ops.

Falsifier: proxy pick falls outside the oracle's max tier, or ρ stays ≤0.2.

No threshold was lowered. External replications remain **0**.
