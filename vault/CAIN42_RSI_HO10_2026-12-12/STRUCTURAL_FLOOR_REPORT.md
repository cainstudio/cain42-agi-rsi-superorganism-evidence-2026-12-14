# RSI-HO-10 STRUCTURAL-FLOOR FINDING — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Cycle type:** negative structural-diversity probe (preserved)
**Verdict:** **`REPRESENTATION_BOUNDED`**

## 1. Why this cycle

Five selection cycles tied on the sequential substrate. The prescribed next step
was **structural diversity**, not more instances. Two genuinely different
families were built:

- `graph_structural`: BFS distance, far-node max, reachable count, diameter,
  component min/max, two-hop count, reachable sum.
- `dynamic_structural`: regime transitions, persistence, drawdown, shock count,
  residual max, range, regime-above count.

## 2. Result (3 fresh dev seeds; adapt 3 gens, eval 8 tasks)

| Candidate | Graph solve | Graph levers | Dynamic solve | Dynamic levers |
|---|---:|---:|---:|---:|
| L4_M2_CURRICULUM_RACING | 0.00 | 0.0 | 0.00 | 0.0 |
| L3_Q1_COUPLED | 0.00 | 0.0 | 0.25 | 2.0 |
| L4_V4_SPECIALIST_QSTAR | 0.00 | 0.0 | 0.00 | 0.0 |
| L2_Q0_GREEDY | 0.00 | 0.0 | 0.25 | 1.0 |

**Graph floors completely. Dynamic is near-floor.** Crucially, the top
architectures adopt **zero levers** on the graph family: the adaptation never
finds a usable mechanism. That is not a candidate-quality result; it is a
**representation result**.

## 3. Interpretation

The empty-library engine searches a **sequential/Micro-IR program space**. Its
levers (window/span/kth, clipped scan, latch, dual-register, fixpoint-graph
grammar, three-stage pipeline) do not express the graph tasks as instantiated
here, and only weakly express the dynamic ones.

This is the same **Micro-IR blind spot** identified in the V4 audit and the
"Category A/D" boundary in the capability-frontier map. Five selection cycles
were trying to choose among candidates on a substrate that had already saturated;
the next constraint is upstream of selection.

> The bottleneck is now **expressivity**, not selection, instance count, or
> proxy features.

## 4. What this rules out

- More task instances (16 → 48) as a discriminator: **fails** (7/10 tie).
- More proxy features (Thompson): **improves ρ but not exact Top-1**.
- More selection cycles on the current substrate: **diminishing returns**.
- Graph/dynamic families as-is: **floor**, because they are outside the engine.

## 5. The next architectural leap — representation expansion

**Objective:** extend the empty-library engine with first-class graph and
dynamic program schemas, then re-run selection/compounding on the expanded
substrate.

Concrete design:
1. Add graph schemas: `BFS_DIST`, `COMPONENT_AGG(min/max/sum)`, `TWO_HOP_COUNT`,
   `ECCENTRICITY`, with a `FIXPOINT` executor.
2. Add dynamic schemas: `REGIME_LATCH`, `PERSISTENCE_RUN`, `DRAWDOWN`, `SHOCK_COUNT`.
3. Add corresponding inventor families and lever entries; verify each on its
   development tasks (train+val+adv+novelty+test).
4. Re-run the graded selection oracle on a **new candidate pool** whose genomes
   include the new schemas; require a max tier ≤ 3 and exact Top-1 or ρ ≥ 0.7.
5. Confirm the selected successor against CM at ≤1.10× ops, with no regression
   on the sequential family.

**Pass:** expanded engine solves ≥50% of graph/dynamic development tasks at
matched ops; selected successor beats CM at ≤1.10×; sequential scores do not
regress.

**Falsifier:** the expanded engine still floors, or selection remains ≥5-way
tied even with the new schemas.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**. No new capability claim is made from this cycle;
it is a preserved negative that redirects the program.
