# CAIN-42 EVOLUTION REPORT — RSI-HO-15

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `a143b88c1`
**Evidence package:** `CAIN42_RSI_HO15_PRIMITIVES_2026-12-12/`
**Frozen verdict:** `PRIMITIVE_CONSTRUCTION_SUPPORTED` · `POLICY_NOT_SUPERIOR`

---

## 1. The limitation targeted

HO-14 showed that hand-added depth-3 primitives break the representation
ceiling. It left the invention question open: the atoms were given by us. HO-15
gives the engine a small base DSL and asks it to **construct** the atoms as
depth-2 compositions, on tasks deliberately calibrated so that no base-catalog
program can fit them.

## 2. What was built

- `atom_dsl.py`: a 10-op base DSL, a behavioral-deduped depth-2 atom catalog
  (71 atoms), a DSL search, and a **visible-split calibration** that keeps only
  tasks no base-catalog program fits (`hidden_eval` never consulted).
- `phase_rsi_ho15.py`: preregistered two-budget study (800/400 ops), 24 dev and
  24 disjoint held-out seeds, arms `V4_ALL`, `BASE`, `DSL_STRUCT`,
  `DSL_RANDOM`.
- `verify_ho15.py`: standalone recomputation of every mean, contrast, gate and
  the false-positive total; 2/2 tamper mutations detected.

## 3. Raw results

### 3.1 800 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| frozen v4 | 0.0347 | 0.0556 | 3457 |
| BASE (10 atoms) | **0.0000** | **0.0000** | 1436 |
| DSL constructed (structured) | **0.8924** | **0.9479** | 5410 |
| DSL constructed (random) | 0.9410 | 0.9340 | 4856 |

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| DSL − BASE (dev) | **+0.8924** | [0.8477, 0.9370] | 24/0/0 |
| DSL − BASE (held) | **+0.9479** | [0.9208, 0.9750] | 24/0/0 |
| DSL − BASE (400 ops) | **+0.4306** | [0.3834, 0.4777] | 24/0/0 |
| structured − random | −0.0486 | [−0.0983, 0.0011] | 4/8/12 |

### 3.2 400 ops

| arm | dev | dev ops/task |
|---|---:|---:|
| frozen v4 | 0.0347 | 3276 |
| BASE | 0.0000 | 1436 |
| DSL structured | 0.4306 | 3803 |
| DSL random | 0.4931 | 3584 |

## 4. Gates

| gate | outcome |
|---|---|
| H1 BASE floor ≤0.05 | PASS (0.0000) |
| H2 construction ≥0.70 and ≥BASE+0.50 | PASS (0.8924; +0.8924) |
| H3 transfer held ≥0.50 and ≥BASE+0.30 | PASS (0.9479; +0.9479) |
| H4 low budget ≥0.25 and ≥BASE+0.15 | PASS (0.4306; +0.4306) |
| H5 structured > random by ≥0.05 | FAIL (−0.0486) |

**Primary verdict: `PRIMITIVE_CONSTRUCTION_SUPPORTED`.** The policy claim is
**`POLICY_NOT_SUPERIOR`**: random search over the constructed catalog is equal
or slightly better.

## 5. Compute and false positives

- 288 runs; **994,315 actual ops**.
- 19 candidates were flagged by the independent evaluator on `hidden_eval` and
  rejected. Accepted false solutions: **0**.
- The DSL arm spends 3.77× the base arm's ops at 800 (5410 vs 1436) but solves
  0.892 vs 0.000; capability per op is far higher.

## 6. What genuinely improved

1. **Primitive construction**: depth-2 atoms built from a base DSL solve
   calibrated tasks that no base-catalog program can fit, 0.000 → 0.892 dev and
   0.948 held, 24/24 paired wins.
2. **Transfer**: the gain survives unseen calibrated tasks and a 400-op budget
   (+0.431, 24/24).
3. **Honest policy finding**: the hand-structured search order is *not*
   superior to compute-matched random search over the same constructed catalog.
   The robust ingredient is the atom catalog, not the search order.
4. **Calibration discipline**: task selection uses only candidate-visible
   splits; hidden evaluation remains protected.

## 7. What did not improve / remains unproven

- The base ops and grammar are **hand-specified**; this is primitive
  *construction*, not open-ended primitive invention.
- Held-out tasks are calibrated under the same grammar.
- No recursive improvement, no selection advantage, no architecture promotion.
- No external replication or independent review.

## 8. Exact next research objective

**Grammar induction, not grammar specification.** Replace the hand-specified
base ops with an induced or learned op set, and preregister a conditional lift
over an equal-size **random-op grammar** at 800 ops on the same calibrated
protocol. Controls: (a) random-op grammar, (b) the HO-15 hand grammar, (c) BASE.
Falsifier: induced ops do not beat the random-op grammar at equal budget, or do
not transfer to held-out calibrated tasks. In that case the binding constraint
is op/grammar *invention*, not atom construction.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate representation/construction finding, not evidence
of general intelligence, open-ended invention, or recursive self-improvement.
