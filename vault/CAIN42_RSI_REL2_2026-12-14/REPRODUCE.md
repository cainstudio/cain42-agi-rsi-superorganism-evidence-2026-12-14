# Reproduction package — RSI-REL-2

**Status:** internal evidence, not an external replication. External replications: **0**.

## Requirements

* Python 3.11+ with `numpy`
* the repository at the commit containing `cain/meta_evo_v10/nonmonotone_synth.py`
* replay needs no network; freeze used the public drand beacon and the local RFC-3161 service.

## Replay from the sealed files

```bash
cd CAIN42_RSI_REL2_2026-12-14
python3 verify_rel2_offline.py
```

The verifier replays all six arms on all 4,680 tasks, recomputes every rate, exact-relation
recovery, and H flag, checks preregistration/code hashes, and checks the Merkle root and Ed25519
signature if present.

## Re-run from the frozen preregistration

Copy the directory, delete `CHECKPOINT.jsonl`, `REL2_RESULTS.json`, and `REL2_STATS.json`, then:

```bash
python3 run_rel2.py
```

The script resumes from the checkpoint and refuses to invent new seeds when the preregistration
exists. Do not modify `nonmonotone_synth.py`, `relational_synth.py`, `compositional_synth.py`,
`multi_axis_v2.py`, `tiered_cover_v2.py`, `label_bound.py`, or `observability_limit.py` between
freeze and replay.

## Scope

The grammar is declared and finite: ring and XOR forms are added to the REL-1 grammar. Exact
recovery is exact **within this grammar**, on constructed families, one host. It is not open-ended
invention, AGI, RSI, or Level-E evidence. Positive-only hidden examples can make a union
over-approximation look correct on XOR; the primary XOR endpoint is exact relation recovery, not
positive-hidden solve.
