# CAIN-42 `RSI-RESID-2` — Research Report

**Organization:** FIRME AI CORPORATION  
**System:** CAIN-42 AGI–RSI Superorganism  
**Research Mission:** `RSI-RESID-2` (Predecessor: `RSI-RESID-1`, commit `83719a3ec`)  
**Standing Scientific Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**  
**Preregistration:** `RESID2_PREREGISTRATION.json` (`sha256=326df56674f0d09b...`, fresh public `drand` beacon, RFC-3161 verified at `https://timestamp.sectigo.com`, Attempt 1 / zero retries)  
**Compute:** `94,610,978` charged ops (`47.3%` of `200M` cap, `126.77 s`, `0` model calls) · **Unaffiliated External Replications:** `0`

---

## Executive Summary

- **What was genuinely demonstrated (confirmatory, independently verified offline):**
  1. **Compositional-Reuse Regime Intelligence (`H1: PASS`):** Eliminated `RSI-RESID-1`'s bursty-distractor failure completely (`1.000` solve, `0.000` false shifts, `0.00` false decays vs `RESID1_ADAPTIVE` `0.800` solve, `1.00` false shift; `12–0`, $p_{\text{Holm}}=1.47\times 10^{-3}$). Across all 9 adversarial regimes at hard capacity `K=6`, `COMPOSITIONAL_REUSE` achieved `0.9185` mean solve (highest of all 9 bounded controllers, beating `RESID1_ADAPTIVE` `0.8370`, `LRU` `0.8370`, `LFU_SPAN` `0.6593`, `COMPUTE_MATCHED_EXP3` `0.8506`, and `REF_BAYES_CHANGEPOINT` `0.6593`) at the lowest eval ops (`8,422.6` vs `12,813.7` for unbounded `NO_FORGET`, `-34.3%`).
  2. **Noise-Robust Residual Invention (`H2, H3, H4: PASS`):** `NOISE_ROBUST_UNIFIED` (bounded-L1 2-anchor rounded-quotient peeling + Jacobian-normalized 3×3 determinant annihilation + Theil-Sen integer regression with dev-calibrated, preregistration-frozen `ResidualCertificate` bounds) achieved **`128/128` (`1.000`)** exact shifted OOD structural recovery across uniform noise, Gaussian noise, sparse `±5000` outliers on anchor 0, arbitrary unseen integer coefficients (`c1, c2 ∈ [-13, 13] \ {±1, ±2}`), zero-valued anchors, and unseen Lineage B generators — vs **`0/128` (`0.000`)** for `EXACT_RESID1`, `FIXED_GRID_APPROX`, and `NONREC_NOISE_CM_2X` ($p_{\text{Holm}}=4.11\times 10^{-38}$), with **`0/48`** false accepts on adversarial systematic-mismatch traps and **`0/272`** primary false positives (`CP 95% upper bound = 0.010953 ≤ 0.015`).
  3. **Cross-Domain Typed-Combinator Evolution (`H5: PASS`):** Domain-agnostic `TypedResidualEngine` (explicit pre-execution type checking, `4/4` cross-domain type violations rejected, witness-bank equivalence pruning, bidirectional forward-lifting & backward-peeling) achieved **`144/144` (`1.000`)** across three semantically distinct non-algebraic domains (`FUNC_PIPE`, `SEQ_XFORM`, `TREE_REWRITE`) with `0` FP and `0` non-representable control solves, beating `TYPED_RESIDUAL_NO_PEEL` (`0.750 / 0.500 / 0.500`), `HUMAN_CATALOG` (`0.500 / 0.000 / 0.250`), `RANDOM_INVENTION` (`0.250 / 0.000 / 0.000`), `FIXED_BASE_SEARCH` (`0.000`, $p_{\text{Holm}}=7.18\times 10^{-43}$), and `NONREC_CM_2X` (`0.042 / 0.021 / 0.042`).
  4. **Recursive Multi-Lineage Inheritance (`H6: PASS`):** Transferring ONLY the dev-evolved meta-update law `phi*` (zero copied primitives) into cold-start Fresh Lineage `L3` (unseen Lineage C generators + unseen noisy/outlier surprise phase) improved efficiency to `0.8081` (`0.8571` solve, `6,125` ops/step), beating `L3_COLD_PHI_0` (`0.6842`, `12–0`, $p_{\text{Holm}}=1.47\times 10^{-3}$), `L3_COMPUTE_MATCHED_2X` (`0.6534`), and `L3_FROZEN_L2` (`0.7908`, `8,298` ops/step).
