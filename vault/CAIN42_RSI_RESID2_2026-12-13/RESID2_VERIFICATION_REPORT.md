# CAIN-42 `RSI-RESID-2` — Independent Verification & Reproducibility Report

**Organization:** FIRME AI CORPORATION  
**Standing Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**Independent Offline Verifier:** `CAIN42_RSI_RESID2_2026-12-13/verify_resid2_offline.py` (zero `cain/` imports, pure Python 3 stdlib + OpenSSL Ed25519)

---

## 1. Verification Summary

- **Preregistration & Timestamp Integrity:** `RESID2_PREREGISTRATION.json` SHA-256 (`326df56674f0d09b...`) verified identical across `RESID2_PREREG_TS.json` (RFC-3161 Sectigo verified `True`) and `RESID2_RAW_RESULTS.json`.
- **Source Code Hash Attribution:** All 7 source modules in `cain/resid2/` verified bit-for-bit against frozen preregistration `code_hashes`.
- **Leakage Audit:** AST inspection of `ProtectedTaskView` in `cain/resid2/core.py` confirmed zero `hidden_eval` attributes.
- **Full Independent Program Replay:**
  - Objective B: **`128 / 128`** accepted algebraic/noisy programs replayed against `visible` (independently recomputing `ResidualCertificate` inlier count, max inlier residual, and `exact` mode consistency) and shifted `hidden_eval` → **`0` false positives**.
  - Objective C: **`283`** accepted typed combinator pipelines statically type-checked across `INT`/`SEQ`/`TREE` (`93` exported tasks replayed against shifted `hidden_eval`) → **`0` invalid compositions, `0` false positives**.
- **Statistical & Compute Ledger Audit:** All **`8 / 8`** paired sign tests + Holm-Bonferroni adjustments independently recomputed; total charged ops (`94,610,978`) verified equal to component breakdown sum; all op floors verified.
- **Cryptographic Seal:** RFC-6962 Merkle manifest + internal Ed25519 signature verified locally (note: cryptographic seal proves integrity of recorded evidence at sealing time, NOT scientific truth and NOT external review).

## 2. Adversarial Tamper Self-Test Results (`10 / 10` Caught)

| Test ID | Attack Vector | Caught |
|---|---|---|
| `T1_MODIFIED_SOURCE_HASH` | Modified recorded source hash in preregistration | ✅ Caught |
| `T2_MODIFIED_TASK_DATA` | Altered `hidden_eval` output in `RESID2_TASKS_EXPORT.json` | ✅ Caught |
| `T3_HIDDEN_EVAL_LEAKAGE` | Injected hidden-evaluation leakage marker | ✅ Caught |
| `T4_FALSIFIED_OP_COUNTS` | Under-reported Objective B `ops = 12` below basis floor | ✅ Caught |
| `T5_ALTERED_RESIDUAL_CERT` | Forged `model_mode="exact"` on noisy accepted model | ✅ Caught |
| `T6_FORGED_SUCCESS_FLAG` | Flipped `solved: False -> True` on failing `EXACT_RESID1` row | ✅ Caught |
| `T7_MODIFIED_STATS_RESULT` | Forged `p_holm = 1e-99` in `RESID2_STATISTICS.json` | ✅ Caught |
| `T8_FALSIFIED_REPLICATION_META` | Forged `external_replications = 1` without attestation | ✅ Caught |
| `T9_INVALID_TYPED_COMPOSITION` | Injected `SEQ` op `rev` into accepted `TREE_REWRITE` pipeline | ✅ Caught |
| `T10_MODIFIED_PREREG_POST_FREEZE` | 1-byte post-freeze edit to `RESID2_PREREGISTRATION.json` | ✅ Caught |

## 3. Distinction Between Internal Reproduction, Verification, and External Replication

- **Internal reproduction:** Executed via `python3 -I reproduce_resid2/reproduce_resid2.py --quick` (frozen drand seeds and `--fresh-seed 20261214`).
- **Independent verification:** Executed via `python3 -I verify_resid2_offline.py` (clean-room stdlib implementation importing zero CAIN modules).
- **Unaffiliated external replication:** **`0` completed.** Gate `H10` explicitly remains `FAIL` until an unaffiliated third party executes the standalone kit on an independent machine.
