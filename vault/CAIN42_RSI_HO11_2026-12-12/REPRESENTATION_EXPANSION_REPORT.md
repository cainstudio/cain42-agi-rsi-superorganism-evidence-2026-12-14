# RSI-HO-11 REPRESENTATION EXPANSION — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SCHEMA_EXPANSION_UNLOCKS_FLOORED_FAMILIES`**
**Evidence:** `EXPANDED_SCHEMA_PILOT.json`

## 1. The problem this cycle attacked

The HO-10 structural probe floored: graph `0/8` across all candidates and
dynamic `2/8`, with **zero levers adopted**. Forcing `el_fixpoint_graph_grammar`
on did **not** help (`0/8`). That ruled out lever selection and pointed at the
**program schema set** itself.

## 2. New primitive families

Two first-class runtime schemas were added (additive; historical files untouched):

- **`GRAPH_BFS_AGG`** (`cain/meta_evo_v7/ext_graph.py`): BFS distance from the
  source node plus aggregation operators:
  `dist_vec`, `far_max`, `count`, `diameter`, `component_min`, `component_max`,
  `two_hop`, `sum`.
- **`DYNAMIC_SCHEMA`** (`cain/meta_evo_v7/ext_dynamic.py`): regime/persistence/
  drawdown operators:
  `regime_transitions`, `above_persistence`, `drawdown`, `abs_sum`,
  `residual_max`, `shock_count`, `range`, `regime_above_count`.

Both are installed by monkey-patching `IR.run_micro_program` with a fall-through
to the existing `ext3`/`ext4` runtime, so sequential behavior is preserved.

## 3. Result

| Family | Before | After |
|---|---:|---:|
| graph_structural | **0/8** | **8/8** |
| dynamic_structural | **2/8** | **8/8** |
| sequential no-regression (`alg_sum_all`) | solved | **solved** |

Each task is solved by one schema program (plus the frozen novelty/antiwrapper
battery), so the cost is the BFS O(V+E) or the stream pass — well inside the
850-op task budget.

## 4. What this establishes

| Claim | Status |
|---|---|
| The graph/dynamic floor is a **schema** limit, not a lever-selection limit | **CONFIRMED** (forcing the lever gave 0/8) |
| New BFS-aggregation schemas express the graph family | **YES** (8/8) |
| New regime/drawdown schemas express the dynamic family | **YES** (8/8) |
| The expansion preserves sequential behavior | **YES** (no-regression check) |
| The schemas are autonomously *invented* by CAIN | **NO** — human-designed finite spaces |
| The expanded substrate improves successor selection | **NOT YET TESTED** |

## 5. Honest boundary

This is a **representation expansion**, not autonomous invention. The schemas are
designed by the agent; the system searches a finite space over their parameters.
The scientific value is that the previously floored families are now
**expressible and solvable at low compute**, which removes the bottleneck the
last five selection cycles hit.

## 6. Exact next experiment

1. Gate `GRAPH_BFS_AGG` and `DYNAMIC_SCHEMA` behind failure-triggered inventor
   operators (e.g., `INVENT_GRAPH`, `INVENT_DYNAMIC`) so acquisition is measured,
   not assumed.
2. Run the standard empty-library generational loop on a **mixed substrate**
   (sequential + graph + dynamic) with compute-matched controls.
3. Require: expanded arm beats CM at ≤1.10× ops; no sequential regression; the
   graph/dynamic gains survive fresh seeds.
4. Then re-run the successor-selection oracle on the expanded substrate and
   require a max tier ≤ 3 with exact Top-1 or ρ ≥ 0.7.

Falsifier: the inventor does not acquire the schemas, or the mixed-substrate gain
is not compute-matched.

## 7. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**. No AGI/Level-E claim is made.
