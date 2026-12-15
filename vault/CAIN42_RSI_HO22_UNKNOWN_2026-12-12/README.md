# RSI-HO-22 — Active Identification with an Unknown Readout

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `UNKNOWN_READOUT_ACTIVE_SUPPORTED`

## What was run

- Hypotheses are **(atom, reducer) pairs**: 103 atoms × 11 reducers = **1,133**.
- The system observes `reducer(atom(x))`; **neither component is known**.
- 8 hidden pairs, separable via a fixed **13-probe diagnostic library** included
  in every 600-probe pool.
- Modes, same query budget (cap 20): `PASSIVE` (fixed random order), `RANDOM`
  (random each step), `ACTIVE` (max entropy of the hypothesis partition).
- 12 seeds × 8 hidden pairs = 96 runs/mode; **1,764 queries**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho22.py .
```

Recomputes success rates, mean queries, paired gains, every gate, and the query
total. Tamper tests: 2/2 detected.

## Results

| mode | success@10 | success@20 | mean queries |
|---|---:|---:|---:|
| PASSIVE | 0.708 | 0.760 | 8.000 |
| RANDOM | 0.760 | 0.792 | 7.375 |
| **ACTIVE** | **1.000** | **1.000** | **3.000** |

| paired (12 seeds) | estimate | 95% CI |
|---|---:|---|
| ACTIVE − PASSIVE success@10 | **+0.2917** | [0.2526, 0.3308] |
| ACTIVE − PASSIVE queries | **−5.000** | [−5.589, −4.411] |

## Interpretation

Active design scales to an **unknown readout**: at 1,133 hypotheses, the system
identifies both the atom and the reducer in **3.0 queries** on average, versus
8.0 for passive and 7.4 for adaptive random. Success@10 goes from 0.708
(passive) to 1.000 (active). The gain comes from choosing the diagnostic probes,
not from more compute.

## Limits

The 13-probe diagnostic library is constructed and included in every pool;
hidden pairs are calibrated as separable via it. There is no observation noise
or per-query cost. This is active experiment design on a constructed substrate,
not open-ended science. No external replication (0). Nothing here establishes
AGI, RSI or Level E.
