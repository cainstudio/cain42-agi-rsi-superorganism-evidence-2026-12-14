# RSI-META3-1 — Standalone External Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
**External replications completed:** `0`

## What this kit reproduces

Pure Python 3 standard library only (zero CAIN imports, zero pip packages). Runs in ~10 seconds on a single CPU core:

1. Evolves the Causal Self-Diagnosing Third-Order Meta-Discovery Engine (`CDME-3`) from bare Gen-0 (`DIRECT` only) across 4 generations on Domain A (1D Integer Sequences).
2. Evaluates `O3_EVOLVED`, `O2_HAND_QAB`, `O2_HAND_BQA`, `INV2_STYLE`, and `BASE_STATIC` on 16 confirmatory seeds (192 tasks, including INV-2's `N8`/`H12` boundary, mixed affine-multiplicative tasks, compositional piecewise-algebraic branches, PRIM-30 OOD twins, shifted recall, and non-expressible controls).
3. Tests zero-shot algorithm transfer and cold-start Gen0→Gen3 evolution on two completely different data structures: **Weighted Undirected Graphs** (`144` tasks) and **2D Integer Matrices** (`144` tasks).

## How to run (isolated mode, zero external dependencies)

```bash
# 1. Reproduce the exact frozen drand seeds from preregistration 54b37af8...
python3 -I reproduce_meta3.py

# 2. Independently test on fresh unseen seeds
python3 -I reproduce_meta3.py --fresh-seed 20261214
```

## Offline verification of the full sealed study bundle

```bash
python3 -I ../verify_meta3_offline.py --tamper-test
```
