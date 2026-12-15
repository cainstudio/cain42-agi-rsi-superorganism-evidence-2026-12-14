# XCOMP-1 public disclosure draft

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED**
**External unaffiliated replications: 0**

## What was tested

Whether the two **independently invented** primitive classes — length-gated transforms
(INV-1/2/3) and global-context gating (PRIM-2) — compose into a capability that neither class,
and not the engine, can produce alone.

## What was demonstrated

1. **A genuine two-primitive composition.** The target is a length-gated sign flip followed by
   a global-context program: on short inputs count the maxima, on long inputs count the minima
   (and an index-sum variant). The engine solves **0.000** at 1× and 8× budget; the gate alone
   solves 0.000; the global program alone solves 0.000; the composition solves **1.000**
   (128 held-out tasks per family, 0 false positives).
2. **Novelty.** No catalog single atom, 2-stage pair, or depth-3 recipe matches on any task.
3. **Causality.** Ablating either class returns solve to 0.000.
4. **Not a random pair.** Random compositions solve 5.5% and 0.8%; composed 100%
   (b/c 121/0 and 127/0; p ≈ 1e-37).
5. **Transfer.** The same procedure selects different global programs for the two families.
6. **Cost.** 156–256 fitting operations versus 1,157–1,558 for the 8× engine.

## What was not demonstrated

- The composition space (11 preprocessors × 24 global programs) is declared.
- No new primitive is invented here; the study composes two existing invented classes.
- Constructed 1D families; one host; 16 held-out seeds; **0 external replications**.
- No third-order RSI claim.

## Preserved design failures

- Positive scaling is invisible to global-context programs (`count_eq_max(scale(x))` equals
  `count_eq_max(x)`), so the first design was not a composition; it was rejected before freezing.
- A first sign-flip design was not identifiable from its visible splits; short and long
  discriminators were added as a task-structure gate before any scoring.

## Conclusion

The invented primitive vocabulary **accumulates**: two independently synthesized classes
compose, causally and at low cost, to solve a family beyond the engine and beyond either class
alone. The remaining limit is that the synthesis and composition spaces are declared.
