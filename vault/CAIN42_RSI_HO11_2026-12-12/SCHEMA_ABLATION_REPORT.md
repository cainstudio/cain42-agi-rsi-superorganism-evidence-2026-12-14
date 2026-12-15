# RSI-HO-11 SCHEMA ABLATION — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SCHEMA_EXPANSION_CAUSALLY_CONFIRMED`**
**Evidence:** `SCHEMA_ABLATION.json`

## 1. Design

Matched ablation, same mechanism (`M_EL_FULL`) and budget (850 ops/task); the
**only** difference is whether the new `GRAPH_BFS_AGG` / `DYNAMIC_SCHEMA` families
are tried first. 3 seeds × 8 tasks per family = 24 evaluations per cell.

## 2. Result

| Family | Schemas off | Schemas on | Ops (off → on) | FP |
|---|---:|---:|---:|---:|
| sequential | 23/24 (0.958) | 23/24 (0.958) | 158.6 → 158.6 | 0 |
| graph | 8/24 (0.333) | **24/24 (1.000)** | 416.6 → **47.0** | 0 |
| dynamic | 13/24 (0.542) | **24/24 (1.000)** | 499.7 → **47.0** | 0 |

- **Graph:** +16 task flips, all unsolved→solved; one-sided sign test
  `p = 2^-16 ≈ 1.5e-5`; ops **8.9× lower**.
- **Dynamic:** +11 task flips, all unsolved→solved; `p = 2^-11 ≈ 4.9e-4`;
  ops **10.6× lower**.
- **Sequential:** identical (no regression).

## 3. What this establishes

| Claim | Status |
|---|---|
| New schemas causally unlock graph tasks | **YES** (+16/24, 8.9× cheaper) |
| New schemas causally unlock dynamic tasks | **YES** (+11/24, 10.6× cheaper) |
| No sequential regression | **YES** (identical 23/24) |
| Zero false positives | **YES** |
| Schemas autonomously invented by CAIN | **NO** — human-designed finite spaces |
| Recursive self-improvement | **NO** — this is a first-order capability gain |

## 4. Honest boundary

This is a **representation-expansion** gain, not RSI. The schemas are designed;
the system searches a finite space over their operators. The value is that the
floored domains are now expressible and solved **faster**, not that CAIN invented
the schemas. 3 seeds, constructed tasks, no external replication.

## 5. Next experiment

1. Gate `GRAPH_BFS_AGG` / `DYNAMIC_SCHEMA` behind failure-triggered inventor
   operators (`INVENT_GRAPH`, `INVENT_DYNAMIC`) so acquisition is measured.
2. Run the mixed-substrate generational loop (sequential + graph + dynamic) with
   compute-matched nonrecursive controls.
3. Require: mixed arm beats CM at ≤1.10× ops; graph/dynamic gains survive fresh
   seeds; no sequential regression.
4. Re-run the successor-selection oracle on the expanded substrate; require
   max tier ≤ 3 and exact Top-1 or ρ ≥ 0.7.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
