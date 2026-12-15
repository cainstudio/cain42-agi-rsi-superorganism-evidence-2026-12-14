# Strong-start pilot: not run

Written 2026-12-15, before any second-pilot (weak-start) result was analysed.

A strong start uses the human hill climber (HC) as GEN0. The positive control is tuned annealing (SA) minus HC, as
drivers improving the same weak program on the development families. If SA cannot beat HC, the test has not shown it
can detect a better driver, so a null result would be uninterpretable.

| Objective evaluations per instance (E) | Candidates (B) | Runs | HC | SA | SA - HC | SD |
|---|---|---|---|---|---|---|
| 400 | 60 | 6 | 0.332 | 0.334 | +0.002 | 0.077 |
| 400 | 25 | 20 | 0.252 | 0.262 | +0.010 | 0.075 |
| 2000 | 60 | 10 | 0.281 | 0.279 | -0.002 | 0.051 |
| 2000 | 25 | 10 | 0.213 | 0.207 | -0.006 | 0.083 |

No setting reaches the 0.03 smallest effect of interest. Decision: do not run the strong-start pilot.

Limits: small samples, which do not rule out a small SA advantage. This shows that our best human reference is no better
than HC as a driver here. It does not show that no better driver exists. Raw files for the last three rows are in
`strong_start_headroom/` (t, m, n). Raw files for the first row were deleted during scratch cleanup; only the summary remains.
Fix 5 is therefore implemented in the engine (`START=hc`) but its question is unanswered.

## Reproduce the saved rows
Build `ign2` as in the README, and `ign2_long` with the extra flag `-DREFB=20000`. Generations are set to 0, so only the starting and reference drivers run.
```
START=hc E=2000 SAT=27 ./ign2_long lineage <270..279> 60 0 4 pilot   # m_*
START=hc E=2000 SAT=27 ./ign2_long lineage <270..279> 25 0 4 pilot   # n_*
START=hc E=400         ./ign2      lineage <270..289> 25 0 4 pilot   # t_*
```
