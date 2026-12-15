# RSI-HO-6 FORENSIC SELECTOR ANALYSIS

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Read-only reanalysis of the frozen 24-seed HO6 raw rows.

## Main finding

HO6 selected `L4_V4_SPECIALIST_QSTAR` on an 8-task validation family. On 5 untouched domains, `LEVEL3_STATIC_Q1` was better by **+0.1369** (95% CI [-0.002594, 0.276404], wins 15/24).

## Selector counterfactuals

| Selector | Mean final | Regret vs oracle | Selection |
|---|---:|---:|---|
| VAL_MAX_HO6 | 0.3274 | 0.3065 | {'Q_STAR_VAL_V5_POOL': 24} |
| VAL_ACCURACY | 0.3274 | 0.3065 | {'Q_STAR_VAL_V5_POOL': 24} |
| VAL_EFFICIENCY | 0.3274 | 0.3065 | {'Q_STAR_VAL_V5_POOL': 24} |
| LEVER_MIN_SIMPLICITY | 0.3839 | 0.2500 | {'LEVEL2_STATIC_Q0': 24} |
| LEVER_MAX_COMPLEXITY | 0.3274 | 0.3065 | {'Q_STAR_VAL_V5_POOL': 24} |
| Q1_FIXED_HUMAN | 0.4464 | 0.1875 | {'LEVEL3_STATIC_Q1': 24} |
| SPECIALIST_FIXED | 0.3095 | 0.3244 | {'LEVEL4_V4_TRAIN_SPECIALIST': 24} |
| COMPLEXITY_PENALTY_0.01 | 0.3274 | 0.3065 | {'Q_STAR_VAL_V5_POOL': 24} |
| COMPLEXITY_PENALTY_0.02 | 0.3274 | 0.3065 | {'Q_STAR_VAL_V5_POOL': 24} |
| COMPLEXITY_PENALTY_0.021 | 0.4464 | 0.1875 | {'LEVEL3_STATIC_Q1': 24} |
| COMPLEXITY_PENALTY_0.03 | 0.4464 | 0.1875 | {'LEVEL3_STATIC_Q1': 24} |
| COMPLEXITY_PENALTY_0.05 | 0.4464 | 0.1875 | {'LEVEL3_STATIC_Q1': 24} |
| COMPLEXITY_PENALTY_0.1 | 0.4464 | 0.1875 | {'LEVEL3_STATIC_Q1': 24} |

Per-seed oracle mean: **0.6339**.

## Hold-one-domain-out

| Held-out domain | Selector mean | Oracle mean | Regret |
|---|---:|---:|---:|
| dynamic | 0.4708 | 0.5917 | 0.1208 |
| automata_pattern | 0.6458 | 0.7188 | 0.0729 |
| symbolic_logic_boolean | 0.7500 | 0.8177 | 0.0677 |
| physics_conservation_ode | 0.6094 | 0.6719 | 0.0625 |
| information_theory_coding | 0.5677 | 0.5990 | 0.0312 |

## Causal conclusion

The failure is in the **selection objective**, not in the candidate pool. Validation solve and lever count both reward the specialist. A complexity penalty of about 0.021 per lever flips the choice to Q1, and a simplicity rule does so directly. This motivates RSI-HO-7 selectors that measure cold-start discovery and penalize architecture complexity, rather than selecting the best current validation performer.

This is exploratory reanalysis of already-confirmatory rows; it is not a new confirmation.
