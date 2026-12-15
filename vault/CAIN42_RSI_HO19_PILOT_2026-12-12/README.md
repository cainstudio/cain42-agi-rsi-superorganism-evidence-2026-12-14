# RSI-HO-19 Pilot — Unlabeled Vocabulary Discovery (Negative)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** exploratory pilot, negative. **Not** a confirmatory study.
**Verdict:** `UNLABELED_DISCOVERY_NOT_SUPPORTED_PILOT`

## What was tested

With 3 dev tasks per latent atom, 6 one-off distractors, and no labels, can a
top-6-winners-by-frequency rule recover a latent vocabulary of 6 atoms?

Two vocabularies × 8 seeds, 600-op dev budget. Hidden evaluation is not used.

## Result

| vocabulary | mean recovery (of 6) | min | max |
|---|---:|---:|---:|
| A_hash | 3.50 | 2 | 5 |
| B_diverse | 1.375 | 0 | 3 |

The dev family is behaviourally aliased: many atoms fit the same finite visible
splits, so the winner is not a stable identifier. This is an identifiability
failure, not a search failure.

## Verify the record

```bash
python3 -I verify_pilot_ho19.py .
```

Checks every row's recovery against its discovered/latent sets, re-derives the
top-6 discovery rule from the winner counts, and recomputes the summary.

## Reproduce the pilot

From the repository root:

```bash
python3 -m cain.meta_evo_v9.pilot_ho19
```

## Why it matters

HO-17/18 looked like unsupervised discovery because the vocabulary was clean and
effectively given. This pilot removes that help and fails. The next experiment
must establish dev-set separability **before** claiming discovery, then compare
behaviour-signature clustering against frequency selection and random
clustering of equal size.

## Limits

Pilot only; 8 seeds per vocabulary; no preregistration; no confirmatory claim;
no external replication (0). Not evidence of AGI or RSI.
