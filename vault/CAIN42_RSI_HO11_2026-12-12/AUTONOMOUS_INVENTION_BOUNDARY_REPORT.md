# RSI-HO-11 AUTONOMOUS-INVENTION BOUNDARY — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`AUTONOMOUS_SCHEMA_INVENTION_NOT_DEMONSTRATED`**
**Evidence:** `GENERIC_SCAN2_PROBE.json`, `SCHEMA_FREE_TRANSFER_PROBE.json`,
`COMPOSITION_PROBE.json`

## 1. The question

Can CAIN **create** a new primitive family for the constraint/scheduling tasks,
rather than having one hand-designed?

## 2. What was tried (all generic, no task-specific schema)

| Approach | Fifth-family solve |
|---|---:|
| Unchanged six-lever prior (schema-free) | 0.0833 (2/24) |
| Existing composition (`PIPE`/`TWO_STAGE`/`DUAL`) | 0.125 (1/8) |
| Generic two-lookback `SCAN2` family | **0.25 (2/8)** |
| Hand-designed `CONSTRAINT_SCHEMA` | **1.00 (8/8)** |

`SCAN2` adds peak-count and weighted-sum; the remaining tasks require:

- **pair-state** (inversion count),
- **event-sweep** (interval overlap),
- **threshold-dependent accumulator** (prefix capacity),
- **run-length with reset** (alternating maximum),
- **min-difference emit** (skipped first element).

## 3. Conclusion

The architecture is **schema-dependent**. Generic primitives and existing
compositions do not reach the fifth family; the 1.0 result comes from a
**hand-designed** schema. Autonomous schema invention — the system producing the
new family itself — is **not demonstrated**.

This is the honest ceiling of the current approach. It is not AGI, not RSI, and
not externally replicated.

## 4. What would count as the next genuine leap

A **primitive synthesizer** that, given failing tasks, searches a grammar
extending beyond two-lookback scans:

- pair-state / nested-index primitives (inversions, LIS via DP),
- event-sweep primitives (interval overlap, scheduling),
- threshold-dependent accumulators (capacity, deadlines),
- run-length with reset and min/max emits.

The synthesizer must propose candidates, verify them under the frozen gate, and
produce a **reusable family** (not a per-task lookup). Pass: ≥50% of the fifth
family at matched ops, and the family must not encode task ids.

Falsifier: the synthesized family is a lookup table or cannot exceed 2/8.

## 5. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
