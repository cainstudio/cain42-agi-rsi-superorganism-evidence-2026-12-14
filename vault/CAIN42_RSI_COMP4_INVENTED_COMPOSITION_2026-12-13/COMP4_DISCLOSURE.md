# COMP-4 public disclosure draft

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED**
**External unaffiliated replications: 0**

## What was tested

Whether an invented primitive can be **composed** with an existing mechanism to solve a task
class that neither solves alone. COMP-1/2/3 studied selection; INV-1/2 studied invention. This
is the first test of invention-as-a-component.

## What was demonstrated

1. **A compositional capability gain.** Two families combine a length-gated preprocessing
   primitive (invented in INV-1) with one of the engine's depth-3 recipes. The engine solves
   **0.000** of these tasks at the standard budget and **0.000** at eight times the budget. The
   fitted composition solves **1.000** (128 held-out tasks per family, 0 false positives).
2. **Both components are necessary.** Removing the preprocessing returns solve to 0.000;
   removing the depth-3 generator returns solve to 0.000.
3. **It is not a random pair.** Random compositions solve 0.8% and 3.9%; the fitted ones solve
   100% (b/c 127/0 and 123/0; p ≈ 1e-38).
4. **The procedure transfers.** The same fitting procedure selects a *different* composition for
   the second family (`scale + second-difference peak` vs `shift + drawdown-horner`).
5. **It is cheap.** Fitting costs 36–114 operations versus ~1,039 for the 8× engine.

## What was not demonstrated

- The **composition architecture is declared**; the system fits a preprocessor×generator pair
  within that space. It does not propose the structure from residuals.
- The primitive itself comes from INV-1; COMP-4 invents no new primitive.
- No third-order RSI claim; no external replication.

## Conclusion

Invented primitives are not only standalone solvers: they **compose** with existing mechanisms
to produce capabilities the engine cannot reach at any tested budget, and the composition is
causally necessary and transferable across two different families. The next step is to make the
system *propose* the composition rather than fit one in a supplied space.
