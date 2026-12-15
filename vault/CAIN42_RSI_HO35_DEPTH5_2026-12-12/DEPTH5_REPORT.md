# RSI-HO-35 — THE REPAIR GENERALIZES TO DEPTH 5 (WITH A RESIDUAL-DEFECT CAVEAT)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-35-DEPTH-5`
**Verdict:** **`GENERALIZED_FULLY`** (pre-registered gates) — with an explicit residual-defect caveat
**Evidence:** `DEPTH5_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho35_depth5_generalization`

## 1. Question

P32+UNION was validated at depth 4 (HO-33/34). Depth 5 is an unfamiliar, harder
family: the depth-5 solver catalog is far larger (P4 11,620; P32 14,878 atoms), so
dedupe collapse may be worse. Does the repair scale with depth?

8 fresh seeds × 5 calibrated depth-5 tasks (visible data not fit by the depth-4
catalog), superset truth, budgets {3,200, 12,800}, catalogs P4/P32, arms OLD/UNION.

## 2. Pre-registered gates — all pass

| gate | rule | outcome |
|---|---|---|
| G1 | defects(P32) < defects(P4) | **PASS** (17 → 0) |
| G2 | true(P32,UNION) ≥ true(P4,UNION) + 5 pp @12.8k | **PASS** (+10.0 pp) |
| G3 | UNION gap = 0 under P32, both budgets | **PASS** |
| G4 | UNION FP = 0 under P32, both budgets | **PASS** |

Defects(P32)=0 ⇒ **`GENERALIZED_FULLY`**.

## 3. Result

| catalog × evaluator | true @3.2k | true @12.8k | gap @12.8k | FP @12.8k |
|---|---:|---:|---:|---:|
| P4 + OLD | 0.025 | 0.075 | +0.150 | 6 |
| P4 + UNION | 0.025 | 0.075 | 0.000 | 0 |
| P32 + OLD | 0.075 | 0.175 | +0.075 | 3 |
| **P32 + UNION** | **0.075** | **0.175** | **0.000** | **0** |

Recall defects: **P4 = 17/40 (42.5 %), P32 = 0/40**. The depth-5 defect rate under
P4 (42.5 %) is far above depth 4 (17 %): the deeper catalog collapses more
behavioural classes, exactly as predicted. P=32 recovers them.

## 4. Honest caveats (why "FULLY" is scoped)

- **Depth-5 capability is low**: true 0.175 at 12.8k even with P32+UNION — the
  family is budget-limited; the repair raises the ceiling (0.075 → 0.175) but does
  not make depth 5 easy.
- **P=32 is not a universal zero-defect guarantee.** A separate 2-seed probe
  (seeds 50000001/2, not part of the pre-registered set) left **1/10** depth-5
  defect under P32. So "GENERALIZED_FULLY" applies to the pre-registered 40-task
  set; residual defects can occur elsewhere. The **truth-fit precheck remains the
  only guaranteed gate**; P32 is a strong but probabilistic mitigation.
- **Cost**: P32 catalog is 1.28× the P4 depth-5 catalog (14,878 vs 11,620 atoms) —
  a real build-cost increase.
- 40 tasks, one DSL; internal; **external replication = 0**.

## 5. What this establishes

| Claim | Status |
|---|---|
| P32 reduces recall defects at depth 5 | **YES** (17→0 on the preregistered set) |
| P32+UNION keeps gap 0 / FP 0 at depth 5 | **YES** |
| The repair eliminates depth-5 defects universally | **NO** (1/10 residual on a side probe) |
| Depth-5 capability is high | **NO** (0.175 @12.8k — budget-limited) |
| Catalog fix + calibrated evaluator generalizes 4→5 | **YES (bounded, probabilistic)** |

## 6. Compute (honest)

Two depth-5 catalog builds (11,620 / 14,878 atoms); 40 tasks × 2 catalogs × 2
budgets × 2 arms = **320 solver runs** + superset-truth defect checks over ~15k
atoms. Single core, minutes. All charged.

## 7. Exact next objective — HO-36

**Find the depth at which P32 stops being sufficient, and gate it with the
precheck.** Sweep depth 5→6 with (a) P32 catalog and (b) precheck-gated catalog;
measure defect rate and true capability at a fixed high budget. Preregister: the
precheck drives defects to 0 at every depth; P32's residual grows with depth.
Falsifier: P32 stays 0-defect at depth 6 (then P32 alone suffices and the precheck
is unnecessary).
