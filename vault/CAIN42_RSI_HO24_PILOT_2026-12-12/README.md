# RSI-HO-24 Pilot — Online Noise Estimation (Inconclusive)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** exploratory pilot, **inconclusive**. Not a confirmatory study.
**Verdict:** `INCONCLUSIVE_PILOT`

## What was tested

Whether a crude online noise estimate (six repeats, `range/2`) preserves the
cost-aware identification advantage from HO-23. Two seeds × three noise levels
(k=1,2,3) × three policies × eight hidden pairs.

## Summary

| k | PASSIVE | UNKNOWN | ORACLE (true k) |
|---|---|---|---|
| 1 | 1.000 @ 40.0 | 1.000 @ 40.0 | 1.000 @ 40.0 |
| 2 | 0.938 @ 44.0 | 0.938 @ 43.3 | 0.875 @ 44.9 |
| 3 | 0.812 @ 55.1 | **1.000** @ 43.3 | **0.750** @ 53.3 |

## Why it is inconclusive

The true-k "oracle" is **not an upper bound**: at k=3 it is worse than the
plug-in estimate. Knowing the true noise level changes the entropy/cost
objective, and a permissive likelihood selects less discriminative probes. The
pilot therefore diagnoses a **plug-in objective flaw**, not an effect of online
estimation. Passive is also near ceiling at low noise, and the sample is two
seeds.

## Next experiment

Maintain a **joint posterior over (hypothesis, noise level)**, average over
noise levels for query selection, and compare against plug-in `k_hat`, true-k
plug-in, and passive in a harder regime. Falsifier: the joint Bayesian policy
does not beat the plug-in policies at equal cost.

## Verify the record

```bash
python3 -I verify_pilot_ho24.py .
```

## Limits

Pilot only; 2 seeds; no preregistration; no confirmatory claim; no external
replication (0). Not evidence about AGI or RSI.
