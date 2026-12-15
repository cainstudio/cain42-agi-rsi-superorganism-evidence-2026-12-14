# RSI-HO-56 — cross-family carry-over: NOT SUPPORTED, and the test lacked headroom

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-56-CARRYOVER` · **Prereg SHA-256:** `eeaa2cf801f109f5…` (RFC-3161 verified, frozen before execution)
**Verdict:** **`CARRYOVER_NOT_SUPPORTED`** (C1 ❌ C2 ❌ C3 ✅ C4 ✅) · **External replications: 0**

## Question
Does a counterexample battery that the evaluator harvested on family B (78 inputs, 96 fresh tasks)
give it a head start on family A (96 fresh tasks)? This is the first carry-over (second-order) test
of the HO-53..55 online self-repair mechanism. Prediction (preregistered): C1 fails.

## Result — family A stream
| arm | 1st half true | 2nd half true | wrong accepts (1st / 2nd) | own A-harvest |
|---|---:|---:|---:|---:|
| BASE | 0.542 | 0.479 | 5 / 2 | — |
| EMPTY (HO-55 design) | 0.583 | 0.479 | 2 / 1 | 43 |
| CARRY (+ H_B) | 0.583 | 0.500 | **1 / 0** | 5 |
| CARRY_RAND (+ random, same size) | 0.583 | 0.479 | 2 / 1 | 43 |

* **C1 ❌** first-half CARRY − EMPTY = **0.000** (bar ≥ 0.05).
* **C2 ❌** CARRY − CARRY_RAND first half = 0.000.
* **C3 ✅** no harm: full-stream +0.010.  **C4 ✅** cost 1.069×.

## Diagnosis — the test could not have passed
EMPTY made only **2** wrong accepts in the first 48 A tasks. Carry-over can only help by preventing
wrong accepts that EMPTY still makes, so the largest attainable C1 was **2/48 = 0.042 < 0.05**. The
verifier recomputes this ceiling from the raw rows. Within-family learning on A is fast (BASE 5 wrong →
EMPTY 2 wrong in the first half), which leaves carry-over almost nothing to do.

Directionally, CARRY did what carry-over should: fewer wrong accepts (1 vs 2, then 0 vs 1), and it
needed to harvest only 5 inputs of its own against 43 for EMPTY. That is, the B battery pre-empted most
of what A would have had to learn. **That is a weak, unconfirmed signal, not a result.**

**Correct reading:** carry-over is **not established**. This study is **underpowered by design** (a
preregistration error: the bar exceeded the attainable headroom), so it is **not** evidence that
carry-over is absent either. The negative stands as preregistered.

## Lesson for the method
Before freezing a bar, compute the attainable effect from the control arm's residual error rate on a
pilot. HO-55 gated headroom for the base battery but not for the second-order comparison.

## Next objective — HO-57
Repeat carry-over where headroom is guaranteed: measure EMPTY's first-half wrong-accept rate on a
pilot, choose a family and stream length with ≥ 8 residual wrong accepts (e.g. a lower budget or longer
inputs), and use the **wrong-accept count** (not true-solve) as the primary endpoint with an exact
paired test. The 5-vs-43 harvest gap suggests the right endpoint is *how much the evaluator still has
to learn*, not end accuracy.

## Evidence
`RSI_HO56_PREREGISTRATION.json/.tsq/.tsr` · `RSI_HO56_RESULTS.json` (480 rows) · `verify_ho56_offline.py`
(zero CAIN imports, PASS, recomputes the headroom ceiling) · `VERIFY_LOG.txt` · code
`cain/ho10_power/phase_ho56_carryover.py` · wall 26.0 s.
