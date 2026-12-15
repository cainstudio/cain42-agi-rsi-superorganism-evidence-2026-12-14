# RSI-HO-13 — POST-HOC FACTORIAL DECOMPOSITION

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict (unchanged):** `COMPOSITIONAL_SYNTHESIS_NOT_SUPPORTED`

## 1. The main-effect gate hid the interaction

| causal estimand | effect | 95% CI | W/T/L |
|---|---:|---|---|
| beam_given_two_stage | +0.5729 | [+0.5242, +0.6217] | 24/0/0 |
| two_stage_given_beam | +0.6146 | [+0.5658, +0.6633] | 24/0/0 |
| two_stage_given_no_beam | +0.0417 | [+0.0417, +0.0417] | 24/0/0 |
| three_stage_given_beam_two_stage | -0.0017 | [-0.0658, +0.0623] | 10/4/10 |
| cegis_given_beam_two_three | +0.0069 | [-0.0411, +0.0550] | 8/5/11 |
| beam × two_stage interaction | +0.5729 | [+0.5242, +0.6217] | 24/0/0 |

`two_stage` is inert without the ephemeral beam (effect +0.0417) and large with it (+0.6146). The preregistered main effect averaged the two cells and therefore understated the mechanism. The correct causal statement is conditional, and it is a post-hoc correction, not a preregistered pass.

Cell means (E1): `0000`=0.000, `1000`=0.000, `0100`=0.042, `0010`=0.167, `1100`=0.615, `1110`=0.613, `1111`=0.620.

## 2. Why cross-family selection failed

| family | best E1 | best E3 | E1 − E3 |
|---|---:|---:|---:|
| h0 | 0.5764 | 0.5972 | -0.0208 |
| h1 | 0.6528 | 0.5625 | +0.0903 |
| h2 | 0.6250 | 0.5556 | +0.0694 |
| h3 | 0.7361 | 0.5833 | +0.1528 |

The dev board picked `B_1110_E3` (E3). Three held families favor E1; one favors E3. Hits 1/4, mean regret 0.0781.
Single-family dev selection overfits the efficiency configuration. This is a genuine negative for cross-family selection, not a power problem: the held families disagree systematically.

## 3. False positives

191 candidate programs were flagged by the independent evaluator on hidden_eval and rejected. Accepted false solutions: 0. The engine only sets `solved=True` after acceptance.

## 4. What this addendum does not do

It does not convert the frozen verdict into a success. The next study must preregister the conditional estimand and a multi-family dev board.
