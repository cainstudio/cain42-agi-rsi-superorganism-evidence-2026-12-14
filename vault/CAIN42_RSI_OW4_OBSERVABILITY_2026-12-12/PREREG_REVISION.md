# OW-4 preregistration revision (pre-data)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## What changed and why

The first OW-4 preregistration (`OW4_PREREGISTRATION_v1_SUPERSEDED.json`)
selected near-miss atoms by intended visibility class, but did not check which
catalog atom was actually accepted. In the v1 development profile, several
"o=1" atoms had an empirical observability of only ~0.12 because the accepted
candle was a *different* catalog atom that already matched the perturbed truth
on most exception probes. The class label therefore did not control `o`; the
candle identity did.

The revised rule accepts a candidate only if the development candle is the
**parent** on every singleton run (`candle_parent_rate == 1.0`). Then
`o = P(visibility predicate | exception probe)` is the intended manipulation:
~1.0, ~0.5 or ~0.25.

## Timing and integrity

No `OW4_RAW_ROWS.jsonl` or `OW4_RESULTS.json` existed at revision time. The v1
preregistration and its RFC-3161 token are preserved in this package.

The revised preregistration is `OW4_PREREGISTRATION.json` (fresh drand round
and RFC-3161 stamp).

## Honest reading

This is a pre-data design correction driven by a measured confound, not by any
confirmatory outcome.
