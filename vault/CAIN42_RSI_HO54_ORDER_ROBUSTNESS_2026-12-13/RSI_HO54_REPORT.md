# RSI-HO-54 — HO-53's online self-repair survives every stream order, and the content matters

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-54-ORDER-ROBUSTNESS` · **Prereg SHA-256:** `898be849c43fc2bf…` (RFC-3161 verified, frozen before execution)
**Verdict:** **`ONLINE_SELF_REPAIR_ROBUST` · `CONTENT_SPECIFIC`** (Q1 ✅ Q3 ✅ Q4 ✅) · **External replications: 0**

## Why this study
HO-53 showed ONLINE (pool + self-harvested counterexamples) beating BASE by +10.4 pp on the
second half of **one** 96-task stream. Two alternative explanations were open:
**ORDER** (lucky task order) and **VOLUME** (any extra inputs of the same count would help).

## Design
Same 96 HO-53 tasks, seeds, budget (51,200) and per-task search RNG. Only the order varies:
**K = 8 drand-beacon-derived permutations**, hash committed in the prereg. BASE is order-independent,
computed once, and **reproduced HO-53's BASE rows exactly (0/96 mismatches)**.
New control **RANDACC**: after each task it gains **exactly as many** inputs as ONLINE harvested at that
position, but random draws from the probe distribution. The verifier asserts equal battery size at
every position, so ONLINE vs RANDACC isolates counterexample *content*.

## Result
| perm | ONLINE−BASE (2nd half) | ONLINE−RANDACC | RANDACC−BASE | ops ratio | harvested |
|---|---:|---:|---:|---:|---:|
| 0 | +0.104 | +0.104 | +0.000 | 1.034 | 72 |
| 1 | +0.083 | +0.083 | +0.000 | 1.044 | 49 |
| 2 | +0.062 | +0.021 | +0.042 | 1.043 | 86 |
| 3 | +0.125 | +0.104 | +0.021 | 1.044 | 42 |
| 4 | +0.104 | +0.104 | +0.000 | 1.042 | 86 |
| 5 | +0.104 | +0.104 | +0.000 | 1.037 | 72 |
| 6 | +0.125 | +0.104 | +0.021 | 1.033 | 53 |
| 7 | +0.062 | +0.062 | +0.000 | 1.025 | 34 |

* **Q1 ✅** P1 ≥ 0.05 in **8/8** permutations (bar 6/8); mean **+0.096**, bootstrap over orders **[0.081, 0.112]**.
* **Q3 ✅** cost 1.025–1.044× everywhere (bar 3.0×).
* **Q4 ✅** ONLINE beats volume-matched random inputs in **8/8**; mean **+0.086**, CI **[0.065, 0.102]**.
  Random inputs of the same count add on average **+0.010** — essentially nothing.

My preregistered prediction (Q1 in 5–7 of 8) was **too pessimistic**; it passed 8/8.

## What this establishes
HO-53's self-repair effect is **not an order artifact** and **not a volume artifact**: across 8 orders it
lifts second-half true solve by 6–12.5 pp, and ~90 % of that gain disappears if the same number of
random inputs is added instead. The mechanism is the *counterexamples the evaluator harvested from its
own mistakes*.

## Limits (do not drop)
* The 96 tasks are fixed; the CI is over **orders**, not over fresh tasks. A fresh-task replication is a
  separate test (next objective).
* One family (B); delayed ground-truth feedback is assumed, as in HO-53.
* The improvement is in one component's acceptance battery, not a redesign of the search algorithm; this
  is bounded first-order self-repair, **not** strong RSI. Status unchanged.
* Internal study, same team; **external replications: 0**.

## Compute
169.4 s wall, 4 worker processes; 96 BASE + 8 × 96 × 2 = 1,632 runs; ops ratio ≤ 1.044×.

## Next objective — HO-55
Fresh-task, fresh-family transfer: rerun ONLINE / RANDACC / BASE on **new beacon seeds** for family B
**and** on a structurally different family, preregistering P1 ≥ 0.05 with a task-level CI excluding 0 in
both, so the claim stops depending on the HO-53 task set.

## Evidence
`RSI_HO54_PREREGISTRATION.json/.tsq/.tsr` · `RSI_HO54_RESULTS.json` (1,632 raw rows + permutations) ·
`verify_ho54_offline.py` (zero CAIN imports, PASS) · `VERIFY_LOG.txt` ·
code `cain/ho10_power/phase_ho54_order_robustness.py`
