# OW-2 preregistration revision (pre-data)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## What changed and why

The first OW-2 preregistration (`OW2_PREREGISTRATION_v1_SUPERSEDED.json`,
RFC-3161 stamped) selected eight near-miss primitives that all shared the same
exception condition, `first == -7` (delta +1). The selection rule took the
first feasible condition for every parent, and `first==-7` is first in the
sorted probe alphabet, so it qualified for all eight parents.

That is a structural-diversity confound: the study would have measured
"near-miss on one specific input feature", not near-miss novelty in general.

## Timing and integrity

The defect was found **before any confirmatory data were collected**. No
`OW2_RAW_ROWS.jsonl` or `OW2_RESULTS.json` existed at revision time. The
revision changes only the deterministic selection rule:

- rotate the condition order by parent index;
- rotate the delta order by parent index;
- forbid reusing a condition string across the eight pairs.

The revised preregistration is `OW2_PREREGISTRATION.json` (drand round
6722624, freshly RFC-3161 stamped). The v1 file, its timestamp query/token and
its TSA record are preserved here rather than deleted.

## Honest reading

This is a pre-data design correction, not outcome-dependent selection. It is
recorded so the record shows that v1 existed, what was wrong with it, and that
no results were available when the rule changed.
