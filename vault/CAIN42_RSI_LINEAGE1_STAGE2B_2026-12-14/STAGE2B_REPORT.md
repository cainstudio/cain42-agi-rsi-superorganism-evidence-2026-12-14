# CAIN-42 — RSI-LINEAGE-1 · Stage 2b

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Base freeze:** `c5bf46b8a` · **Stage 2a amended** before the run (evaluator, mechanisms, seeds, T5/P4)
**External replications:** `0` · **Model calls:** `0`
**Verdict:** **`NOT_SUPPORTED`**
**Secondary label:** `TASK_SELECTION_DEV_PROTECTED_SHIFT`

---

## Executive summary

The run executed within the declared ceiling: G0 discovery `90,374,400` charged ops, G1/G2
`5.2–5.4M` each, ceiling `100,000,000` per generation. Two lineages × G0–G2 completed.

It produced a clear negative.

- The static baseline `REL2` solves **0.625** of the 64 protected tasks.
- Dev-selected discovery picks `R1+B7+B7` (guard 0), which solves **1.000** on dev and **0.125**
  on protected, with a **0.375 false-commit rate** — worse than the baseline.
- No generation improves: `G1` at best reaches `0.5`, `G2` regresses to `0.125`, and neither
  beats the baseline.
- The withheld family `RING_40_80`: discovered `0.0` vs baseline `1.0`.

**This is no gain and a failed dev→protected transfer, not a compute artifact.** The dev families
(TRAIN+VALID) do not represent the protected TEST families (RING/XOR/piecewise). The discovery
objective selected a mechanism that overfits dev.

The runner first labelled this `COMPUTE_ARTIFACT`; that label was wrong because the gain is
negative, not positive-but-too-expensive. The corrected decision is `NOT_SUPPORTED`, recorded in
`STAGE2B_RESULTS.json["decision"]` with the previous label preserved.

---

## 1. Stage 2a amendment (disclosed)

The frozen evaluator `cain/rsi_bench_v1/bench.py` was absent from `c5bf46b8a` and from all git
history. It was reconstructed on the frozen synth modules and pinned:

- evaluator SHA-256: `0ae87e96e9a0ebce533b70e7187404912037eb1653184e9562d9badb9547c6d8`
- `G0`/`REL2`, `C`, and `R1` reproduce the frozen `G0_STACK` numbers exactly on train,
  validation, and dev.
- `B7` decisions reproduce exactly; dev cost differs by `+2.08` labels and `+4.17` ops.
  Disclosed in `STAGE2A_AMENDMENT.md` and `G0_MANIFEST.json`.

Mechanism map: M1→R1, M2→C, M3→B7, M4→REFUSE, M5→C, M6→REL2.

Seeds: `RUN_FREEZE` dev `99901–99906` and the 12 protected seeds only. The conflicting
`81001–81008`/`82001–82008` split seeds were not used.

T5/P4: T5 is a declared held-out slot with **no current claim**; P4 is evaluated on the withheld
family `RING_40_80`.

---

## 2. Results (64 protected tasks)

| arm | solve | false | abstain | ops/task |
|---|---:|---:|---:|---:|
| `G0_BASELINE` (REL2) | **0.625** | 0.125 | 0.250 | 765 |
| `DISCOVERED` (R1+B7+B7) | 0.125 | 0.375 | 0.500 | 1,013 |
| `ABLATION` (no first mechanism) | 0.125 | 0.125 | 0.750 | 437 |
| `HUMAN_BEST` | **0.750** | 0.125 | 0.125 | 987 |
| `RANDOM_MECHANISM` | 0.625 | 0.250 | 0.125 | 890 |
| `ORACLE` (best on protected) | **0.750** | 0.125 | 0.125 | 965 |
| Withheld `RING_40_80` (discovered) | 0.000 | — | — | — |
| Withheld `RING_40_80` (baseline) | **1.000** | — | — | — |
| Coincident control | 1.000 | **0.000** | 0.000 | 552 |
| Union control | 1.000 | **0.000** | 0.000 | 354 |

