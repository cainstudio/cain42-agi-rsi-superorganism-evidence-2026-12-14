# RSI-HO-16d — NONLINEAR RECOVERY AND CALIBRATED AMBIGUITY

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`NONLINEAR_RECOVERY_AND_AMBIGUITY_DEMONSTRATED`**
**Evidence:** `NONLINEAR_RESULTS.json`

## 1. Design

Nonlinear transition family: `s ← (a·s² + b·x + c) mod m`, true parameters
`(2,1,1,11)`. Search grid: `a∈1..3`, `b∈1..3`, `c∈0..2`, `m∈{5,7,11,13}` = 108
hypotheses. 8 dev seeds; 12 fresh held-out seeds (60 tasks).

Each observable is used independently to compute its **consistent set**:
`nl_final`, `nl_sum`, `nl_distinct`.

## 2. Result

| Observable | Consistent set | Size | True rate | Other member rate |
|---|---|---:|---:|---:|
| `nl_final` | `{(2,1,1,11)}` | 1 | 1.0 | — |
| `nl_sum` | `{(2,1,1,11)}` | 1 | 1.0 | — |
| `nl_distinct` | `{(1,2,2,11), (2,1,1,11)}` | **2** | 1.0 | **0.4** |

- **Nonlinear recovery:** the final-state diagnostic uniquely identifies the true
  nonlinear parameters; the inferred family solves 60/60 held-out.
- **Calibrated ambiguity:** the distinct-count observable leaves **two**
  consistent hypotheses. A naive single pick of the wrong one scores **0.4**;
  the true one scores **1.0**. Reporting the set is necessary.

Flags: `nonlinear_recovery = true`, `calibrated_ambiguity = true`.

## 3. What this establishes

| Claim | Status |
|---|---|
| Recover a nonlinear hidden representation | **YES** (`(2,1,1,11)`, 60/60) |
| Detect underdetermination under weak evidence | **YES** (set size 2) |
| Calibrated reporting matters (false member 0.4) | **YES** |
| Open-ended primitive invention | **NO** — family and grid are designed |
| General family synthesis | **NO** |
| RSI / AGI / Level E | **NO** |

## 4. Honest caveats

- Family and search grid are human-designed; the nonlinear form is specified.
- The final-state diagnostic is informative; ambiguity appears only when it is
  replaced by a weaker observable (`distinct`).
- Internal evaluation; no external replication (**0**).
- This is representation inference and calibration, not recursive self-improvement.

## 5. Exact next experiment

**Ambiguity-aware active experiment design.**
- When several hypotheses are consistent, choose the next task that **maximally
  discriminates** them (expected information gain over the consistent set).
- Test whether one targeted task collapses the `nl_distinct` ambiguity
  (selects `(2,1,1,11)`) at minimal extra compute, versus random task order.
- Pass: targeted selection reduces set size to 1 with fewer evaluations than
  random; falsifier: no advantage.

This turns calibrated ambiguity into an active research policy — a genuine step
toward autonomous scientific experimentation.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
