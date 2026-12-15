# RSI-RESID-5 — Multi-Anchor Depth-2 Lifting: Partial Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** RSI-RESID-4 pilot (`14594ec0f`)
**Evidence:** `PILOT_RESULTS.json`, `ISOLATED_P2_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

RESID-4 showed that depth-2 lifting (products of two declared terms) solves BN7 but not BN10. RESID-5 tested whether **multi-anchor** lifting and a no-inheritance policy close the remaining static gap.

## 2. Result

### Isolated lifting on the nine static misses

| family | misses | solved by multi-anchor P2 | ops |
|---|---:|---:|---:|
| BN7 | 3 | **3/3** | ~1,494 |
| BN10 | 6 | **6/6** | ~1,478 |

In isolation, multi-anchor depth-2 lifting solves **all nine** static misses.

### Full controller on four streams

| arm | solve | ops | efficiency |
|---|---:|---:|---:|
| `STATIC` | 0.8529 | 14,040–15,307 | 0.730–0.741 |
| `V5_LIFT_NO_INHERIT` | **0.8824** | 15,662–16,940 | **0.747–0.757** |

The full controller gains only **+1 task of 42** (`P4_SHIFT_B` 0.6 → 0.8). It never triggers a second lift.

## 3. Why the second lift never fires

The second failing B task is an **exact visible fit that is wrong on hidden** — a false positive. `solve_exact` returns a program, so the controller believes the task is solved and never invokes the P2 search. The isolated search can solve it, but the controller cannot know to search.

This is a **visible-ambiguity / identifiability** failure, not a search-depth or inheritance failure. It is the same class of problem PRIM-35 addressed with active witness queries.

## 4. Exact next objective — RSI-RESID-6

**Active-witness-guided lifting.**

1. When two visible-consistent exact terms disagree, query one witness from the environment (if available) or use a held-out visible split.
2. If the accepted term is wrong, run the multi-anchor P2 lift; otherwise keep it.
3. Test on the nine known static misses; predict all nine solved at one query each plus the P2 cost.
4. Compare with passive extra labels, no-lift, and static at matched query budget.
5. If active labels are unavailable, measure whether a larger visible sample (4–8 extra examples) disambiguates the same tasks.

No confirmatory claim is made. The pilot shows the isolated mechanism works; the deployed controller is blocked by visible ambiguity.

## 5. Evidence

- `PILOT_RESULTS.json`: static vs V5 no-inherit on 4 streams.
- `ISOLATED_P2_RESULTS.json`: 6/6 BN10 at ~1,478 ops.
- `cain/resid5/lift.py`, `cain/resid5/recursive_lift.py`.
- No preregistration, no Merkle seal, no gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
