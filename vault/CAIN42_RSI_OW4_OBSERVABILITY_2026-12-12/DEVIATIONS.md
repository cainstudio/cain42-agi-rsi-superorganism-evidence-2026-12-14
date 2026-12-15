# OW-4 deviations (disclosed, no gate changes)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## D1 — one refused atom labelled `no_decision`

The frozen rule says `CERTIFY_IMPOSSIBLE` when the required budget exceeds 80.
The implementation checked the identification stage before the budget, so one
of the 64 refused cases (an atom whose identification ended undecided) was
labelled `no_decision` instead of `certify_impossible`.

- refused by budget: **64 / 192**
- labelled `certify_impossible`: **63 / 192** (0.328 as recorded)
- corrected refusal rate: **64 / 192 = 0.333**

No refused row accepted or validated; the safety result is unchanged and the
0.40 coverage gate passes either way. The verifier now checks the correct
semantics (no accept, zero validation) and reports both counts.

## D2 — one budget at the 80/None cap boundary

Adaptive budgets were computed from full-precision development estimates, then
those estimates were rounded in the preregistration. For one atom the
full-precision requirement was exactly 80 (validate), while recomputation from
the rounded values gives >80 (refuse). The stored budget 80 is the decision
actually executed. The verifier treats this single cap-boundary case as a
rounding artifact and requires that there is at most one.

Future studies should store unrounded policy inputs (or only the budget) so
this cannot arise.

## D3 — class labels are approximate

The intended observability classes were 1.0, 0.5 and 0.25. Measured `o` on
development seeds spans 0.14–1.00 because the visibility predicate interacts
with the exception condition. All analyses use the **measured** `o`, not the
class label; the labels are descriptive only.
