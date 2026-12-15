# RSI-HO-11 COMPOSITION PROBE — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`COMPOSITION_INSUFFICIENT`**
**Evidence:** `COMPOSITION_PROBE.json`

## 1. Question

Can the **existing composed operators** (`PIPE`, `TWO_STAGE`, `DUAL`) express the
fifth family (constraint / scheduling) without a new dedicated schema?

## 2. Result (3 seeds × 8 tasks × 3 operators)

| Operator | Solve rate |
|---|---:|
| PIPE | 0.0000 |
| TWO_STAGE | 0.0417 |
| DUAL | 0.0000 |

Only **1 of 8** tasks is solved by any composed operator
(`cs_longest_increasing`, 0.111). The other seven are at zero.

## 3. What this establishes

| Claim | Status |
|---|---|
| Existing composition expresses the fifth family | **NO** (1/8) |
| Schema-free prior transfer | **NO** (0.0833) |
| The fifth family needs a new primitive | **CONFIRMED** |
| The architecture is schema-dependent | **CONFIRMED** |
| It is a general learner | **NO** |

## 4. The honest campaign-level conclusion

Across the cycles, the confirmed capability is a **schema-supported architecture**:

- Four families with dedicated schemas: `0.9388` vs CM `0.1667` at `0.27×` ops,
  24/24 wins, verified.
- Fifth family without a schema: `0.0833`.
- Existing composition: `1/8`.

The system is not a schema-free general learner, not RSI, and not externally
replicated. Those claims are not made.

## 5. Exact next experiment

**Two competing paths, in order:**

**A. Constraint/DP primitive family (coverage).**
Add `PREFIX_CAPACITY`, `INTERVAL_OVERLAP`, `INVERSION_COUNT`, `LIS`, `PEAK_COUNT`,
`ALT_RUN`, `MIN_ABS_DIFF`, `WEIGHTED_SUM` as a first-class schema space; verify
8/8; then run the four-family prior + this family on a five-domain mixed set and
confirm against CM at ≤1.10× ops.

**B. Autonomous schema invention (the deeper goal).**
Instead of hand-designing the schema, let the inventor **synthesize** a new
program family from the failing tasks and verify it under the frozen gate.
Pass: the synthesized family solves ≥50% of the fifth family and is not a
memorized per-task lookup. This is the only path that tests genuine invention
rather than representation expansion.

Recommendation: run **A** to establish the coverage ceiling, then **B** to test
whether CAIN can create the schema itself.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
