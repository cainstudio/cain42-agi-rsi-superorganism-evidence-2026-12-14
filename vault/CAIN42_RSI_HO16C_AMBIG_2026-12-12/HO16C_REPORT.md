# RSI-HO-16c — AMBIGUITY CALIBRATION UNDER WEAK EVIDENCE

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`AMBIGUITY_NOT_DEMONSTRATED`** (hypothesis falsified: over-identified)
**Evidence:** `AMBIGUITY_RESULTS.json`

## 1. Hypothesis

With most aggregates withheld, `(a, m)` should be **underdetermined**, and a
calibrated synthesizer should report a consistent set rather than a confident
single guess.

## 2. Result

| Weak evidence | Consistent set | Size | True `(3,7)` in set | True rate |
|---|---|---:|---:|---:|
| `sum` + `distinct` | `{(3,7)}` | **1** | yes | 1.0 |
| `sum` only | `{(3,7)}` | **1** | yes | 1.0 |

Even a **single aggregate** (`sum`) uniquely identifies `(a, m)` across 12 dev
seeds × 6 train inputs. The weak-evidence hypothesis is **false** for this
family.

## 3. What this means

- The representation is **over-identified**, not underdetermined: the state-sum
  sequence is highly sensitive to `(a, m)`.
- The HO-16/16b inference result is therefore **robust** — it did not depend on
  a rich aggregate set or the final-state diagnostic.
- Ambiguity calibration remains **untested**, because this family cannot exhibit
  it.

## 4. Honest caveats

- The family is automata-specific with a linear-modular transition.
- The aggregate functions are human-designed.
- Internal evaluation; no external replication; not RSI/AGI.

## 5. Exact next experiment

**Construct a genuinely underdetermined family.**
- Option A: a transition with a symmetry (e.g., `s ← (a·s + x) mod m` where two
  `(a, m)` pairs produce identical outputs on all available aggregates).
- Option B: a nonlinear transition with more parameters than independent
  constraints (e.g., `s ← (a·s² + b·x + c) mod m`).
- Then require the synthesizer to return the **consistent set** and to report
  calibrated uncertainty; falsifier: it returns a single confident wrong answer.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
