# IGNITION-1, second pilot (v2)

**Status: development pilot, not preregistered and not confirmatory. Weak-start lineages are still running; their results are not in this folder yet.**
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0

The first pilot failed two of its own gates. Section 11 of `../PREREGISTRATION_DRAFT.md` listed five changes. Success thresholds did not move.

| # | Change | State |
|---|---|---|
| 1 | Compounding is measured from the first promoted version, not generation 1 | Done. Applies only to lineages with two or more promotions |
| 2 | Every driver spends its full budget, so costs can be compared | Done. The gate stays at a worst spread of 5% |
| 3 | Better mechanism control | Done, with a change from the draft (below) |
| 4 | IGNITE minus FROZEN_G0 on held-out families stays primary, though it was flat | Done |
| 5 | Stronger start | Built, **not run**: see `STRONG_START_NOT_RUN.md` |

**Change from the draft in item 3.** The draft said to remove evolved instructions, matched by random removal. Removing all of them simply restores the original program, and removing random core instructions breaks it. v2 instead undoes the single evolved edit that matters most, and compares that with undoing a different one. A second control applies the same number of random edits to the original.

## Fixed before the run
40 weak-start lineages, replicates 300 to 339, 6 generations, 60 candidates, no early stopping and no extension. The engine, analysis, verifier and settings were hashed at the local time in `FROZEN_BEFORE_RUN.sha256`. That time is our own clock, not an external timestamp. Four test families remain locked and unscored.

## Check it
```
gcc -O3 -march=native -o ign2 ign2.c -lm
./ign2 lineage 300 60 6 4 pilot > rep_300.jsonl
```