- **What remains partial, uncertain, or failed (disclosed transparently):**
  1. **Third-Order Meta-Evolution (`H7: PARTIAL`):** `THIRD_ORDER_META` (`phi*`) decisively beat `COMPUTE_MATCHED_L2_ADAPT` (`0.8064` vs `0.6821` eff, `1.000` vs `0.5625` surprise solve, `0.000` vs `1.063` adapt lag, `16–0`, $p_{\text{Holm}}=1.22\times 10^{-4}$), `HUMAN_DESIGNED_META` (`0.7378`), `RANDOM_META_POLICY` (`0.6286`), and `FROZEN_RESID1` (`0.4533`), AND transferred to Fresh `L3`. **However**, on the 7-phase stream, `STATIC_BEST_ARM` / `FROZEN_RESID2_L2` achieved `0.9143` solve (`0.8206` eff at `11,716` ops/step) vs `THIRD_ORDER_META`'s `0.8857` solve (`0.8064` eff at `9,917` ops/step: `15.4%` fewer ops, `1` fewer task solved out of `35`). Therefore `H7` is classified **`PARTIAL`**, and **third-order RSI is NOT claimed**.
  2. **Confirmatory `CN12` Negative-Transfer Labeling Error Disclosed & Corrected:** In frozen `RESID2_LINEAGE_TRANSFER.json`, the hardcoded string mislabeled `CN12` as negative transfer; inspecting the actual numbers revealed `1.000` solve (`0.514×` ops) because `L1`'s `G2` divided `CN12` cleanly (accidental partial factor-sharing transfer). An exploratory addendum (`RESID2_NEG_TRANSFER_ADDENDUM.json`) tested strictly factor-disjoint `CN_DISJOINT = max^6·min^2·range^2·sum^2`, confirming true negative transfer (`0.000` solve, `1.069×` ops bloat).
  3. **Objective A Residual Weaknesses:** At hard capacity `K=6`, `COMPOSITIONAL_REUSE` still dropped to `0.800` on `ALTERNATING_DISTRACTORS`, `0.800` on `GRADUAL_SHIFT`, and `0.667` on `SIMULTANEOUS_DUAL_REGIME`.
  4. **External Replication (`H10: FAIL`):** **`0`** unaffiliated external replications have been completed.

---

## 1. Frontier Audit of Predecessor (`RSI-RESID-1`, `83719a3ec`)

Before writing any `RSI-RESID-2` code:
- Verified source SHA-256 hash of `cain/meta_evo_v10/resid1_residual_recursion.py` (`940c848a149b188d...`) matched `RESID1_PREREGISTRATION.json`.
- Verified `verify_resid1_offline.py` (`726/726` accepted AST programs, `3,044` rows, `0` FP, `cp_95_upper = 0.004118`, Merkle root `c013a85b12cd8218...`, Ed25519 OK).
- Independently reproduced frozen-seed `RESID-1` via standalone `reproduce_resid1.py` (`49.75 s`, exact bit-for-bit match: `726` accepted, `0` FP, `H1..H7` True).
- Diagnosed the exact cause of `RESID-1`'s bursty-distractor failure: `has_key_recurrence = any(cnt >= 2 ...)` decayed foundational core terms upon flat distractor repetition with zero downstream compositional utility and no reversible recovery.

---

## 2. Independent Acceptance Gate Table (`H1`–`H10`)

