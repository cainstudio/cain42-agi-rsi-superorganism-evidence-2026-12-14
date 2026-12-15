# RSI-HO-18 — Candidate Generation from Discovered Primitives

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `CANDIDATE_GENERATION_SUPPORTED`

## What was run

- Dev tasks reveal a latent vocabulary of 8 atoms (HO-17 protocol).
- **Held** targets are *compositions of two latent atoms* with new reducers:
  `reducer( l_j( l_i(x) ) )` — depth-4 relative to the base DSL.
- Held tasks are calibrated so that neither Gen-1 (71 atoms) nor Gen-2
  (32 atoms) fits the visible splits; `hidden_eval` is never consulted.
- Candidate pools of equal size **K = 32**:
  - `PROPOSED`: 32 compositions sampled from the 64 pairs of discovered atoms.
  - `RANDOM`: 32 compositions sampled from the 1024 pairs of Gen-2 atoms.
  - `GEN1` / `G2`: predecessor catalogs (controls).
- 16 fresh seeds; **224,093 actual ops**; 5 rejected false-positive candidates,
  **0 accepted false solutions**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho18.py .
```

Recomputes all operator means, the PROPOSED−RANDOM contrast, every gate, pool
sizes, and the false-positive total. Tamper tests: 2/2 detected.

## Results

| operator | held solve | ops/task |
|---|---:|---:|
| GEN1 (predecessor) | 0.0000 | 4800 |
| G2 (immediate predecessor) | 0.0000 | 3384 |
| **PROPOSED (discovered-atom pairs)** | **0.5938** | **2492** |
| RANDOM (Gen-2 pairs, same size) | 0.0781 | 3330 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| PROPOSED − RANDOM | **+0.5156** | [0.4392, 0.5920] | 16/0/0 |
| PROPOSED − G2 | **+0.5938** | [0.5318, 0.6557] | 16/0/0 |

## Interpretation

Dev-discovered atoms constrain the *next* generation's composition space: at
equal pool size, compositions of discovered atoms solve **0.594** of depth-4
held tasks versus **0.078** for random compositions. The predecessors floor.
This is candidate **generation** from discovered structure, not selection from
a fixed pool — and it is also the cheapest operator per task.

## Limits

The latent set and the composition operator are hand-constructed; held targets
are compositions of dev-discovered atoms by design. This is not open-ended
invention and not evidence of AGI, RSI or Level E. No external replication (0).
