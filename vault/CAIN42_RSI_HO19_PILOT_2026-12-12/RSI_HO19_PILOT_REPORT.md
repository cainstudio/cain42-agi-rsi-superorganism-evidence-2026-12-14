# RSI-HO-19 PILOT — Unlabeled Vocabulary Discovery Is Not Identifiable Here

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** exploratory pilot, negative result. **Not** a preregistered confirmatory study.
**Verdict:** `UNLABELED_DISCOVERY_NOT_SUPPORTED_PILOT`

## 1. Why this pilot

HO-17/18 showed that a vocabulary can be selected and reused when dev tasks are
clean and the latent atoms are effectively given. The next step was to remove
that help: 3 dev tasks per latent atom, 6 one-off distractor tasks, and a
top-6-winners-by-frequency discovery rule. The question: is the latent
vocabulary identifiable from unlabeled dev winners?

## 2. Design

- Two candidate vocabularies:
  - `A_hash`: 6 atoms selected by hash from the Gen-1 catalog.
  - `B_diverse`: 6 structurally different atoms (`diff`, `prefix_sum`, `rle`,
    `sign`, `sort`, `abs`).
- Per seed: 18 dev tasks from the vocabulary (3 reducers each) + 6 distractor
  tasks from non-vocabulary atoms.
- Discovery: run the single-atom search on each dev task; take the top-6 winner
  atoms by frequency.
- 8 seeds per vocabulary; 600-op dev budget; hidden evaluation never used.

## 3. Raw result

| vocabulary | mean recovery (of 6) | min | max |
|---|---:|---:|---:|
| A_hash | **3.50** | 2 | 5 |
| B_diverse | **1.375** | 0 | 3 |

Full per-seed discoveries and winner counts are in
`RSI_HO19_PILOT_RESULTS.json`.

## 4. Diagnosis

The dev family is **behaviourally aliased**: on 6–8 short examples with coarse
reducers, many different atoms fit the same visible splits. The search winner
is therefore not a stable identifier of the latent atom. Two independent
vocabulary choices fail in different ways, so this is not a single unlucky
catalog: the identification problem itself is underdetermined.

Frequency adds little because the aliased competitors also win multiple tasks.
Increasing repetitions or choosing "diverse" atoms did not fix it (the diverse
set was worse, 1.375/6).

## 5. What this teaches

- HO-17's discovery was easy because the latent vocabulary was effectively
  given and the dev tasks were clean. With distractors and no labels, winner
  frequency is not a discovery mechanism.
- The bottleneck is **identifiability**, not selection or search. A discovery
  method cannot recover a vocabulary that the dev data do not distinguish.
- This is a boundary result for the current substrate and a caution against
  claiming "unsupervised primitive discovery" from clean constructed tasks.

## 6. Exact next experiment (identifiability first)

Before any discovery claim, construct a dev set with a **preregistered
separability criterion**: every latent atom must have a unique behavioural
signature on the dev probes, and no non-latent atom may match all of a latent
atom's dev tasks. Then compare:

1. behaviour-signature clustering (discovery),
2. frequency selection (current rule),
3. random clustering of equal size.

Only if discovery beats random clustering on held tasks under the separability
criterion does an unsupervised-discovery claim become admissible. Falsifier:
discovery does not beat random even when the dev set is separable.

## 7. Limits

Pilot only; 8 seeds per vocabulary; no preregistration; no confirmatory claim;
no external replication (0). The result is about identifiability on this
constructed substrate, not about AGI or RSI.
