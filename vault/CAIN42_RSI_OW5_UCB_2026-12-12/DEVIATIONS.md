# OW-5 deviations (disclosed, no gate changes)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## D1 — refused atoms labelled `no_decision`

As in OW-4, the implementation checked the identification stage before the
budget, so three refused cases with an undecided stage were labelled
`no_decision` instead of `certify_impossible`.

- refused by budget: **128 / 192 = 0.667**
- labelled `certify_impossible`: **125 / 192 = 0.651**
- no refused row accepted or validated.

H3's refusal gate (≤0.40) fails under either count; no gate changes.

## D2 — a design consequence, not a bug

Selecting 4 low-, 4 mid- and 4 high-`p_det` atoms produced 8/12 atoms below the
certifiability threshold `p_det ≈ 0.024` for an 80-probe budget. The high
refusal rate is the honest consequence of the probe supply, and is reported as
such rather than hidden by widening the gate.

## D3 — budgets

Every UCB and point budget recomputed exactly from the published p0/p_det
values; there was no cap-boundary rounding case in this study.