Lineages:

| lineage | G1 | G2 |
|---|---:|---:|
| A from G0 | 0.125 | 0.125 |
| B from HUMAN_BEST | 0.500 | 0.125 |

---

## 3. Endpoints

| endpoint | value | result |
|---|---:|---|
| P1 protected gain | `−0.500` | **FAIL** |
| P1 ops ratio | `1.323×` | fail (≤1.25) |
| P2 ablation drop | `0.000` | **FAIL** |
| P3 G1 / G2 | `0.500 / 0.125` | raw pass, **not meaningful** |
| P4 withheld gain | `−1.000` | **FAIL** |
| P5 coincident false | `0.000` | PASS |
| P5 union false | `0.000` | PASS |

P3's raw comparison is misleading: G0's successor is worse than the baseline, so G1 trivially
beats it, and G2 regresses. Neither G1 nor G2 beats the baseline `0.625`. There is no compounding.

---

## 4. Why it failed

1. **Dev/protected shift.** Dev is TRAIN+VALID (`TAIL_*`, `BAND_*`, `UNION_SAME`, `INTER_SAME`,
   `HEAD_ONLY`, `DIFF_*`, `SUM_*`, `PROD_*`, `RATIO_*`). Protected is `RING_*`, `XOR_*`,
   `PIECEWISE`, `TAIL_LEN_64`, `COINCIDENT_WIDE`, `OFF_CHECKER`. These are structurally
   different families. Dev solve `1.0` did not transfer.
2. **Selection objective.** The chosen policy `R1+B7+B7` is cheap and exact on dev, but commits
   falsely on protected (0.375). The static `REL2` baseline generalizes better.
3. **Inheritance does not help.** G1/G2 local search stays in the same dev-selected basin; it
   cannot recover the baseline, let alone exceed it.

This is the benchmark construction problem the Stage 1 protocol was meant to prevent: the dev
split is family-disjoint from protected, but **not representative** of it.

---

## 5. Compute

| generation | charged ops | ceiling |
|---|---:|---:|
| G0 discovery (192 policies) | 90,374,400 | 100,000,000 |
| G1 lineage A / B | 5,162,400 / 5,401,344 | 100,000,000 |
| G2 lineage A / B | 5,220,864 / 5,378,496 | 100,000,000 |

All generations under the ceiling. No hidden compute.

---

## 6. Verification and seals

- Zero-CAIN verifier: `verify_stage2b_offline.py` (recomputes endpoints, decision, budget, Merkle).
- Evaluator pinned in `G0_MANIFEST.json`; refreeze record `STAGE2A_REFREEZE.json`
  (protected task commitment `eee49817…`).
- RFC-3161: **not obtained** for the refreeze; the run preceded the refreeze file. Ordering is
  not proven. Disclosed.
- External replications: `0`.

---

## 7. What this establishes and what it does not

**Establishes:** the Stage 2b pipeline runs within the declared ceiling; the amended evaluator
reproduces the frozen G0 baseline; the dev→protected selection fails; the negative is recorded,
not rescued.

**Does not establish:** second-order RSI, first-order gain, AGI, Level E, or external replication.

---

## 8. Exact next objective

**RSI-LINEAGE-2 — representative dev and shift-robust selection.**

1. Rebuild dev so it contains at least one family from each protected tier (stratified by family
   structure), not just the easy TRAIN+VALID families.
2. Add a **family-shift penalty** to the selection objective: require the candidate to pass a
   held-out *family* before it is eligible.
3. Keep the same protected seeds and compute ceilings; pre-register before the run.
4. Test whether `REL2` plus a family-aware selector beats the `0.625` baseline at ≤1.25× ops.
5. If it fails again, the conclusion is that the mechanism space is not the bottleneck; the
   selection/benchmark design is.

Do not expand the mechanism space before the dev/protected representativeness problem is fixed.
