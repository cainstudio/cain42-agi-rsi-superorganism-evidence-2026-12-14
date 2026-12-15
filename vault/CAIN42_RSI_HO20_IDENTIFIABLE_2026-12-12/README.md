# RSI-HO-20 — Identifiability-First Vocabulary Discovery

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `IDENTIFIABILITY_FIRST_SUPPORTED`

## What was run

- Every dev task is constructed so **exactly one Gen-1 atom fits its visible
  splits** (long inputs, uniqueness check). Hidden evaluation is never used.
- Hidden vocabulary U: 6 atoms; held targets are **compositions of two U atoms**
  with new reducers.
- Operators:
  - `UNIQUE`: union of the unique fitting atoms (direct identification).
  - `FREQ`: top-6 winners by frequency (HO-19 rule).
  - `RANDOM`: 6 uniform atoms (equal size).
  - `SINGLE`: Gen-1 single-atom search (predecessor).
  - `FULL`: all Gen-1 pair compositions (capped budget).
- 16 fresh seeds; **621,983 actual ops**; 8 rejected false-positive candidates,
  **0 accepted**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho20.py .
```

Recomputes all operator means, both contrasts, recovery, every gate, and the
false-positive total. Tamper tests: 2/2 detected.

## Results

| operator | held solve | ops/task |
|---|---:|---:|
| SINGLE (predecessor) | 0.0000 | 6654 |
| **UNIQUE (identified)** | **1.0000** | **1693** |
| FREQ (top-6 winners) | 1.0000 | 1754 |
| RANDOM (equal size) | 0.0234 | 3394 |
| FULL (all atoms, capped) | 0.1016 | 18067 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| UNIQUE − RANDOM | **+0.9766** | [0.9403, 1.0128] | 16/0/0 |
| UNIQUE − SINGLE | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |

Recovery: **6.0/6** for UNIQUE and **6.0/6** for FREQ.

## Interpretation

Together with HO-19, this isolates **identifiability** as the binding
constraint. When dev tasks are aliased (HO-19), frequency discovery fails
(1.4–3.5/6). When every dev task uniquely identifies its atom, both direct
identification and simple frequency recover the vocabulary 6/6, and the
discovered vocabulary transfers to depth-2 held compositions. RANDOM and the
unconstrained FULL pool fail at the same budget.

The identified vocabulary is also the cheapest operator per task: constraining
the pool to discovered atoms cuts search from 18k ops/task (FULL) to 1.7k.

## Limits

Separability is constructed (long inputs + uniqueness filter), and U is
selected from the given Gen-1 catalog. Held targets are compositions of U by
design. This is a boundary characterization, not open-ended invention. No
external replication (0). Nothing here establishes AGI, RSI or Level E.
