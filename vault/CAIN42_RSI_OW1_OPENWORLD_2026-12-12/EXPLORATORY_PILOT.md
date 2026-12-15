# Exploratory pilot for RSI-OW-1 (excluded from confirmation)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** exploratory, n=8, one arbitrary pool. **Not confirmatory.**

## What was run

Seed 7001, eight hash-picked IN-world catalog atoms and eight hash-picked
OUT-world depth-3 compositions, three closed-world arms. It asked whether
active design reaches a wrong singleton more often than passive probing when
the truth is outside the catalog.

## Result

| world:arm | singleton | empty | cap | mean queries |
|---|---:|---:|---:|---:|
| IN:PASSIVE | 5 | 0 | 3 | 9.38 |
| IN:RANDOM | 6 | 0 | 2 | 8.25 |
| IN:ACTIVE | 6 | 0 | 2 | 6.63 |
| OUT:PASSIVE | 3 | 4 | 1 | 5.50 |
| OUT:RANDOM | 5 | 3 | 0 | 6.25 |
| OUT:ACTIVE | 6 | 2 | 0 | 2.38 |

Fresh-probe validation of the six ACTIVE OUT singletons: **4 detected,
2 falsely accepted** (VAL5 and VAL10 identical at this n).

## Why it is preserved

The pilot suggested active design was *more* overconfident (6/8 vs 3/8). The
preregistered confirmatory study (n=128, fresh seeds) found the **opposite**
direction and rejected the hypothesis. The pilot was small-sample noise. It is
kept here so the record shows the pre-confirmatory belief and prevents the
confirmatory result from being presented as expected.

## Reproduce

```bash
python3 cain/meta_evo_v9/pilot_ow1.py
```

Raw output: `PILOT_RAW.json`.
