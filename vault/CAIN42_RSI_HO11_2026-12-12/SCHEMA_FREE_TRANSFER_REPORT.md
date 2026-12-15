# RSI-HO-11 SCHEMA-FREE TRANSFER — BOUNDARY REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`SCHEMA_FREE_TRANSFER_NOT_SUPPORTED`**
**Evidence:** `SCHEMA_FREE_TRANSFER_PROBE.json`

## 1. Question

The four-family prior scores `0.9388`. Can it transfer to a **fifth** structural
family (constraint / scheduling) with **no dedicated schema**?

## 2. Result (3 fresh dev seeds, 8 tasks)

| Task | Solve rate |
|---|---:|
| cs_max_prefix_fit | 0.000 |
| cs_peak_count | 0.000 |
| cs_longest_increasing | 0.333 |
| cs_inversion_count | 0.000 |
| cs_max_overlap | 0.000 |
| cs_min_abs_diff | 0.000 |
| cs_alternating_max | 0.000 |
| cs_weighted_sum | 0.333 |

**Mean: 0.0833** with the unchanged six-lever prior.

## 3. What this establishes

| Claim | Status |
|---|---|
| Four-family prior | **SUPPORTED** (0.9388, confirmed) |
| Schema-free transfer to a fifth family | **NOT SUPPORTED** (0.0833) |
| The architecture is schema-dependent | **CONFIRMED** |
| It is a general learner | **NO** |
| It is AGI / Level E | **NO** |

## 4. Why it matters

This is the honest ceiling of the current architecture: high capability on
families with a dedicated schema, near-floor on a family without one. The
"transfer" in the previous cycle was **architecture extensibility with one new
schema**, not schema-free generalization. That distinction is now measured, not
assumed.

## 5. Two competing next experiments

**A. Representation expansion (consistent with the pattern).**
Add a constraint/DP schema (`PREFIX_CAPACITY`, `INTERVAL_OVERLAP`,
`INVERSION_COUNT`, `LIS`) and verify 8/8. This extends coverage but repeats the
schema-per-family pattern.

**B. Schema composition (stronger generalization test).**
Allow the inventor to **compose existing schemas** (e.g., BFS aggregate ∘
dynamic regime, or a two-stage pipeline over sequential schemas) to express the
fifth family without a dedicated schema. Pass if composition solves ≥50% of the
family at matched ops.

Recommendation: run **B first** — it tests generalization rather than coverage.
If B fails, fall back to A and record the exact missing primitive.

Falsifier for B: composition stays at the floor (≤1/8), proving the family needs
a genuinely new primitive.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
