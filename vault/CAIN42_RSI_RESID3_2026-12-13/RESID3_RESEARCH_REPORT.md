# CAIN-42 RSI-RESID-3 — Research Report

**Organization:** FIRME AI CORPORATION
**System:** CAIN-42 AGI–RSI Superorganism
**Mission:** `RSI-RESID-3` (parent `RSI-RESID-2`, commit `7711f0e79`)
**Standing status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Prereg payload:** `21fb6d3adf76d61403dc301c9f7b9aec9ea647c0aaa4164e2ee2dcbca28dd007`
**Branch:** `rsi-resid-3` · **External replications:** `0` · **Model calls:** `0`

---

## Executive summary

RESID-3 was deliberately narrowed to the two decisive unresolved gaps: the **static-best-arm ceiling** (H1) and **adversarial residual soundness** (H2). H3–H7 were not re-run; they are marked NOT TESTED or predecessor-only, not reported as new evidence.

- **H1: FAIL — the static-best-arm ceiling was not defeated.** A minimal in-step exact→noise fallback controller (`V3_INSTEP`) matched the static noise-robust arm's solve rate exactly (`0.8529` vs `0.8529`) but used **14% more operations** (`12,846` vs `11,262` per step) and lost efficiency on **16/16 paired seeds**. The failure diagnosis is architectural: the static noise-robust arm is already **cheap on clean phases** (`P1` 489 ops, `P6` 120 ops, `P8` 728 ops). The assumed "adaptation lag" does not exist on this stream; the gap is solve-rate on Lineage B/trap tasks, not routing cost.
- **H2: PASS (bounded).** A structural residual audit detected **36/40 (90%)** adversarial mismatches at a **10.2%** clean false-rejection rate. It detected **16/20** zero-mean balanced-parity traps that the RESID-2 certificate accepted **20/20**, and **20/20** feature-dependent traps. This is a real soundness improvement; it is not a proof of semantic correctness.
- **H3–H5: NOT TESTED this cycle.** Multi-regime memory, residual efficiency, and inverse-free typed recursion were not re-run. Predecessor evidence is not a new RESID-3 result.
- **H6: PARTIAL / INCONCLUSIVE.** The predecessor's H7 remained partial (static L2 retained a 1-task edge). This cycle did not improve the meta-meta mechanism; the H1 failure blocks a third-order claim.
- **H7: PARTIAL (predecessor-only).** Positive and negative transfer were previously demonstrated; no new lineage experiment was run here.
- **H8: PASS.** H1 `14.95M` charged ops + H2 audit estimate `<0.1M`; below the `200M` cap.
- **H9: PASS.** Zero-CAIN verifier recomputes aggregates/gates and catches 4/4 tamper tests.
- **H10: FAIL (`0`).** No unaffiliated external replication.

No successor is promoted. No scientific status changes.

---

## 1. Frontier audit

- Verified `7711f0e79` on branch `rsi-resid-2`.
- Ran the RESID-2 standalone kit: **bit-for-bit match** in `111.86 s`:
  - Obj A `0.9185`; Obj B `128/128`; Obj C `1.0/1.0/1.0`; Obj D `0.8064` meta vs `0.8206` static; Obj E `0.8081` inherited vs `0.6842` cold; soundness `0/272`.
- Confirmed the H7 gap: static L2 `0.9143` solve at `11,716` ops vs meta `0.8857` at `9,917` — 1 task of 35, 18% higher static cost.
- Audited the failure cases: simultaneous dual `0.667`, gradual `0.800`, alternating `0.800` at `K=6`; high-cost residual traps `36k–51k` ops; declared-inverse dependency in typed backward peeling.

---

## 2. H1 — Static-best-arm falsification

**Stream:** new 42-step, 8-phase stream (`P1_CLEAN_A`, `P2_TRAPS`, `P3_NOISY`, `P4_SHIFT_B`, `P5_SIMULTANEOUS`, `P6_GRADUAL`, `P7_SURPRISE`, `P8_RETURN`), shared promoted pool, no compositional memory. 16 new seeds.

| controller | solve | ops/step | efficiency |
|---|---:|---:|---:|
| `STATIC_NOISE` | **0.8529** | **11,262** | **0.7628** |
| `STATIC_EXACT` | 0.6471 | 3,378 | 0.6200 |
| `V3_INSTEP` (exact→noise) | 0.8529 | 12,846 | 0.7502 |

Paired efficiency: `V3_INSTEP` **0 wins, 16 losses** vs `STATIC_NOISE`.

**Diagnosis:** per-phase ops show the static noise-robust arm is already cheap on clean phases:

| phase | static ops | V3 ops |
|---|---:|---:|
| P1_CLEAN_A | 489 | 481 |
| P6_GRADUAL | 121 | 118 |
| P8_RETURN | 728 | 722 |
| P3_NOISY | 23,341 | 26,610 |
| P7_SURPRISE | 20,632 | 24,512 |

The in-step fallback adds a cheap exact probe on noisy/trap steps without solving any task the static arm misses. The static ceiling is **architectural under this solver family**: `NOISE_ROBUST` is a near-universal solver and its clean-phase cost is already low. The RESID-2 gap is a **solve-rate gap on Lineage B/traps**, not an adaptation-lag or clean-phase waste problem.

**Limitation:** this is a component-level falsification (mode routing), not a full `ADAPTIVE_META_POLICY_EVOLUTION_V3`. The stream has no compositional memory; the static arm here is a fixed mode, not the full RESID-2 memory controller. It tests the causal hypothesis "in-step fallback beats static noise-robust", and that hypothesis is false.

