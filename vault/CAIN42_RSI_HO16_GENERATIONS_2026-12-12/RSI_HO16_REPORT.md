# RSI-HO-16 — GENERATIONAL PRIMITIVE COMPOUNDING

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`GENERATIONAL_COMPOUNDING_SUPPORTED`** · **`POLICY_NOT_SUPERIOR`**
**Prereg SHA-256:** `fb23d48622828f3aee53118dd11d0988fd0cdf628f1531dbe222738eb8a01463`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Gen-2 is a *smaller* (32 vs 71) but deeper catalog, tested on
> tasks calibrated so Gen-1 cannot fit the visible splits. This is depth
> compounding, not demonstrated improvement of the construction process: the
> operator is fixed and compute-matched random search is statistically
> indistinguishable.

## 1. Design

Gen-1 has 71 depth-2 atoms; Gen-2 has 32 strictly new depth-2 compositions of Gen-1 atoms (depth up to 4). Tasks are calibrated so no Gen-1 atom x reducer fits the visible splits. 16 dev + 16 held seeds; budgets 800/400.

## 2. Results at 800 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| `BASE` | 0.0000 | 0.0000 | 958 |
| `GEN1` | 0.0000 | 0.0000 | 6374 |
| `GEN2` | 1.0000 | 1.0000 | 1693 |
| `GEN2_RANDOM` | 0.9922 | 1.0000 | 1760 |

## 3. Results at 400 ops

| arm | dev | dev ops/task |
|---|---:|---:|
| `BASE` | 0.0000 | 958 |
| `GEN1` | 0.0000 | 3200 |
| `GEN2` | 0.9688 | 1677 |
| `GEN2_RANDOM` | 0.9375 | 1589 |

## 4. Contrasts

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| 800_GEN2_minus_GEN1 | +1.0000 | [1.0, 1.0] | 16/0/0 |
| 800_GEN2_minus_RANDOM | +0.0078 | [-0.008836, 0.024461] | 1/15/0 |
| 800_held_GEN2_minus_GEN1 | +1.0000 | [1.0, 1.0] | 16/0/0 |
| 400_GEN2_minus_GEN1 | +0.9688 | [0.938968, 0.998532] | 16/0/0 |

## 5. Gates

| gate | outcome |
|---|---|
| H1_floor | PASS |
| H2_compounding | PASS |
| H3_transfer | PASS |
| H4_low_budget | PASS |
| H5_policy | FAIL |

## 6. Compute

- 192 runs; **459,370** actual ops; 7 rejected false-positive candidates.

## 7. Interpretation and limits

If supported, depth compounding is real: a *smaller* Gen-2 catalog solves
tasks the larger Gen-1 catalog cannot fit. This is not simple space
expansion. The structured search policy is reported separately; if it is
not superior, the robust ingredient is the deeper representation.
The construction operator is fixed (depth-2 composition); this is
generational representation compounding, not open-ended RSI. No external
replication (0).

## 8. Exact next experiment

**Success-guided construction operator.** Choose which Gen-1 pairs to
compose using dev-set evidence, and compare against a random operator at
equal Gen-2 size on held tasks. Falsifier: guided composition does not
beat random composition. That would show the successor improves coverage
but not the construction process.
