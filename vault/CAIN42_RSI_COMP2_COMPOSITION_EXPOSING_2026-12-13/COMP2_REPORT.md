# RSI-COMP-2 — Composition-exposing discovery and architecture falsification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMP-2-COMPOSITION-EXPOSING` · **Prereg SHA-256:** `8d5ef04b40a5a0d8…`
(RFC-3161 verified, frozen after the dev salt and before the held-out salt)
**Frozen verdict:** **`NOT_SUPPORTED`** (H1 ✅ H2 ❌ H3 ❌ H4 ✅ H5 ❌ H6 ✅)
**External replications: 0**

## Final answer to the mission question

**Static all-lever execution is still the strongest demonstrated architecture in this family.**
Recursive forward selection recovers the one composition-relevant lever and matches static
solve (1.000 vs 1.000), but it recovers **6 of 10** levers, not all 10, and costs **6.14×** the
total operations of static ALL10 once its dev-selection work is charged. It has no demonstrated
capability or efficiency advantage under the tested conditions. The experiment also shows that
COMP-1's failure was **discovery-set blindness**, not selector noise: on a family that exposes
the missing lever, forward selection finds it in one step.

## Phase A — COMP-1 reconstruction

- COMP-1 (`5bc66075f`) recomputed from its raw rows by its own verifier:
  **ALL10 0.9479, LODO 0.8594, FWD 0.8594, RAND 0.2656, CM 0.3874; `COMP1 VERIFIED`.**
- COMP-1's dev set gave `el_three_stage_pipeline_synth` a marginal gain of exactly **0.0000**,
  so FWD = LODO and the lever was never selected. The selector was not at fault; the dev
  family never exercised the lever.
- No historical result was modified.

## Phase B — the composition-exposing family

### What the lever actually contains
`el_three_stage_pipeline_synth` tries eight hard-coded recipes. Three dev attempts were
needed to find a genuinely depth-3-only one; the rejected attempts are preserved:

| recipe | verdict | reason |
|---|---|---|
| `drawdown(horner_97_b3)` | rejected | `horner_97_b3` is a single atom → 2-stage |
| `abs_max(diff1(diff1))` | **kept** | two list transforms + reducer; no 1-/2-stage equivalent |
| `sign_changes(nz(diff1))` | rejected | zero and negative share a sign bucket; `nz` cannot change the count → identical to the 2-stage form |
| `longest_pos_run(prefix_sum)` | rejected | atom + reducer → 2-stage |
| `max_prefix_zero(sign_pm1)` | rejected | 2-stage |
| `max(win3_span)` | rejected | 2-stage |
| `sum(win3_maj_pos)` | rejected | 2-stage |
| `sum(abs_diff1)+abs(x0)` | rejected | the CEGIS lever repairs it (`cegis_abs_x0(el2:sum(abs_diff1))`) |

**Of the lever's eight advertised depth-3 recipes, only one is strictly beyond every other
lever.** This is a finding about the lever, not a tuning choice.

### Frozen family
One function, eight input regimes, **8 tasks per seed**:

`t1(x) = abs_max( diff1( diff1(x) ) )`

