# RSI Active-Probing Reproduction Suite — Index

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External replications recorded: 0.**
**A local run is internal validation, not replication.**

## What this is

A single entry point for the four dependency-free active-probing reproduction
kits. One command re-runs each kit's standalone verifier, verifies each kit's
Merkle manifest signature, and records the canonical external-replication count.

| kit | substrate | internal result |
|---|---|---|
| v1 | 12 integer-list atoms | active 0.723 vs passive 0.393 @1 |
| v2 | + fixed/random/reversed | active +0.293 over adaptive random @1 |
| v3 | 10 string atoms | active 0.593 vs passive 0.343 @1 |
| v4 | 20 string atoms + noise | active 0.720 vs passive 0.360 @4 |

## Run the whole suite

```bash
python3 -I verify_suite.py
```

This writes `REPRO_SUITE_INDEX.json` and `REPRO_SUITE_INDEX.md` and checks:

1. each kit's verifier exits 0 and its internal verification is PASS,
2. each kit's Merkle manifest signature verifies,
3. the canonical ledger's external-replication count.

Each kit is also independently runnable: `python3 -I <kit_dir>/verify_kit*.py`.

## What counts as replication

Only an unaffiliated party running a kit and recording the output hash in the
canonical append-only ledger (`CAIN42_EXTERNAL_REPRODUCTIONS.json`) counts.
Operator-run, operator-controlled CI, or CAIN-internal execution is **internal
validation**. The ledger currently records **0** external replications, and the
review status confirms independence is not established.

## Why this exists

The internal experiment loop was producing more variants than external evidence.
This index freezes the suite at four adversarially controlled kits, makes the
whole suite verifiable in one command, and points to the only action that can
advance the claim: an unaffiliated run.

## Limits

No new capability claim. Internal validation and cryptographic sealing establish
record integrity, not scientific truth. Independent scientific validation
remains 0.
