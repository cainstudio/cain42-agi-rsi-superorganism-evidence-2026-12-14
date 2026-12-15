# RSI-HO-18 — CANDIDATE GENERATION FROM DISCOVERED PRIMITIVES

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`CANDIDATE_GENERATION_SUPPORTED`**
**Prereg SHA-256:** `633779e422e7b193dc86abc28e9e65285c1b9ef658671b1225bc4624562c8bca`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Held targets are compositions of dev-discovered atoms, and
> the comparison is at equal pool size against random compositions. This tests
> candidate *generation* from discovered structure, not open-ended invention;
> the latent set and composition operator are hand-constructed.

## 1. Design

Dev tasks reveal 8 latent atoms. Held targets are compositions of two
latent atoms with new reducers. PROPOSED samples 32 of 64 LxL
compositions; RANDOM samples 32 of 1024 G2xG2 compositions. Visible-split
calibration against G1∪G2; hidden_eval never consulted.

## 2. Results

| operator | held solve | ops/task |
|---|---:|---:|
| `GEN1` | 0.0000 | 4800 |
| `G2` | 0.0000 | 3384 |
| `PROPOSED` | 0.5938 | 2492 |
| `RANDOM` | 0.0781 | 3330 |

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| PROPOSED_minus_RANDOM | +0.5156 | [0.439211, 0.592039] | 16/0/0 |
| PROPOSED_minus_G2 | +0.5938 | [0.531755, 0.655745] | 16/0/0 |

## 3. Gates

| gate | outcome |
|---|---|
| H1_predecessors | PASS |
| H2_generation | PASS |
| H3_capability | PASS |
| H4_control | PASS |

## 4. Compute

- 16 seeds; **224,093** actual ops; 5 rejected false-positive candidates.

## 5. Interpretation and limits

If supported, dev-discovered primitives constrain the next generation's
composition space, beating random compositions at equal pool size. This
is candidate *generation* from discovered structure, not selection from a
fixed pool. The latent set and task distribution are constructed; this is
not open-ended invention. No external replication (0).

## 6. Exact next experiment

**Unlabeled vocabulary discovery.** Remove the dev task labels and require
the system to cluster/reuse candidate atoms from unlabeled residuals, with
a random-clustering control of equal size. Falsifier: discovered clusters
do not beat random on held tasks.
