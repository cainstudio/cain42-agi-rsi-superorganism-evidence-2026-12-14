# RSI-PGI-5R — powered replication: per-wrong-accept weighting beats pooled weighting on the long-error family

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

- **Study:** `RSI-PGI-5R-POWERED-REPLICATION`
- **Preregistration SHA-256:** `c57bb08ca044fac0…`. It was frozen before execution and RFC-3161 verified. There was no pilot; this is a confirmatory replication of a sealed contrast.
- **Verdict:** **`WEIGHTING_EFFECT_REPLICATED`**. GATE ✅ · P1 ✅ · P2 ✅.
- **Model calls:** 0. **External replications:** 0.

## Why

PGI-5 (ca47dfe94) compared two ways of building a test-input length profile from wrong accepts on the long-error family (LB): **W**, where each wrong accept gets equal weight, and **U**, where all counterexamples are pooled. W scored 0.586 and U 0.560, but W won 207 tasks and lost 179, Holm p = 0.085. That verdict, `NOT_SUPPORTED`, **stands unchanged**.

PGI-5's power estimate (about 1,465 tasks) assumed one fixed harvest. A harvest, however, fixes the whole length profile, so differences between harvests are part of the effect. PGI-5R therefore uses **4 independent harvests**. Each harvest has 120 training tasks and fresh seeds from the public randomness beacon. Each harvest is evaluated on 400 fresh test tasks, 1,600 in total. W and U are taken from `pgi5.py` and frozen.

**Primary tests:**
- **P1:** a pooled exact one-sided sign test of W > U over all tasks (a single test, α = 0.05).
- **P2:** mean(W) ≥ mean(U) in at least 3 of the 4 harvests.

## Result (1,600 test tasks; mean |N| = 72.1)

| Harvest | W | U | LONG | W vs U (tasks won / lost) | Wrong accepts / counterexample inputs |
|---|---:|---:|---:|---:|---:|
| 0 | 0.622 | 0.584 | 0.563 | 184 / 124 | 59 / 186 |
| 1 | 0.654 | 0.607 | 0.577 | 187 / 114 | 59 / 167 |
| 2 | 0.592 | 0.542 | 0.550 | 214 / 116 | 60 / 151 |
| 3 | 0.610 | 0.600 | 0.575 | 165 / 135 | 63 / 169 |
| **Pooled** | **0.619** | **0.583** | **0.566** | **750 / 489, p = 6.2e-14** | |

The other arms, pooled:

| Arm | Mean rejection |
|---|---:|
| SHORT | 0.000 |
| MID | 0.000 |
| RAND | 0.283 |
| U16 | 0.577 |
| W16 | 0.624 |

**Replay wrong accepts:**

| W | U | LONG | RAND |
|---:|---:|---:|---:|
| 643 | 659 | 718 | 727 |

The hypothesis outcomes:
- **P1 ✅**: p = 6.2e-14.
- **P2 ✅**: W ≥ U in all 4 harvests.

## What this establishes

1. **Per-accept weighting is a real improvement to the induction rule on this family.** The gain is +3.6 points pooled, it holds in every harvest, and the test is decisive. PGI-5's 480-task run was simply underpowered. Its estimate (+2.6 points) was smaller and its test failed. Both records stand.
2. **Exploratory, not gated:** the learned profile beats the told band. W beats LONG 780 / 536 (p = 9e-12), and in this replication U also beats LONG, 684 / 617 (p = 0.034). Near-misses with high thresholds differ only on the longest inputs. The learned profile concentrates probes there, while LONG samples lengths 40–80 uniformly. This is **within-band structure** that the rule picks up from experience. It was not preregistered as a hypothesis and needs its own confirmatory test.
3. **The small-harvest weakness seen in PGI-5 did not replicate.** W16 scored 0.624 and U16 0.577. PGI-5's W16 < U16 was one harvest's draw. This is reported, not gated.

## What this does not show

- **One family only.** The short-insufficient family was not rerun here. PGI-5 found W neutral there (0.888 vs 0.884, no harm).
- **Constructed families.** The family is constructed, with errors on long inputs by design. This is adaptation of a fixed rule, not recursive self-improvement.
- **Depends on delayed truth labels** from the training tasks.
- **Not independent.** One host, one team, 0 external replications.

## Compute

79.8 s wall for 4 harvests and 1,600 test tasks. Model calls: 0.

## Evidence

- `RSI_PGI5R_PREREGISTRATION.json` / `.tsq` / `.tsr`
- `RSI_PGI5R_RESULTS.json`: 12,800 rows, plus the 4 harvests and their length profiles.
- `verify_pgi5r_offline.py`: zero CAIN imports, **25/25 PASS**. It recomputes the pooled and per-harvest means, the sign tests, P1/P2 and the verdict, and it re-derives each harvest's length profiles.
- `PGI5R_TAMPER.json`: 7/7 mutations rejected.
- Code: `cain/prior_induction/pgi5r.py`, with `pgi5.py` and the earlier modules hash-bound.
