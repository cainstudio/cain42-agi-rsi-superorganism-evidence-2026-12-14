# RSI-HO-7 COLD-START SELECTOR — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** `COLDSTART_SELECTOR_NOT_SUPPORTED` (strict preregistered rule)
**Integrity:** PASS (standalone verifier, RFC-3161, frozen hashes, 24 seeds × 5 arms, 0 FP)

## 1. What was tested

HO-6 failed because it selected successors by **zero-shot** solve on a new
8-task family where every candidate was at the floor. This experiment replaces
that measurement with **cold-start live adaptation**: every candidate starts from
the same empty mechanism (`M0`) and adapts directly on fresh
`combinatorial_number_theory` tasks for 3 generations. The candidate with the
highest held-out adaptation solve is selected (ties: lower meta-ops, then name).

Development selection board (6 seeds):

| Candidate | Cold-start final | Gain | Levers | Meta ops |
|---|---:|---:|---:|---:|
| L4_M1_EIG | 0.9167 | +0.3750 | 4.67 | 16,469 |
| **L4_M2_CURRICULUM_RACING** | **0.9167** | **+0.3750** | **4.67** | **16,308** |
| L4_M3_THOMPSON | 0.9167 | +0.3750 | 4.67 | 16,342 |
| L2_Q0 | 0.5625 | +0.2708 | 2.17 | 8,580 |
| L3_Q1 | 0.1667 | +0.0625 | 1.00 | 7,100 |
| L4_V4_SPECIALIST | 0.0833 | +0.0833 | 0.50 | 2,925 |

M2 wins the tie-break. This is the exact opposite of HO-6's zero-shot ranking,
where the V4 specialist beat Q1 and the V5 architectures were at the floor.

## 2. Confirmatory result (24 fresh drand seeds, 5 untouched domains)

| Arm | Unseen 5-domain solve | Levers | Full ops | Cap / 10k ops | FP |
|---|---:|---:|---:|---:|---:|
| **COLDSTART_SELECTED (M2)** | **0.7788** | 4.92 | 30,054 | **0.2775** | 0 |
| LEVEL3_STATIC_Q1 | 0.3591 | 2.46 | 23,115 | 0.1538 | 0 |
| LEVEL2_STATIC_Q0 | 0.4325 | 1.92 | 28,091 | 0.1563 | 0 |
| HO6_SELECTED (V4 specialist) | 0.2252 | 1.67 | 21,900 | 0.1036 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3611 | 0.00 | 25,787 | 0.1420 | 0 |

Paired contrasts (Holm, 24 seeds):

| Contrast | Mean | 95% CI | Holm p |
|---|---:|---|---:|
| M2 − Q1 | **+0.4196** | [+0.3165, +0.5227] | ≈0 |
| M2 − HO6-selected | **+0.5536** | [+0.4807, +0.6265] | ≈0 |
| M2 − Q0 | **+0.3462** | [+0.2730, +0.4195] | ≈0 |

## 3. Why the verdict is still NOT_SUPPORTED

The primary capability endpoint passes decisively, but the preregistered compute
gate fails: M2 uses **1.300×** the full ops of Q1 (30,054 vs 23,115), above the
frozen **≤1.10×** threshold.

The extra cost is **evaluation ops** (12,846 vs 6,248); meta ops are essentially
equal (17,208 vs 16,867). M2 keeps more levers active and therefore tries more
candidate mechanisms per task.

Important nuance: M2 is **more capable per unit of compute** (0.2775 vs 0.1538
per 10k ops, **1.80×**). The gate measures *total* ops, not capability per op.
Both facts are true and are reported separately.

## 4. Lever-cap pilot (does pruning fix the compute gap?)

Adapt M2, then evaluate the same mechanism with a cap on active levers
(4 seeds, 5 untouched domains, eval ops only):

| Variant | Solve | Eval ops | Levers |
|---|---:|---:|---:|
| full | 0.8214 | 10,743 | 4.75 |
| cap4 | 0.7798 | 10,762 | 4.00 |
| cap5 | 0.8036 | 10,714 | 4.50 |
| cap3 (canonical) | 0.2917 | 5,935 | 3.00 |
| rev3 | 0.6607 | 11,634 | 3.00 |

Cap4 retains ~95% of capability but **not** the ops saving; cap3 cuts ops but
collapses capability. **Lever pruning is not a compute fix.**

## 5. Exact boundary and next experiment

- **Solved:** the selection failure in **capability** terms. A cold-start
  adaptation signal picks M2, which beats Q1 by +0.42 and the HO-6 choice by
  +0.55 on five untouched domains, with zero false positives.
- **Not solved:** the **total-ops** gate. M2 costs 1.30× Q1, and pruning does not
  recover the budget.
- **Next experiment (preregistered design, not run): equal-total-ops control.**
  Give Q1 the same ~30k ops as M2 (e.g., 4 generations or a larger per-task
  budget) and compare. If M2 still wins at matched total ops, the architecture
  is genuinely superior rather than compute-bought. If Q1 catches up, the gain
  is a compute effect and the cold-start selector must be re-scoped to
  capability-per-op.

## 6. Evidence

- `RSI_HO7_COLDSTART_PREREGISTRATION.json` + Sectigo `.tsr`
- `RSI_HO7_COLDSTART_RESULTS.json` (24 seeds × 5 arms raw rows)
- `RSI_HO7_COLDSTART_VERIFICATION.json` (standalone verifier, integrity PASS)
- `HO7_COLDSTART_PILOT.json`, `HO7_LEVERCAP_PILOT.json`
- `verify_ho7_coldstart.py` (zero CAIN imports)

External replications: **0**. The 1.10× threshold was **not** lowered.