---

## 3. H2 — Structural residual soundness

**Adversaries:** zero-mean balanced parity `±5*(2*parity−1)` and feature-dependent residual `2*len`, both inside the RESID-2 `±8` bound. 20 seeds each. Clean false-rejection measured on 499 hidden-correct solver candidates.

| metric | value |
|---|---:|
| traps detected | **36/40 (90.0%)** |
| balanced-parity detected | 16/20 (80%) |
| feature-dependent detected | 20/20 (100%) |
| RESID-2 certificate detected | 20/40 (50%) |
| clean false rejections | 51/499 (10.2%) |
| preregistered thresholds | detect ≥80%, FRR ≤15%, audit > certificate |

The certificate accepts all 20 balanced-parity traps because the residual is zero-mean and `|r|≤5`; the audit rejects 16/20 using residual-regression t-statistics and matched-pair parity contrasts. Feature traps are rejected 20/20 via residual-feature dependence and modular structure.

**Limitations:** 4/20 parity traps remain undetected at 10.2% FRR; this is a statistical detector, not a proof. Thresholds were dev-calibrated and frozen; the confirm uses new trap/clean seeds.

---

## 4. Gate table

| Gate | Status | Evidence |
|---|---|---|
| **H1** Adaptive superiority | **FAIL** | V3 matches static solve but loses efficiency 0–16; static already cheap on clean phases. |
| **H2** Adversarial soundness | **PASS (bounded)** | 36/40 detection, 10.2% FRR, 16/20 balanced-parity traps the certificate accepts. |
| **H3** Multi-regime intelligence | **NOT TESTED** | No new simultaneous/gradual experiment; predecessor `0.667/0.800/0.800`. |
| **H4** Residual efficiency | **NOT TESTED** | No new trap-cost experiment; predecessor `36k–51k` ops remains. |
| **H5** Inverse-free typed recursion | **NOT TESTED** | No new non-invertible domain experiment. |
| **H6** Third-order causal validation | **PARTIAL / INCONCLUSIVE** | Predecessor H7 partial; H1 failure blocks a stronger claim. |
| **H7** Cross-generational transfer | **PARTIAL (predecessor-only)** | Prior positive/negative transfer; no fresh lineage in this cycle. |
| **H8** Computational efficiency | **PASS** | `14.95M` H1 + `<0.1M` H2 audit, below `200M`. |
| **H9** Independent verification | **PASS** | Zero-CAIN verifier; 4/4 tamper tests. |
| **H10** External replication | **FAIL (`0`)** | No unaffiliated execution. |

---

## 5. Direct answers

1. **Did the evolved controller defeat the static-best-arm ceiling?** **No.** The in-step fallback matched solve and lost efficiency on every paired seed.
2. **Did it outperform static/adaptive controls under unseen shifts?** **No** for the tested routing hypothesis. It tied static solve and lost cost.
3. **Did the soundness engine detect structured mismatches inside bounds?** **Yes, partially:** 90% overall, including 16/20 zero-mean parity traps the certificate accepted.
4. **Did it preserve useful models while rejecting adversarial approximations?** **Mostly:** 89.8% clean acceptance, 90% trap detection; 4 parity traps and 51 clean candidates are errors.
5. **Did multi-regime memory resolve simultaneous/gradual failures?** **Not tested in this cycle.**
6. **Did residual discovery become materially more efficient?** **Not tested.**
7. **Did typed recursion work without declared inverses?** **Not tested.**
8. **Did the system demonstrate causal third-order policy evolution?** **No.** H1 failed and H6 remains partial/inconclusive.
9. **Did improvements transfer to fresh lineages?** **Not tested here;** predecessor transfer remains partial.
10. **Was unaffiliated external replication completed?** **No. Count remains 0.**

---

## 6. Strongest demonstrated architecture and next experiment

The strongest *new* mechanism in this cycle is the **structural residual audit** (H2): residual-regression t-statistics + matched-parity contrasts detect 16/20 zero-mean traps the magnitude certificate accepts, at 10.2% false rejection. The strongest *predecessor* architecture remains RESID-2's compositional-reuse memory + noise-robust residual solver.

**Most decisive next experiment:** attack the **solve-rate** source of the static gap, not routing. Build a **Lineage-B/trap specialist library** with in-step acquisition and test whether it solves the 1–2 tasks static misses at equal ops. In parallel, extend the H2 audit with **active paired probes** to close the 4/20 parity misses, and run the deferred H3/H5 experiments under separate preregistrations.

No claim of third-order RSI, AGI, or Level E is made. External replication remains zero.

---

## 7. Evidence index

`RESID3_PREREGISTRATION.json`, `RESID3_RAW_RESULTS.json`, `RESID3_STATISTICS.json`, `RESID3_RESULTS.csv`, `RESID3_FAILURE_REGISTER.json`, `RESID3_SOUNDNESS_REPORT.json`, `RESID3_META_EVOLUTION_REPORT.json`, `RESID3_MULTI_REGIME_REPORT.json`, `RESID3_TYPED_RECURSION_REPORT.json`, `RESID3_LINEAGE_TRANSFER.json`, `RESID3_COMPUTE_LEDGER.json`, `RESID3_VERIFICATION_REPORT.md`, `RESID3_PUBLICATION_LOG.json`, `verify_resid3_offline.py`, `reproduce_resid3/`.
