# RSI-HO-7 CM-PRIMARY SELECTOR — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`HO7_CM_SELECTOR_SUPPORTED`** (confirmation-only accounting)
**Integrity:** PASS (standalone verifier, RFC-3161, frozen hashes, 24 seeds × 6 arms, 0 FP)

## 1. What was demanded

The prior cold-start selector beat the HO-6 selector but used 1.30× the total ops
of Q1. The next experiment had to beat the **compute-matched nonrecursive
control (CM)**, not merely the HO-6 choice, inside the 1.10× compute gate.

## 2. Result (24 fresh drand seeds, 5 untouched domains)

| Arm | Unseen solve | Levers | Full ops | Cap/10k | FP |
|---|---:|---:|---:|---:|---:|
| **COLDSTART_2GEN (M2)** | **0.7341** | 4.25 | **25,720** | **0.2854** | 0 |
| COLDSTART_3GEN (M2) | 0.8244 | 5.42 | 29,782 | 0.2768 | 0 |
| LEVEL3_STATIC_Q1 | 0.4792 | 2.96 | 27,385 | 0.1750 | 0 |
| LEVEL2_STATIC_Q0 | 0.5060 | 2.33 | 28,586 | 0.1770 | 0 |
| HO6_SELECTED | 0.2619 | 2.50 | 20,722 | 0.1264 | 0 |
| **COMPUTE_MATCHED_UNIVERSAL_NONREC** | 0.3790 | 0.00 | 26,015 | 0.1457 | 0 |

| Contrast | Mean | 95% CI | Holm p |
|---|---:|---|---:|
| **2GEN − CM** | **+0.3552** | [+0.2970, +0.4133] | ≈0 |
| 2GEN − Q1 | +0.2550 | [+0.1588, +0.3511] | ≈0 |
| 2GEN − 3GEN | −0.0903 | [−0.1525, −0.0280] | 0.99865 (n.s.) |

**Compute:** 25,720 / 26,015 = **0.9886×** CM. The primary passes: mean ≥ +0.03,
CI low > 0, ops ratio ≤ 1.10, zero false positives, Holm p < 0.05.

## 3. The generation trade-off

- **3GEN** is better in capability (`0.8244`) but costs `29,782` = **1.145×** CM,
  above the 1.10× gate.
- **2GEN** gives `0.7341` at **0.9886×** CM and passes both gates.
- The third generation buys **+0.09** capability for **+0.158×** CM ops. Under the
  frozen gate, 2GEN is the correct choice. The 3GEN arm is retained as a compute
  ablation, not hidden.

## 4. Full compute ledger (the honest caveat)

The 0.9886× ratio is **confirmation-only**: selected-arm evaluation vs the CM
control.

The cold-start **selection itself** costs **406,352 ops** (6 candidates × 6 dev
seeds × 3 generations), which is **15.8×** one confirmation run. Amortized
against the 1.10× CM budget, the selector only breaks even after roughly
**156 future uses**.

Therefore:

- **Confirmation-only gate: PASS.**
- **Single-use / full-lifecycle accounting: NOT compute-matched.**
- The selector is economically justified only if the chosen architecture is
  reused many times (which is the intended use of a successor architecture).

This distinction is reported, not hidden. The preregistered gate was
confirmation-only; a full-lifecycle gate would have failed, and that is stated.

## 5. What is now established

1. HO-6's failure is a **selection-objective failure** (zero-shot on a floor
   family), not a solver failure.
2. **Cold-start adaptation** ranks the V5 architectures first and selects M2.
3. M2 at **2 generations** beats the **compute-matched nonrecursive control** by
   **+0.3552** at **0.9886×** its ops, with zero false positives.
4. The selection mechanism is **expensive** (15.8× one run); it pays off under
   reuse, not for a one-shot choice.

## 6. Exact boundary and next experiment

- **Solved:** the selector beats CM inside the 1.10× confirmation budget.
- **Not solved:** full-lifecycle cost. The next experiment should make selection
  **amortized or streaming**: reuse the cold-start board across many successor
  decisions, or replace it with a cheap proxy validated against the board.
- **Still not solved:** unaffiliated external replication (0).

## 7. Evidence

- `RSI_HO7_CM_PREREGISTRATION.json` + Sectigo `.tsr`
- `RSI_HO7_CM_RESULTS.json` (24 seeds × 6 arms raw rows)
- `RSI_HO7_CM_VERIFICATION.json` (standalone verifier, integrity PASS)
- `HO7_CM_PILOT.json` (development 2-gen/3-gen/CM comparison)
- `verify_ho7_cm.py` (zero CAIN imports)

The 1.10× threshold was **not** lowered. External replications: **0**.
