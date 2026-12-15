# Reproduction package — RSI-REL-1

**Status:** internal evidence, not an external replication. External replications: **0**.

## Requirements

* Python 3.11+ with `numpy`
* the repository at commit containing `cain/meta_evo_v10/relational_synth.py`
* no network access is required to replay the frozen rows; only the initial preregistration used
  the public drand beacon and the local RFC-3161 timestamp service.

## Replay from the sealed files

```bash
cd CAIN42_RSI_REL1_2026-12-14
python3 verify_rel1_offline.py
```

The verifier replays all five arms on all 5,952 tasks, recomputes every rate and every H flag,
checks the preregistration/code hashes, checks the Merkle root and Ed25519 signature if the
manifest is present, and prints `REL1 VERIFIED` on success.

## Re-run the experiment from the frozen preregistration

The test seeds are already frozen in `REL1_PREREGISTRATION.json`. To re-execute the same frozen
protocol without the original rows, copy the study directory, delete `CHECKPOINT.jsonl`,
`REL1_RESULTS.json`, and `REL1_STATS.json`, and run:

```bash
python3 run_rel1.py
```

The script resumes from the checkpoint and refuses to invent new seeds when the preregistration is
present. Do not modify `relational_synth.py`, `compositional_synth.py`, `multi_axis_v2.py`,
`tiered_cover_v2.py`, `label_bound.py`, or `observability_limit.py` between freeze and replay.

## Scope

The relational grammar is declared and finite. The result is exact recovery **within that
grammar**, on constructed families, on one host. It is not open-ended relational invention and it
is not AGI, RSI, or Level-E evidence. The f=0 control uses a wide declared lattice because the
original `O.build_domain()` is too sparse to contain arbitrary joint probes.
