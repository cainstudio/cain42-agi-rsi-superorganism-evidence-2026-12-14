# RSI-COMP-3 — cost-aware backward selection: the first positive selection result in the V8 line

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMP-3-COST-AWARE-SELECTION` · **Prereg SHA-256:** `18f5daebc1a0d5f0…`
(RFC-3161 verified, frozen after selection on dev and before the held-out salt)
**Verdict:** **`COST_AWARE_SELECTION_SUPPORTED`** (H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅)
**External replications: 0**

## What changed relative to COMP-1/COMP-2

COMP-1 and COMP-2 found that **forward** selection cannot beat static all-lever execution:
it only adds levers, and extra levers are cheap (on COMP-2's depth-3 family ALL10 cost
2,224 ops vs 2,272 for the selected 6-lever bundle). But the same data show that the
**minimal sufficient bundle can be one lever** (ONLY3 = 302 ops at solve 1.000). Forward
selection cannot reach it by construction. This study tests the opposite direction:
**cost-aware backward elimination**, with a cheap screen and an explicit decline rule.

## Selector (all operations charged)

1. Probe the full engine on the **hardest tasks** (1 seed, each task at 250 ops; keep the two
   tasks with the highest ALL10 ops — where a missing mechanism is most likely to hurt).
2. Ablate each lever once on those two tasks; mark removable if solve drop ≤ 0.02.
3. Validate `ALL10 − removable` on 2 dev seeds × 8 tasks at the full budget.
4. Accept only if candidate solve ≥ ALL10 − 0.02 **and** candidate ops < ALL10 ops;
   otherwise keep ALL10.

The rule is therefore allowed to prune or to decline, and it decides on dev only.

## Families (same engine, 10-lever catalog, budget 1,000; 8 regimes each)

| family | function | what it needs |
|---|---|---|
| A `depth3` | `abs_max(diff1(diff1(x)))` | only the 3-stage lever |
| B `depth2` | `abs_max(diff1(x))` | beam + 2-stage; ALL10 is already cheaper than the pruned bundle |
| C `residual` | `abs(x0)+sum(abs_diff1(x))` | the 3-stage lever (CEGIS can repair only part) |

## Selection result (dev)

| family | candidate | candidate solve / ops | ALL10 solve / ops | decision | selection ops |
|---|---|---|---:|---:|---|---:|
| A | `{3-stage}` | 1.000 / 303 | 1.000 / 2,223 | **accept** | 11,036 |
| B | `{beam, 2-stage}` | 1.000 / 2,945 | 1.000 / 582 | **decline** | 9,430 |
| C | `{3-stage}` | 1.000 / 315 | 1.000 / 2,022 | **accept** | 10,724 |

The selector recovers a **one-lever** sufficient bundle on A and C, and refuses to prune on B
because the pruned bundle is 5× more expensive. The decision is not a fixed answer.

## Held-out confirm (24 fresh drand seeds × 8 tasks per family)

| family | arm | solve | ops/task | total ops incl. selection | ratio vs ALL10 |
|---|---|---:|---:|---:|---:|
| A | ALL10 | 1.000 | 2,283.6 | 54,807 | 1.000 |
| A | **SELECTED** | **1.000** | **310.0** | **18,476** | **0.337×** |
| B | ALL10 | 1.000 | 542.0 | 13,009 | 1.000 |
| B | SELECTED (=ALL10) | 1.000 | 542.0 | 22,439 | 1.725× (selection overhead, no pruning) |
| C | ALL10 | 1.000 | 2,052.8 | 49,268 | 1.000 |
| C | **SELECTED** | **1.000** | **312.0** | **18,212** | **0.370×** |

Controls: LODO solves A/C at 0.000; forward selection (LODO + 3-stage) solves A/C at 1.000 but
costs 2,327 / 2,030 ops per seed; random same-size bundles (one random lever) solve A/C at
0.000; compute-matched nonrecursive solves A/C at 0.000; ORACLE_MIN (known minimal bundle)
matches SELECTED exactly. All false positives: 0.

- **H1 ✅** A: 1 lever, solve 1.000, total 0.337× ALL10.
- **H2 ✅** B: selected **ALL10** (the rule declines).
- **H3 ✅** C: 1 lever, solve 1.000, total 0.370× ALL10.
- **H4 ✅** forward selection is 2.5–3.0× more expensive than the selected bundle on A/C.
- **H5 ✅** the three decisions are not identical (A/C prune, B keeps).
- **Verdict: `COST_AWARE_SELECTION_SUPPORTED`.**

## What this establishes — and what it does not

1. **Selection has demonstrated value, but only in the backward, cost-aware direction.**
   Pruning nine irrelevant levers cuts total compute to **0.34–0.37×** at identical solve.
2. **The apparent contradiction with COMP-2 is resolved.** Static all-lever remains the
   strongest *capability* baseline; it is not the cheapest *total-compute* architecture when
   the sufficient bundle is small and the selector is cheap.
3. **The selector is cheap because the mechanism effect is large.** A two-task, 250-op probe
   on the hardest tasks detects the necessary lever; the full 11-ablation sweep was both
   unnecessary and unaffordable.
4. **The boundary condition is explicit:** selection pays only if
   (i) the sufficient bundle is much cheaper than ALL10, (ii) a cheap probe detects necessity,
   and (iii) the held-out workload amortizes the selection cost. On family B condition (i)
   fails; the selector correctly declines and pays only its 9,430-op probe.
5. **It is not a capability gain.** Solve is identical (1.000 vs 1.000). This is an efficiency
   and architecture result.
6. **It is not primitive invention and not third-order RSI.** No new primitive is created; the
   catalog is unchanged. Third-order was not tested here.

## Concurrent COMP-3 reconciliation (not a contradiction)

A concurrent, preregistered COMP-3 (`c3828a17e`, prereg `a00fdb14…`) tested **forward**
compute-aware selection on a **mixed depth-3 + depth-2 family** (16 held-out seeds) and found
`NOT_SUPPORTED`: static ALL10 1.000/1.000 at 770.3 ops; FWD_PAIR 5 levers reached d3 1.000 but
d2 only 0.688 on held-out (dev overfit); LODO_COST d2 0.844. Static all-lever was cheaper than
the pruned bundles and strictly more capable on the mixed family.

The two results are compatible and together define the boundary:

| family structure | sufficient bundle | pruning pays? | evidence |
|---|---|---|---|
| homogeneous, one mechanism needed (A, C) | 1 lever | **yes** (0.34–0.37×) | this study |
| homogeneous, depth-2 (B) | beam+2-stage, but ALL10 cheaper | **no** (selector declines) | this study |
| mixed d3+d2, complementary needs | ≥3 levers; ALL10 also aids pruning | **no** (static 770 vs 799 ops, higher d2) | concurrent `c3828a17e` |

Pruning pays only when the levers removed are **pure overhead** for that family. On mixed
families the "redundant" levers serve the other sub-task or reduce search, so static all-lever
wins — exactly as the concurrent study found. Neither study shows a capability gain; both agree
static all-lever is the capability baseline.

## Honest limitations

Constructed families; one host, one team; 24 held-out seeds per family; the probe uses one dev
seed and the two hardest tasks by ops, a design chosen after a non-sealed pilot (disclosed in
the prereg traces); the family set has only three functions; selection cost is charged but
wall-clock is not normalized; the B result depends on the accept rule's ops comparison; **0
unaffiliated external replications**. The result may not transfer to substrates where the
sufficient bundle is not much cheaper than the full catalog.

## Evidence

`COMP3_PREREGISTRATION.json/.tsq/.tsr` · `COMP3_RESULTS.json` (504 raw rows; traces;
selection ops) · `verify_comp3_offline.py` (zero CAIN imports; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/comp3_cost_aware_selection.py` (hash in the prereg).
