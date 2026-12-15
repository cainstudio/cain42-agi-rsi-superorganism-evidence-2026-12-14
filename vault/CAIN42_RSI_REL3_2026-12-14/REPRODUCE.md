# Reproduction package — RSI-REL-3

**Status:** internal evidence, not an external replication. External replications: **0**.

## Replay

```bash
cd CAIN42_RSI_REL3_2026-12-14
python3 verify_rel3_offline.py
```

The verifier replays all six arms on all 4,224 tasks, recomputes every rate, exact-piecewise value
and H flag, checks prereg/code hashes, and checks the Merkle root and Ed25519 signature if present.

## Re-run from the frozen preregistration

Copy the directory, delete `CHECKPOINT.jsonl`, `REL3_RESULTS.json`, and `REL3_STATS.json`, then:

```bash
python3 run_rel3.py
```

Do not modify `piecewise_synth.py`, `nonmonotone_synth.py`, `relational_synth.py`,
`compositional_synth.py`, `multi_axis_v2.py`, `tiered_cover_v2.py`, `label_bound.py`, or
`observability_limit.py` between freeze and replay.

## Scope

The piecewise grammar is declared and finite. Exact recovery is exact within it, on constructed
families, one host. `CHECKPOINT_ATTEMPT1_INVALID.jsonl` is an invalid aborted run caused by a
hidden-generator sampling bug; it is preserved but excluded from all results. This is not AGI, RSI,
Level-E evidence, or external replication.