Regimes vary length (4–30), value range (3–30), zero rate, repeat rate and spikes. Every
task is rejected at construction unless a visible input separates `t1` from the 2-stage
`abs_max(diff1(x))` shortcut. Budget: 1,000 ops/task (COMP-1's budget).

### Validity gates on dev salt D1 (12 seeds) — all pass
| gate | result |
|---|---|
| V1 ONLY3 ≥ 0.98 | **1.000** |
| V2 ALL9 (no 3-stage) ≤ 0.02 | **0.000** |
| V3 2-stage only ≤ 0.02 | **0.000** |
| V4 every single other lever ≤ 0.02 | **0.000 for all 9** |
| V5 zero false positives | **0 FP** |
| V6a shuffled labels ≤ 0.02 | **0.000** |
| V6b depth-2 surrogate ≥ 0.90 | **0.990** (engine can solve depth-2 without the lever) |
| V7 separate dev salt D2 gain ≥ 0.50 | **+1.000** (ALL10 1.000 vs ALL9 0.000) |
| V8 zero 2-stage equivalents | **0** |

The 3-stage marginal gain is **+1.000** on a *separate* dev salt, with LODO = 0.000 and
LODO+3-stage = 1.000. The family is causally dependent on the lever, not merely correlated.

## Phase C — freeze

Family hash `2abbdc00…`, prereg SHA-256 `8d5ef04b…`, RFC-3161 verified. Held-out salt:
24 fresh drand seeds drawn **after** the freeze. No task, threshold or scoring change after
the held-out set was exposed.

## Phase D — held-out confirm (24 seeds × 8 tasks)

| arm | levers | solve | search ops/task | FP |
|---|---:|---:|---:|---:|
| **ALL10** | 10 | **1.000** | 2,224 | 0 |
| LODO (COMP-1 bundle) | 5 | 0.000 | 2,092 | 0 |
| **FWD** | **6** | **1.000** | 2,272 | 0 |
| RAND (frozen, buggy) | 5 | 1.000 | 208 | 0 |
| ALL9 (composition disabled) | 9 | 0.000 | 2,071 | 0 |
| 2-stage only | 2 | 0.000 | 7,536 | 0 |
| ONLY3 | 1 | 1.000 | 302 | 0 |
| EMPTY | 0 | 0.000 | 0 | 0 |
| CM nonrecursive | 0 | 0.000 | 6,096 | 0 |

- **H1 ✅** FWD vs LODO: **+1.000, 24/0, p = 5.96e-8**.
- **H2 ❌** FWD recovered **6/10** levers, not ALL10. Forward selection added exactly one lever
  (`el_three_stage_pipeline_synth`, gain +1.000) and stopped: the other four dropped levers had
  no marginal gain on this family.
- **H3 ❌** the *frozen* RAND control was mis-implemented (it drew all 5 dropped levers, making
  it identical to ALL10). **Deviation D2:** a corrected post-hoc control of 20 independent
  same-size additions gives RAND mean **0.25** and max **1.0**; exactly the 5 bundles containing
  the necessary lever solve, the other 15 score 0. FWD (1.000) beats the random mean 4× but ties
  the best random draw. The frozen H3 remains false; the defect is recorded, not hidden.
- **H4 ✅** FWD − LODO = +1.000 ≥ 0.03.
- **H5 ❌** total ops including selection: FWD **327,923** vs ALL10 **53,376** = **6.14×**.
  Selection alone cost 273,388 ops. H5 is a fail, and it is the decisive efficiency result.
- **H6 ✅** capability parity with static ALL10 (1.000 vs 1.000).

## Phase E — architecture decision (Outcome B)

The experiment reached a scientifically interpretable endpoint:

1. A composition-exposing family **can** be built; the depth-3 lever is causally necessary
   (+1.0 on two independent dev salts; no 1-/2-stage shortcut; 0 FP).
2. Forward selection **can** recover the missing complement when the dev set exposes it,
   confirming COMP-1's diagnosis.
3. It does **not** recover all ten levers, and it does **not** beat static all-lever execution
   on capability. Its full cost is **6.14×** static.
4. **Static all-lever execution remains the strongest demonstrated architecture in this
   family. Recursive selection has no demonstrated value under the tested conditions.**

## Parallel priorities — status

- **Genuine primitive invention:** **NOT TESTED** in this mission. The family uses the existing
  depth-3 lever; it does not invent a primitive outside the catalog. A protocol (capability gap,
  novelty/redundancy test, ablation, held-out evaluation) is specified but not executed. No
  invention claim is made.
- **Third-order RSI:** **NOT TESTED** here. The prior third-order audit
  (`CAIN42_RSI_SO3R_AUDIT_2026-12-13/`) found the Q1−Q0 end-to-end effect (+0.0104) below its
  preregistered SESOI (0.03), with a corrected Holm p of 0.096; its only robust effect is
  process-level. The headroom protocol there is the correct next test. No third-order claim is
  made.

## Honest limitations

Constructed family; **one** depth-3 function across eight regimes (not eight independent
functions); one host, one team; 24 confirm seeds; **0 external replications**; the frozen RAND
control was defective and is corrected post hoc (D2); the family has a single necessary lever,
so random selection has a 1-in-5 chance of finding it; selection cost is charged but wall-clock
is not normalized. The result does not generalize beyond this family.

## Evidence

`COMP2_DEV.json` (dev gates), `COMP2_DEV_ATTEMPT1_T2_REDUNDANT.json` (rejected family attempt),
`COMP2_PREREGISTRATION.json/.tsq/.tsr`, `COMP2_RESULTS.json` (216 raw rows),
`COMP2_RAND_CORRECTION.json` (D2), `COMP2_DEVIATIONS.json`, `verify_comp2_offline.py`
(zero CAIN imports; `VERIFY_LOG.txt` PASS), code
`cain/meta_evo_v10/comp2_composition_exposing.py` (hash in the prereg).
