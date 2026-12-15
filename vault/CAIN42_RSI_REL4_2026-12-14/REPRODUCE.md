# Reproduction package — RSI-REL-4

**Status:** internal evidence, not an external replication. External replications: **0**.

## Replay

```bash
cd CAIN42_RSI_REL4_2026-12-14
python3 verify_rel4_offline.py
```

Replays all six arms on all 4,512 tasks, recomputes every rate/exact value/H flag, checks
prereg/code hashes, and verifies the Merkle root and Ed25519 signature if present.

## Re-run from the frozen preregistration

Copy the directory, delete `CHECKPOINT.jsonl`, `REL4_RESULTS.json`, `REL4_STATS.json`, then:

```bash
python3 run_rel4.py
```

Do not modify `multiregion_synth.py`, `piecewise_synth.py`, `nonmonotone_synth.py`,
`relational_synth.py`, `compositional_synth.py`, `multi_axis_v2.py`, `tiered_cover_v2.py`,
`label_bound.py`, or `observability_limit.py` between freeze and replay.

`CHECKPOINT_ATTEMPT1_INVALID.jsonl` is an invalid aborted run caused by a narrow-region sampling
bug; it is preserved but excluded from all results. This is not AGI, RSI, Level-E evidence, or
external replication.
