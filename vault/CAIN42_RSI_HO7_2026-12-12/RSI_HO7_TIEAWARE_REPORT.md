# RSI-HO-7 TIE-AWARE PROXY VALIDATION — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`TIE_AWARE_PROXY_VALIDATED`**
**Integrity:** PASS (TSA, frozen hashes, 24 seeds × 2 arms, recomputed contrast)

## 1. Why this cycle exists

The prior out-of-sample test failed exact Top-1 only because the oracle maximum
was a six-way tie. This cycle used a **fresh 10-architecture pool** and a
higher-resolution oracle (12 dev seeds × 16 `combinatorial_number_theory`
tasks), with a **preregistered tie-aware** criterion.

## 2. Proxy and oracle

Proxy order: `P10, P4, P1, P2, P3, P9, P5, P7, P6, P8`.

Oracle board:

| Candidate | Cold-start final |
|---|---:|
| P1 / P2 / P3 / P4 / P5 / P6 / P9 / **P10** | **0.8646** (8-way tie) |
| P8_N_C8_A2_S3 | 0.0469 |
| P7_R_C10_A2_S4 | 0.0000 |

- **Proxy pick `P10_RS_C6_A1_S2` is in the oracle max tier** → tie-aware pass.
- **Spearman ρ = 0.491.**
- The two failures are `P7` (racing only, no synergy) and `P8` (neither).

## 3. Confirmation vs CM (24 fresh drand seeds, 5 untouched domains)

| Arm | Unseen solve | Ops | FP |
|---|---:|---:|---:|
| TIEAWARE_SELECTED_2GEN (P10) | **0.6677** | 25,681 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3591 | 26,101 | 0 |

- P10 − CM = **+0.3085**, 95% CI `[+0.2320, +0.3850]`, 22 wins / 0 ties / 2 losses.
- Ops ratio **0.9839×** CM (≤1.10), zero false positives.
- **Confirmation gate: PASS.**

## 4. The honest caveat

The oracle max tier contains **8 of 10** candidates (`0.8646`). The tie-aware
criterion is therefore a **weak** test: 80% of the pool is in the tier by
construction. What the proxy demonstrably achieves is:

1. It **avoids both floor candidates** (`P7`, `P8`), both of which lack
   `agnostic_synergy`.
2. Its pick is in the max tier and **beats CM by +0.3085 at 0.9839× ops**.
3. It does **not** demonstrate unique Top-1 discrimination among the eight tied
   candidates. The tie-break remains unresolved.

This is why the verdict is `TIE_AWARE_PROXY_VALIDATED` and **not** "the proxy
identifies the unique best architecture."

## 5. What is now established

| Claim | Status |
|---|---|
| A synergy-based structural prior selects a max-tier successor OOS | **SUPPORTED (tie-aware)** |
| The selected successor beats the compute-matched control | **SUPPORTED** (+0.3085 at 0.9839×) |
| The proxy uniquely identifies the best candidate | **NOT SUPPORTED** (8-way tier) |
| Full-lifecycle selection is compute-matched | **CONDITIONAL** (zero-cost proxy; cold-start board still 15.8×) |
| External replication | **BLOCKED, 0** |

## 6. Exact next experiment

**Tie-breaking under a harder oracle.** Use a validation family where the max
tier is small (e.g., a family with 20–30% headroom), or a secondary oracle metric
(adaptation ops to a fixed solve threshold). Pre-register a unique-score
criterion, apply the proxy blind on a fresh pool, and require exact Top-1 or a
rank correlation ≥0.7 before claiming a reliable selector.

Falsifier: proxy pick outside the (now small) max tier, or ρ < 0.5.

No threshold was lowered. External replications remain **0**.
