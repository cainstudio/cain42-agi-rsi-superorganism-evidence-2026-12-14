# RSI-HOE-2 Standalone External Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External replications completed:** `0` (packaging a kit does NOT count as external replication!)

This directory is a self-contained, pure Python 3.10+ standard-library reproduction package for **FIRME AI CORPORATION's CAIN-42 `RSI-HOE-2`** study. It requires **zero external packages** and **zero CAIN repository imports**, and runs cleanly under `python3 -I` (isolated mode) from any directory.

## Quick Start (Any Machine)

```bash
# 1. Quick 2-lineage replay on frozen drand seeds (~40–60 seconds)
python3 -I repro_hoe2.py --lineages 2

# 2. Independent fresh-seed replication (pick any seed string you like!)
python3 -I repro_hoe2.py --lineages 2 --fresh-seed your-independent-seed-2026

# 3. Full 8-lineage replay matching the frozen study (~4 minutes single-threaded)
python3 -I repro_hoe2.py --lineages 8
```

## Reference Full 8-Lineage Confirmatory Results (`drand_round` in `frozen_seeds.json`, `n=224` solvable tasks across protected `GRID` + `INTERVAL`)

| Arm | Solve Rate | FP (`/256`) | Mean Task Ops |
|---|---:|---:|---:|
| `HUMAN_STATIC` | 0.4062 (91/224) | 31 | 3,272.9 |
| `SHUFFLED_EPISTATIC_CTRL` | 0.3973 (89/224) | 65 | 2,819.2 |
| `FROZEN_META_CAL` | 0.5045 (113/224) | 10 | 3,389.3 |
| `THIRD_ORDER_ADDITIVE_HOE1` | 0.6116 (137/224) | 3 | 3,449.2 |
| **`THIRD_ORDER_EPISTATIC_FULL`** | **0.7277 (163/224)** | **4** | **2,962.1** |

## Invitation for Unaffiliated External Replication

If you are an unaffiliated researcher and run this kit (either on the frozen seeds or with your own `--fresh-seed`), please publish both confirmations **and** disagreements/failures. Only independently executed third-party runs will ever be counted as external replications.