| Gate | Status | Confirmatory Evidence |
|---|---|---|
| **H1** Compositional regime detection | **PASS** | `BURSTY_DISTRACTORS`: `1.000` (`0` false shifts) vs `RESID1` `0.800` (`1.00` false shifts), $p_{\text{Holm}}=1.47\times 10^{-3}$; all 9 regimes `0.9185` (`0` false shifts/decays) beating all bounded baselines. |
| **H2** Noise-robust residual invention | **PASS** | `NOISE_ROBUST_UNIFIED`: `128/128` (`1.000`) vs `EXACT_RESID1` `0/128`, `FIXED_GRID_APPROX` `0/128`, `NONREC_CM_2X` `0/128` ($p_{\text{Holm}}=4.11\times 10^{-38}$). |
| **H3** Soundness | **PASS** | `0/272` primary FP (`CP 95% upper = 0.010953 ≤ 0.015`); `0/48` false accepts on all 3 adversarial mismatch traps; `0` FP in Objectives A, C, D. |
| **H4** Unseen generalization | **PASS** | `1.000` exact shifted OOD recovery on every unseen-coeff, zero-anchor, sparse-outlier, and unseen Lineage B family. |
| **H5** Typed-combinator transfer | **PASS** | `4/4` invalid cross-type compositions rejected pre-exec; identities pruned; `144/144` (`1.000`) across `FUNC_PIPE`, `SEQ_XFORM`, `TREE_REWRITE` vs `0.000` `FIXED_BASE` ($p_{\text{Holm}}=7.18\times 10^{-43}$), `0` CTRL solves. |
| **H6** Recursive inheritance | **PASS** | Positive primitive transfer `1.000` vs `0.000`; Fresh `L3` inherited `phi*` beats cold `phi^(0)` (`0.8081` vs `0.6842` eff, $p_{\text{Holm}}=1.47\times 10^{-3}$) and `L3_FROZEN_L2` (`0.7908`). |
| **H7** Genuine third-order adaptation | **PARTIAL** | Beats `COMPUTE_MATCHED_L2_ADAPT` (`0.8064` vs `0.6821`, $p_{\text{Holm}}=1.22\times 10^{-4}$), `HUMAN_DESIGNED_META` (`0.7378`), and transfers to `L3`; does **not** beat `STATIC_BEST_ARM`/`FROZEN_RESID2_L2` (`0.8206` at `18%` higher ops) on the 7-phase stream. |
| **H8** Computational efficiency | **PASS** | `94.61M / 200M` cap (`47.3%`); `COMPOSITIONAL_REUSE` eval ops `8,423` < `NO_FORGET` `12,814` (`0.657×`); `THIRD_ORDER_META` `9,917` < `FROZEN_RESID2_L2` `11,716` (`0.846×`). |
| **H9** Independent verification | **PASS** | Zero-CAIN `verify_resid2_offline.py` (`python3 -I`) verified `128` Obj B + `283` Obj C programs, `8/8` Holm contrasts, Merkle root + Ed25519 signature, and **`10/10` tamper tests caught**. |
| **H10** External replication | **FAIL (`0`)** | Standalone kit verified internally in `python3 -I`; `0` unaffiliated external runs completed. |

---

## 3. Final Research Decision — Direct Answers to the 10 Scientific Questions

