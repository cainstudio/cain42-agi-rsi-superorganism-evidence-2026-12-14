# PRIM-2 public disclosure draft

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED**
**External unaffiliated replications: 0**

## What was tested

Whether the system can synthesize a **second, structurally different** primitive, rather than
another parameter of the length-gated scaling family studied in INV-1/2/3 and composed in
COMP-4.

## What was demonstrated

1. **A new primitive class: global-context gating.** Programs that compare every element to a
   global aggregate and reduce the mask — `count_eq_max`, `count_eq_min`, `sum_idx_eq_max`.
   The engine solves **0.000** of these tasks at the standard budget and **0.000** at eight
   times the budget: the gap is representational.
2. **The synthesized programs solve them.** 1.000 on 128 held-out tasks per family, 0 false
   positives. The exact program is recovered on 100% of tasks.
3. **Novelty.** No catalog single atom, 2-stage pair, or depth-3 recipe matches on any task
   (0 equivalents).
4. **Causality.** Removing the primitive returns solve to 0.000. Random programs from the same
   grammar reach 2–18%; synthesized-vs-random discordance is 105/0, 112/0, 125/0 (p ≤ 2.5e-32).
5. **Transfer.** The same procedure selects different programs for the three families
   (`eq01/max/sum`, `eq01/min/sum`, `idx_eq/max/sum`).
6. **Cost.** Synthesis costs 22–41 operations versus ~1,200 for the 8× engine.

## What was not demonstrated

- The **grammar** (aggregate × mask × reducer) is declared; the system synthesizes inside it.
  It does not invent the grammar itself.
- Constructed 1D families; one host; 16 held-out seeds; no third-order claim.
- **0 external replications.**

## Conclusion

The invention procedure is **not tied to one template**: two structurally different primitive
classes have now been synthesized (length-gated transforms; global-context gating), each
novel, causal, transferable, and cheap. The remaining limit is the declared grammar, not the
ability to synthesize a new primitive within it.
