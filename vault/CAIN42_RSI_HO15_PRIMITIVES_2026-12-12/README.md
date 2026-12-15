# RSI-HO-15 — Primitive Construction from a Base DSL

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `PRIMITIVE_CONSTRUCTION_SUPPORTED` · `POLICY_NOT_SUPERIOR`

## What was run

- A 10-op base DSL (`id`, `diff`, `sign`, `cummax`, `cummin`, `reverse`, `rle`,
  `abs`, `prefix_sum`, `sort`) constructs depth-2 atoms (71 after behavioral
  dedupe).
- Tasks are **calibrated**: a task is kept only if NO base-catalog
  atom × reducer matches its `train+adv+test` splits. `hidden_eval` is never
  consulted during calibration.
- Arms: frozen v4 engine; BASE (10 atoms); DSL_STRUCT (constructed atoms);
  DSL_RANDOM (compute-matched random order over the same atoms).
- 24 dev + 24 disjoint held-out seeds; budgets 800 and 400.
- 288 runs; **994,315 actual ops**; 19 rejected false-positive candidates,
  **0 accepted false solutions**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho15.py .
```

Recomputes all arm means, four paired contrasts with CIs, all five gates, and the
false-positive total. Tamper tests: 2/2 detected.

## Results at 800 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| frozen v4 | 0.0347 | 0.0556 | 3457 |
| BASE (10 atoms) | **0.0000** | **0.0000** | 1436 |
| DSL constructed (structured) | **0.8924** | **0.9479** | 5410 |
| DSL constructed (random) | 0.9410 | 0.9340 | 4856 |

| contrast (24 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| DSL − BASE (dev) | **+0.8924** | [0.8477, 0.9370] | 24/0/0 |
| DSL − BASE (held) | **+0.9479** | [0.9208, 0.9750] | 24/0/0 |
| DSL − BASE (400 ops) | **+0.4306** | [0.3834, 0.4777] | 24/0/0 |
| structured − random | −0.0486 | [−0.0983, 0.0011] | 4/8/12 |

## Interpretation

The **constructed atom catalog** is the causal ingredient: tasks that no
base-catalog program can fit become solvable when depth-2 atoms are built from
the DSL, and the gain transfers to calibrated held-out tasks and a 400-op
budget. The search order is **not** superior; random search over the same
constructed catalog is equal or slightly better. This is primitive
*construction* from a hand-specified grammar, not open-ended primitive
invention.

## Limits

The base ops and grammar are hand-specified. Held-out tasks are calibrated
under the same grammar. No external replication (0). Nothing here establishes
AGI, RSI or Level E.
