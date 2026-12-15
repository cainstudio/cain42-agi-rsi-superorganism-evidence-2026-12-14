# IGNITION-1, second pilot (v2): results

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

**Development pilot. Not preregistered with an outside timestamp, not confirmatory, not a replication.**

## The answer

We can improve an improver once. We found no evidence that the improved improver then speeds up its own further improvement.

After six generations, evolved improvers clearly beat the weak one they started from. But lineages that used their own improved versions did no better than lineages that kept using the original improver. Nearly all of the gain came in one jump, to about the level of simple human designs, and then stopped.

## Results

40 of 40 lineages completed, 6 generations each. Scores: 0 is random search, 1 is a long annealing reference. The bar is a mean of at least +0.03 with a 95% interval above zero. Permutation p-values are one-sided and not corrected for multiple tests.

| Question | Difference | 95% interval | p | Lineages | Met the bar |
|---|---:|---|---:|---:|---|
| **P1** Does the last improver beat the original at equal cost? | +0.217 | +0.190 to +0.243 | <0.0001 | 40 | yes |
| **P2** Does undoing its key edit hurt more than undoing another edit? | +0.108 | +0.066 to +0.152 | <0.0001 | 40 | yes |
| **P3** Does P1 hold on two held-out problem families? | +0.228 | +0.198 to +0.258 | <0.0001 | 40 | yes |
| **P4** Does a lineage using its own improved improvers beat one that keeps the original? | +0.003 | −0.003 to +0.009 | 0.18 | 40 | **no** |
| **S1** Compounding: does the last improver beat the first improved one? | +0.001 | −0.021 to +0.029 | 0.48 | 24 | **no** |
| **S1b** The same, on held-out families | +0.002 | −0.021 to +0.032 | 0.46 | 24 | **no** |
| **S2** Does continued self-use beat stopping after generation 1? | +0.002 | −0.004 to +0.007 | 0.30 | 40 | **no** |
| **S3** Does inheriting the improved program help? | +0.032 | +0.001 to +0.070 | 0.061 | 40 | inconclusive (below) |
| **S4** Last improver against tuned human annealing | −0.003 | −0.021 to +0.013 | 0.64 | 40 | **no**, about level |
| **S4b** Last improver against a human hill climber | −0.008 | −0.025 to +0.006 | 0.83 | 40 | **no**, about level |
| **S5** Last improver against random search | +0.340 | +0.324 to +0.352 | <0.0001 | 40 | yes |
| **S6** Last improver against the same number of random edits | +0.255 | +0.208 to +0.298 | <0.0001 | 40 | yes |

S3 narrowly satisfies the written rule, but its permutation test does not reach 0.05. We count it as inconclusive.

## The test's own checks

| Check | Result |
|---|---|
| Equal cost, worst spread at most 5% | pass, 1.75% (the first pilot failed this) |
| Positive control: human annealing beats the original | pass, +0.220 |
| Negative control: random edits do not help | pass, −0.038 (the first pilot's control failed) |
| Original verifier, `verify2.py` | **19 of 20 pass, 1 fail**, explained below |
| Corrected verifier, `verify2_1.py` | all pass; 4 of 4 tampering tests caught |
| Two lineages re-run (305 and 338) | byte-identical |

**The one failure.** The rule check compares "promoted" with "gain above zero". In lineage 312 the gain was 0.0000047, which the row file rounds to 0.00000. The engine was right and the check read a rounded number. `verify2_1.py` was written after seeing this. The original verifier and its output are kept. Leaving lineage 312 out changes no conclusion.

## Limits

- **There was little room left to improve.** In the 24 lineages used for S1, the first improved version already scored 0.339, against 0.342 for the human hill climber. The compounding result applies to this setup and does not show that compounding is impossible elsewhere.
- **The start was deliberately weak.** The strong-start pilot was not run: see [STRONG_START_NOT_RUN.md](STRONG_START_NOT_RUN.md).
- Small constructed problems, one engine, internal work.
- Four confirmation families are still locked and unscored.

**Not ready to freeze.** A confirmatory run on this design could only repeat a known null for P4 and S1. The next version needs a task where a better improver than the human ones is known to exist, so that compounding has room to appear.

## What changed from the first pilot

| # | Change | State |
|---|---|---|
| 1 | Compounding is measured from the first promoted version, not generation 1 | Done. Applies to lineages with two or more promotions |
| 2 | Every driver spends its full budget | Done |
| 3 | Better mechanism control | Done, with a change from the draft (below) |
| 4 | P4 stays primary, though it was flat | Done |
| 5 | Stronger start | Built, not run |

Success thresholds did not move. **Change from the draft in item 3:** removing all evolved instructions simply restores the original program, and removing random core instructions breaks it. v2 instead undoes the single evolved edit that matters most, and compares that with undoing a different one.

The engine, analysis, verifier and settings were hashed before the run in `FROZEN_BEFORE_RUN.sha256`, using our own clock, and were published in this repository before the results were analysed.

## Check it
```
python3 -I verify2_1.py check pilot_rows pilot_results.json
python3 -I verify2_1.py tamper pilot_rows pilot_results.json
gcc -O3 -march=native -o ign2 ign2.c -lm
./ign2 lineage 305 60 6 4 pilot | cmp - pilot_rows/rep_305.jsonl
```
Exact bytes can differ with another compiler, processor or maths library.
