# RSI-HO-16 — Generational Primitive Compounding

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `GENERATIONAL_COMPOUNDING_SUPPORTED` · `POLICY_NOT_SUPERIOR`

## What was run

- **Gen-1:** 71 depth-2 atoms built from the 10-op base DSL (HO-15).
- **Gen-2:** 32 *strictly new* depth-2 compositions of Gen-1 atoms (depth up to
  4). The successor catalog is **smaller** than its predecessor (32 < 71).
- Tasks are calibrated so that **no Gen-1 atom × reducer fits the visible
  splits**; `hidden_eval` is never consulted.
- Arms: BASE (10 atoms), GEN1 (71), GEN2 (32), GEN2_RANDOM (compute-matched).
- 16 dev + 16 held seeds; budgets 800 and 400.
- 192 runs; **459,370 actual ops**; 7 rejected false-positive candidates,
  **0 accepted false solutions**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho16.py .
```

Recomputes all arm means, four paired contrasts, every gate, the catalog-size
ordering, and the false-positive total. Tamper tests: 2/2 detected.

## Results at 800 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| BASE (10 atoms) | 0.0000 | 0.0000 | 958 |
| GEN1 (71 atoms) | **0.0000** | **0.0000** | 6374 |
| **GEN2 (32 atoms, deeper)** | **1.0000** | **1.0000** | 1693 |
| GEN2_RANDOM | 0.9922 | 1.0000 | 1760 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| GEN2 − GEN1 (dev) | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |
| GEN2 − GEN1 (held) | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |
| GEN2 − GEN1 (400 ops) | **+0.9688** | [0.9390, 0.9985] | 16/0/0 |
| GEN2 − random | +0.0078 | [−0.0088, 0.0245] | 1/15/0 |

Gen-2 also uses **less than a third** of Gen-1's ops (1693 vs 6374) because the
deeper, smaller catalog reaches the target faster.

## Interpretation

Depth compounds: a smaller, deeper successor catalog covers tasks its larger,
shallower predecessor cannot fit, and does so more cheaply. This is **not**
simple space expansion, because Gen-2 has fewer atoms.

It is also **not** demonstrated recursive self-improvement of the construction
process: the construction operator is fixed (depth-2 composition), and a
compute-matched random search over the same Gen-2 catalog is statistically
indistinguishable. The robust ingredient remains the representation; the search
policy is not the lever.

## Limits

Tasks are calibrated against Gen-1, so the comparison is a coverage test by
construction; the scientific content is the smaller/deeper catalog and its
lower ops. The construction operator is hand-specified. No external replication
(0). Nothing here establishes AGI, RSI or Level E.
