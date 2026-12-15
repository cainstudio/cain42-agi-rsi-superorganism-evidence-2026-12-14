# RSI-HO-17 — Guided Construction of a Reusable Primitive Vocabulary

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `GUIDED_CONSTRUCTION_SUPPORTED`

## What was run

- A latent vocabulary of **8 Gen-2 atoms** is shared across tasks.
- **Dev** uses each latent atom with two reducers. **Held** uses the *same*
  atoms with two **different** reducers.
- Dev tasks are calibrated against Gen-1 (visible splits only).
- Operators:
  - `GEN1`: predecessor catalog (71 atoms).
  - `GUIDED`: top-8 Gen-2 atoms by number of dev tasks solved (dev evidence).
  - `RANDOM`: 8 Gen-2 atoms sampled uniformly.
  - `FULL`: all 32 Gen-2 atoms (coverage bound).
- 16 fresh seeds; 303,803 actual ops; 1 rejected false-positive candidate,
  **0 accepted false solutions**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho17.py .
```

Recomputes all operator means, both paired contrasts, latent recovery, every
gate, and the false-positive total. Tamper tests: 2/2 detected.

## Results

| operator | held solve | ops/task |
|---|---:|---:|
| GEN1 (predecessor) | 0.0000 | 9600 |
| **GUIDED (dev-selected)** | **1.0000** | **1049** |
| RANDOM (same size) | 0.1719 | 1559 |
| FULL (32 atoms) | 0.9961 | 3318 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| GUIDED − RANDOM | **+0.8281** | [0.7744, 0.8818] | 16/0/0 |
| GUIDED − GEN1 | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |

- Latent-vocabulary recovery: **8.0/8** for GUIDED, **1.375/8** for random.
- GUIDED is also the **cheapest** operator per task, and matches FULL's coverage
  with 8 atoms instead of 32.

## Interpretation

Dev evidence identifies a reusable primitive vocabulary and transfers it to new
tasks that use the *same* atoms with *different* reducers. This is an
improvement of the **construction process**, not just catalog size: at equal
catalog size, guided selection beats random by 0.828 (16/16 seeds).

## Limits

The latent vocabulary and candidate pool are hand-constructed. Transfer is to
new reducers, not new atoms. This is not open-ended invention and not evidence
of AGI, RSI or Level E. No external replication (0).