1. **Did compositional reuse solve the bursty-distractor failure?** **Yes** (`1.000` solve, `0.000` false shift rate vs `RESID-1`'s `0.800` solve and `1.000` false shift rate, `12–0`, $p_{\text{Holm}}=1.47\times 10^{-3}$), via binary-composition working memory (`p_min=2` probation slots), reversible cold-archive rollback on zero compositional yield, and non-compositional cooldown.
2. **Can CAIN discover residual structure under noise without tolerance gaming?** **Yes, within bounded noise and sparse-outlier regimes** (`128/128` exact shifted OOD recovery with `0/48` trap false accepts and `0/272` FP, `CP95 ≤ 0.011`), using dev-calibrated, preregistration-frozen `ResidualCertificate` bounds, anti-systematic-bias checks, and Jacobian-normalized 3×3 determinant annihilation + Theil-Sen integer estimation.
3. **Does recursive residual invention transfer outside integer monomials?** **Yes.** The bidirectional forward-lifting / backward-peeling residual principle transferred cleanly with zero domain-specific engine code to `FUNC_PIPE` (`INT->INT`), `SEQ_XFORM` (`SEQ->SEQ`), and `TREE_REWRITE` (`TREE->TREE`), lifting solve rate from `0.500–0.750` (without peeling) to `1.000` across all 3 domains.
4. **Does typed-combinator reasoning generalize to unseen task families?** **Yes** (`144/144` on unseen depth-4/5/6 pairings under distribution-shifted OOD inputs, `0` FP, `0` control solves, vs `0.000` `FIXED_BASE` and `0.021–0.042` `NONREC_CM_2X`).
5. **Do inherited mechanisms improve fresh lineages?** **Condition-dependent (both positive and negative transfer demonstrated):** Concrete primitives transfer positively when factors overlap (`1.000` vs `0.000`, even unexpectedly on `CN12` at `0.514×` ops), and negatively when factors are disjoint (`CN_DISJOINT`: `0.000` solve, `1.069×` ops bloat). Transferring the evolved meta-update law `phi*` alone (zero copied primitives) improved Fresh `L3` efficiency across unseen Lineage C tasks (`0.8081` vs `0.6842` cold `phi^(0)`, $p_{\text{Holm}}=1.47\times 10^{-3}$).
6. **Did CAIN demonstrate genuine third-order adaptation, or only improved second-order selection?** **Partial / inconclusive for full third-order RSI (`H7 = PARTIAL`).** Evolving `phi^(0) -> phi*` caused genuine transferable improvements over un-evolved second-order adaptation (`COMPUTE_MATCHED_L2_ADAPT`, `16–0`) and human heuristic meta-policy (`HUMAN_DESIGNED_META`), and transferred into Fresh `L3`. However, because static `FROZEN_RESID2_L2` retained a `0.0142` efficiency edge on the 7-phase stream (by solving 1 additional task at `18%` higher compute), we **cannot** claim unconditional third-order dominance over static second-order execution.
7. **Which mechanisms are genuinely novel relative to `RSI-RESID-1`?** (a) `COMPOSITIONAL_REUSE_SHIFT_DETECTOR` with binary-probation working memory & reversible cold-archive rollback; (b) Jacobian-normalized 3×3 determinant annihilation + Theil-Sen grid-free integer regression + bounded-L1 2-anchor rounded-quotient peeling; (c) strictly typed cross-domain bidirectional `TypedResidualEngine` across `INT/SEQ/TREE`; (d) 3-level separated `L3MetaUpdateLaw` evolver with `GovernanceGate` audit.
8. **Which improvements survive compute-matched controls?** All primary capability gains survived compute-matched controls with full-cost accounting: Objective A beat `COMPUTE_MATCHED_EXP3` (`0.9185` vs `0.8506`), Objective B beat `NONREC_NOISE_CM_2X` (`1.000` vs `0.000`), Objective C beat `NONREC_CM_2X` (`1.000` vs `0.021–0.042`), Objective D beat `COMPUTE_MATCHED_L2_ADAPT` (`0.8064` vs `0.6821`, `16–0`), and Objective E beat `L3_COMPUTE_MATCHED_2X` (`0.8081` vs `0.6534`).
9. **What are the strongest remaining architectural limitations?**
   - `H7`: `THIRD_ORDER_META` still loses 1 task on abrupt noisy-phase entry because escalation triggers only *after* an exact-mode miss rather than using an in-step cheap residual-variance pre-screen, and `rollback_drop_tol` was not selected by dev evolution (`phi_g1_fast_esc` had `rollback_drop_tol=0.0`).
   - Objective A: `COMPOSITIONAL_REUSE` drops to `0.667` on `SIMULTANEOUS_DUAL_REGIME` and `0.800` on `GRADUAL_SHIFT` / `ALTERNATING_DISTRACTORS` under `K=6`.
   - Objective B: High compute cost on unsolvable traps (`36k–51k` ops) and assumption of integer-valued coefficients + polynomial basis (no rational/nonlinear noise models or >2 simultaneous unseen terms).
   - Objective C: Backward peeling requires explicitly declared operator inverses; non-invertible outer operators cannot be peeled backward.
   - Objective H10: `0` unaffiliated external replications.
10. **What is the next experiment most likely to falsify the strongest current claim?**
    - **Adversarial Small-Amplitude Structured Mismatch Attack on Objective B (`H3` Soundness):** Inject a deterministic non-algebraic perturbation whose visible amplitude stays *inside* the calibrated bound (`±6`, e.g., `c1*F1 + c2*(sum*max)^2 + 5*parity(x)`) so it mimics bounded noise on visible examples while being systematically biased on shifted OOD inputs — testing whether residual autocorrelation / OOD structural probing can reject small-amplitude systematic bias without losing genuine bounded-noise recall!
    - **Trap-Heavy Non-Stationary Stream for Objective D (`H7`):** Test a stream with high trap density (`30–50%` unsolvable traps) + online in-step escalation/rollback to determine decisively whether third-order meta-adaptation genuinely surpasses `STATIC_BEST_ARM` (`FROZEN_RESID2_L2`).
