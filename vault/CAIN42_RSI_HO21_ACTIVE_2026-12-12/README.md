# RSI-HO-21 — Active Probe Design for Primitive Identification

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `ACTIVE_PROBING_SUPPORTED`

## What was run

- Candidate set: **103** atoms (Gen-1 ∪ Gen-2).
- The system observes `sum(atom(x))` for inputs it chooses.
- 8 hidden Gen-2 atoms, calibrated as separable under the probe pool.
- Probe pool: 200 short lists (length 3–4); cap 20 queries.
- Modes, same query budget:
  - `PASSIVE`: fixed random order of probes.
  - `RANDOM`: a random probe at each step.
  - `ACTIVE`: the probe maximizing the entropy of the candidate partition.
- 12 seeds × 8 hidden atoms = 96 runs per mode; 915 queries; 94,245 candidate observations.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho21.py .
```

Recomputes success rates, mean queries, paired gains, every gate, and the query
total. Tamper tests: 2/2 detected.

## Results

| mode | success@5 | success@10 | mean queries |
|---|---:|---:|---:|
| PASSIVE | 0.833 | 0.927 | 3.865 |
| RANDOM | 0.833 | 0.938 | 3.854 |
| **ACTIVE** | **1.000** | **1.000** | **1.812** |

| paired (12 seeds) | estimate | 95% CI |
|---|---:|---|
| ACTIVE − PASSIVE success@5 | **+0.1667** | [0.0962, 0.2372] |
| ACTIVE − PASSIVE queries | **−2.052** | [−2.871, −1.233] |

## Interpretation

Information-guided probe selection identifies the hidden primitive with
**~53% fewer queries** and a higher success rate at a 5-query budget, while
remaining non-inferior at 10 queries. This is the step from *being given
identifiability* (HO-20) to *engineering it*: the system chooses the experiments
that separate its hypotheses.

## Limits

The hidden atoms are calibrated as separable, the candidate catalog and query
pool are constructed, and the readout is a fixed `sum`. There is no observation
noise or query cost. This is active experiment design on a constructed
substrate, not open-ended science. No external replication (0). Nothing here
establishes AGI, RSI or Level E.
