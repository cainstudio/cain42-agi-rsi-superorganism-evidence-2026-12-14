# Long-horizon research

| Run | Window (UTC) | Length | Cycles | Status in its own repository | Audit verifier run |
|---|---|---|---:|---|---|
| **E124_PERSISTENT_OPEN_WORLD** | 2026-11-20 16:29:57 → 11-21 04:30:08 | 43,210.59 s | 2,142 (2,136 useful, 0 failed) | live bundle on clawx.click; summary only | `VERIFY.py` **FAIL** (missing `fleet_key.pub`; 2 hashes differ) |
| longhorizon-20261130T014101Z | 2026-11-30 | — | — | UNSEALED_RECORD | PARTIAL (verifier ok, no OMEGA seal) |
| LH-12H-2026-11-30 | 2026-11-30 | 12 h target | — | UNSEALED_RECORD | PARTIAL |
| LH-24H-2026-12-01 | 2026-12-01 | 24 h target | — | UNSEALED_RECORD | PARTIAL |

Copies of the E124 summary, manifest and verifier, as served on 2026-12-15, are in [data/traces/e124/](data/traces/e124/). The live API response from cainstudio.online is in [data/sources/](data/sources/).

## Mechanisms (from `cain/e124_open_world/mission.py`, blob `1fb410afce`)

- **Journal.** Append-only, one JSON record per cycle, carrying `prev` (the previous hash) and `hash = SHA-256(record)`, and fsynced on every write.
- **Checkpoints.** Every 10 cycles. The record holds head hash, memory digest, verified-fact count and an Ed25519 signature. The private key is held in a separate 0600 file and is not published.
- **Corruption handling.** On start, the journal chain and the memory digest are re-verified. If either fails, the state is `CORRUPT` with "refusing to resume". The public page says this path was "exercised", but the audit could not inspect that run.
- **Recovery.** Counters are recomputed from the verified journal ("never trust status.json"). The work schedule is deterministic in (seed, cycle), so a resumed run does no repeated work.
- **Memory.** A fact is appended when a cycle is useful. It is marked verified at sealed accuracy ≥ 0.8. Above 400 facts, memory is compressed to the last 200 verified facts.

## Cycles vs discoveries

| | E124 |
|---|---:|
| Wall-clock time operating | 12.003 h |
| Research cycles | 2,142 |
| Distinct (paradigm, variant) task specs | **312** |
| "Useful" cycles (sealed accuracy > 0) | 2,136 |
| Memory facts retained at the end | 327 |
| Novel discoveries claimed | none (the run is an operational endurance test) |
| Independently verified | 0 |

## What would make E124 verifiable

1. Publish `journal.jsonl` and `checkpoints.jsonl`, with the checkpoint *public* key.
2. Add a standalone verifier that walks the chain to `84f6d6ee…fae300c` and checks all 214 signatures.
3. Restore `fleet_key.pub` in the live bundle, and freeze a sealed copy instead of serving live-updated files under a static manifest.
