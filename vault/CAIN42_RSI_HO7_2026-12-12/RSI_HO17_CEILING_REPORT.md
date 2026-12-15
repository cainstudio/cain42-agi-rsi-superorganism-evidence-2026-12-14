# CATALOG COVERAGE CEILING — EXHAUSTIVE SEARCH SATURATES AT 0.851

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

Is the remaining gap in capability a **search-depth** problem or a **catalog
coverage** problem? Run the engine with the full lever catalog at increasing
budgets on the protected 5-domain set (42 tasks, 4 seeds).

## 2. Result

| Budget | Solve | Ops | Distinct unsolved templates | FP |
|---:|---:|---:|---:|---:|
| 1,000 | 0.8452 | 9,847 | 9 | 0 |
| 3,000 | **0.8512** | 11,738 | **8** | 0 |
| 6,000 | **0.8512** | 11,738 | **8** | 0 |

- Ops are **identical** at 3,000 and 6,000, and solve is identical: the engine
  exhausts its candidate space before the budget.
- Ceiling with the current atom/reducer catalog: **0.8512**.
- Residual unreachable share: **~15%** of task instances (8 distinct templates
  across seeds).

## 3. Two separate gaps

1. **Discovery gap (large):** the meta search typically activates ~4–5 levers
   and reaches 0.57–0.79, while simply enabling all levers reaches **0.8512**.
   Most of the distance to the ceiling is lost in *lever discovery*, not in the
   primitive catalog.
2. **Coverage gap (small, ~15%):** eight task templates are unreachable with any
   composition of the current 18 atoms and 11 reducers, at any budget.

## 4. Integrity boundary

The eight unreachable task IDs are in the **protected evaluation domains**.
Designing primitives specifically to solve those IDs would be test-set leakage
and is therefore **not** done. Any new atom must be justified from public
domain-level structure (e.g. run-length statistics, stateful smoothing), not from
the identity of hidden failures.

## 5. Consequence

- More search budget is **wasted** past ~1,000 ops; the binding constraint is
  the candidate set, not time.
- The largest actionable opportunity is to **close the discovery gap** to 0.851,
  because the engine can already represent most of the solved tasks.
- New atoms can only address the ~15% residual, and must be chosen without
  looking at which hidden tasks failed.

## 6. Status

| Claim | Status |
|---|---|
| Budget >1,000 improves solve | **NO** (exhaustive at 11,738 ops) |
| Catalog ceiling with all levers | **0.8512** |
| Meta-discovered maps approach the ceiling | **NO** (0.57–0.79) |
| Residual gap requires new atoms | **~15%**, not yet addressed |
| External replication | **0** |

## 7. Evidence

- `RSI_HO17_CEILING.json`
- Code: `cain/meta_evo_v10/ho17_ceiling.py`
- External replication: **0**
