# COMP-2 provenance and overwrite disclosure

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## What happened

This session authored a first COMP-2 implementation in
`CAIN42_RSI_COMP2_DEPTH3_2026-12-13/` at 14:52–14:57 UTC: a 48-task A/B depth-3 family
(salt 9200 dev, salt 31911 held), prereg hash `ea12f76e…`, manifest hash `2fc4408b…`,
and results ALL10 1.000/826.7 ops, FWD 1.000/833.5 ops, NO_3STAGE 0.000, verdict
`OUTCOME_B_STATIC_ALL_LEVER`.

At 14:58 UTC a **concurrent session** wrote a different COMP-2 study into the same
directory, using the same file names and the same `comp2_depth3.py` module path. Its
preregistration, results, dev file and module replaced the first implementation's files.
The original prereg token (`ea12f76e…`) and its RFC-3161 timestamp are no longer on disk.

## What is preserved

* The concurrent session's study is intact and is the **surviving primary evidence**:
  7 recipes (3 d3, 2 d2, 1 d1, rand), dev seeds 9201–9203, 12 held seeds, budget 1000,
  verdict `STATIC_ALL_LEVER_STRONGEST`.
* Its 120 raw rows were independently re-verified from `COMP2_RESULTS.json` (see
  `verify_comp2_offline.py` and `VERIFY_LOG.txt`): all arm statistics, the recovery rule,
  flags and verdict recompute exactly.
* The first implementation's **code and key numbers** survive only in this record and the
  session log; they are **not** used as confirmatory evidence. The original sealed token
  is lost. No attempt was made to recreate that token or to present the reconstructed
  numbers as the original run.
* The strict shallow-shortcut audit in `COMP2_SHALLOW_AUDIT.json` was run on the
  **surviving** family, not the lost one.

## Integrity classification

This is an **evidence-record collision**, not a scientific result change:

* The surviving study was independently verified.
* The lost run's conclusion (static all-lever strongest) is the same as the surviving
  study's conclusion, but the lost run is not counted as sealed evidence.
* No raw row, report or seal was edited to match another result.
* The original 48-task numbers are retained here only as a provenance note.

## Lesson for V8

Concurrent sessions must use distinct study directories and study IDs before writing
preregistrations. A shared filename is not a lock. The evidence ledger marks the first
implementation as `RECONSTRUCTED_LOST_OVERWRITE` and the surviving implementation as
`VERIFIED_INTERNAL`.
