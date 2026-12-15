# RSI-HO-17 — GUIDED CONSTRUCTION OF A REUSABLE PRIMITIVE VOCABULARY

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`GUIDED_CONSTRUCTION_SUPPORTED`**
**Prereg SHA-256:** `08a193b42cf71fa854989d01ab13fd3b1e62a736c4525f1ba2c61160264fcbdd`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** The latent vocabulary and candidate pool are hand-built.
> The result is about selecting a reusable vocabulary from dev evidence and
> transferring it to new reducers, not about inventing new atoms. Guided
> selection beats a random operator of equal size; the predecessor floors.

## 1. Design

A latent vocabulary of 8 Gen-2 atoms is shared across tasks. Dev uses each
atom with two reducers; held uses the SAME atoms with two different
reducers. Dev tasks are calibrated against Gen-1 (visible splits only).
GUIDED keeps the top-8 Gen-2 atoms by number of dev tasks solved; RANDOM
keeps 8 uniform atoms; FULL keeps all 32.

## 2. Results

| operator | held solve | ops/task |
|---|---:|---:|
| `GEN1` | 0.0000 | 9600 |
| `GUIDED` | 1.0000 | 1049 |
| `RANDOM` | 0.1719 | 1559 |
| `FULL` | 0.9961 | 3318 |

- GUIDED latent-vocabulary recovery: **8.0/8** (random 1.4/8).

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| GUIDED_minus_RANDOM | +0.8281 | [0.774435, 0.881815] | 16/0/0 |
| GUIDED_minus_GEN1 | +1.0000 | [1.0, 1.0] | 16/0/0 |

## 3. Gates

| gate | outcome |
|---|---|
| H1_predecessor | PASS |
| H2_selection | PASS |
| H3_capability | PASS |
| H4_efficiency | PASS |
| H5_recovery | PASS |

## 4. Compute

- 16 seeds; **303,803** actual ops; 1 rejected false-positive candidates.

## 5. Interpretation and limits

If supported, dev evidence identifies a reusable primitive vocabulary and
transfers it to new tasks with the same atoms but different reducers. This
is an improvement of the *construction process*, not just catalog size.
The latent vocabulary and task distribution are constructed; this is not
open-ended invention. No external replication (0).

## 6. Exact next experiment

**Vocabulary discovery without a fixed latent set.** Let the system
propose its own candidate atoms and discover the shared vocabulary from
unlabeled dev tasks, with a random-vocabulary control at equal size.
Falsifier: discovered vocabulary does not beat random on held tasks.
