# OW-3 preregistration revisions (all pre-data)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

No `OW3_RAW_ROWS.jsonl` or `OW3_RESULTS.json` existed at any revision. All
superseded files and their RFC-3161 tokens are preserved in this package.

## v1 → v2

- v1 selected all six "deep" atoms on the same exception condition
  (`second==-7`); the rule was changed to rotate conditions across parents.
- v1's model `p0 = (1−q)^k` ignored the cap: an undecided run cannot
  false-accept. v2 used `p0 = P(singleton after k) · (1−q)^k`.
- The validation ceiling was extended from 40 to 60 probes.

## v2 → v3

- v2's "deep" stratum selected parents that **never** singleton
  (`single_rate_dev = 0`), because the selection ranked by `k` and the maximum
  `k` is the cap. The stratum was degenerate: those atoms cannot false-accept.
- `DESIGN_AUDIT.md` measured the depth distribution: 70 atoms identify in
  1.0–2.5 queries, 33 never identify, nothing in between. Depth
  stratification is infeasible in this substrate.
- v3 drops depth strata and uses 4 low-q, 4 mid-q, 4 high-q atoms with distinct
  conditions. The risk target is 0.15, the validation ceiling 80, and the
  policy floor 0.20. The depth term of the model is not tested.

## Honest reading

These are pre-data design corrections driven by substrate properties and cap
semantics, not by confirmatory outcomes. The final study is narrower than the
original plan: it tests risk calibration and an adaptive budget across
exception frequency, not across identification depth.
