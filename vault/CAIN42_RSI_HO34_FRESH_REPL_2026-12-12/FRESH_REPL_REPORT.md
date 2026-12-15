# RSI-HO-34 — P32 + CALIBRATED EVALUATOR REPLICATES ON FRESH SEEDS (TRUE 1.000, 0 FP)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-34-FRESH-REPLICATION`
**Verdict:** **`REPLICATED`**
**Evidence:** `FRESH_REPL_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho34_fresh_replication`

## 1. Question

HO-33 showed P32+UNION reaches true 0.958 / 0 FP on HO-31's seed set — the set
where the 16.7% recall defect was *discovered*, so it may be seed-specific. This
replicates the full 2×2 (catalog × evaluator) on **16 fresh seeds (96 tasks)**
under HO-32's superset truth.

## 2. Pre-registered gates — all pass

| gate | rule | outcome |
|---|---|---|
| R1 | defects(P32) < defects(P4) | **PASS** (17 → 0) |
| R2 | true(P32,UNION) ≥ true(P4,UNION) + 5 pp @51.2k | **PASS** (+15.6 pp) |
| R3 | UNION gap = 0 under P32, every budget | **PASS** |
| R4 | UNION FP = 0 under P32, every budget | **PASS** |

**Verdict `REPLICATED`.**

## 3. Result

**Recall defects: P4 = 17/96 (17.7 %), P32 = 0/96 (0 %).** The 17.7 % rate matches
the 16.7 % seen on HO-31's set — the defect is a **structural property of the
calibrated depth-4 family**, not a seed fluke.

| catalog × evaluator | true @12.8k | true @51.2k | gap @51.2k | FP @51.2k |
|---|---:|---:|---:|---:|
| P4 + OLD | 0.427 | 0.760 | +0.094 | 9 |
| P4 + UNION | 0.458 | 0.844 | 0.000 | 0 |
| P32 + OLD | 0.448 | 0.917 | +0.083 | 8 |
| **P32 + UNION** | **0.510** | **1.000** | **0.000** | **0** |

## 4. Findings

- **P=32 removes every recall defect on fresh seeds** (17→0).
- **P32 + UNION reaches true 1.000 at 51.2k with gap 0 and FP 0** — +15.6 pp over
  P4+UNION and **+24 pp** over the P4+OLD baseline (0.760 → 1.000).
- The benefit holds across budgets, not just at the ceiling (@12.8k: 0.458 → 0.510).
- **P32 + OLD is still unsafe** (FP 8, gap 0.083): the catalog fix must be paired
  with the calibrated evaluator. Catalog recall and evaluator calibration are
  **complementary, not substitutable** — now replicated.

## 5. What genuinely improved

On the calibrated depth-4 family, the **P32-catalog + UNION-battery** architecture
recovers full identifiable-task capability (1.000 true) with zero false accepts,
versus 0.760 with 9 false accepts for the production P4+OLD baseline. This is a
**bounded, reproduced capability-per-operation improvement** on a synthetic DSL
family — it is not a general-capability or AGI claim.

## 6. Compute (honest)

2 catalog builds (2,411 / 2,708); 96 tasks × 2 catalogs × 4 budgets × 2 arms =
**1,536 solver runs** + superset-truth defect checks. Single core, minutes. All
charged.

## 7. Honest limits

- 96 tasks, 16 seeds, one depth-4 family; DSL only.
- true=1.000 is a ceiling — the family is solvable at 51.2k budget; the meaningful
  comparison is the ≫0 baseline, and the mid-budget deltas.
- Pooled counts (17 defects) have wide CIs but the change (17→0) is unambiguous.
- Internal evaluation; **external replication = 0**.

## 8. Exact next objective — HO-35

**Stress the combination out-of-family.** Apply P32+UNION to (a) the random
depth-4 family (HO-25c seeds) and (b) a deeper family (depth-5) to test whether
the recall repair + calibrated evaluator generalizes beyond the calibrated
depth-4 family, or whether 1.000 is family-specific. Preregister: P32 reduces
defects and UNION keeps gap 0 / FP 0 on both; falsifier: a family where P32 leaves
defects or UNION gains false accepts.
