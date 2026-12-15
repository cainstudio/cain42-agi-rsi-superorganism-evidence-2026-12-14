# COMP-3 public disclosure draft

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED**
**External unaffiliated replications: 0**

## What was tested

Whether recursive selection can beat static all-lever execution. COMP-1/COMP-2 tested
**forward** selection and found it cannot: it only adds levers, and extra levers are cheap.
COMP-3 tested the opposite direction — **cost-aware backward elimination** — on three families
with different minimal sufficient bundles.

## What was demonstrated

1. **A cheap backward selector recovers the minimal sufficient bundle.** On a depth-3 family
   it selected a single lever (the three-stage pipeline) at solve 1.000, and on a residual
   family it selected the same one lever at 1.000. The selected bundles match static
   all-lever solve on 24 fresh held-out seeds with 0 false positives.
2. **Pruning cuts total compute at equal capability.** Including the full selection cost,
   the selected bundle uses **0.337×** (depth-3) and **0.370×** (residual) of static
   all-lever's operations.
3. **The selector declines when pruning is a bad idea.** On a depth-2 family the pruned
   bundle is about 5× more expensive than all-lever; the rule kept all ten levers. The
   decision is data-dependent, not a fixed answer.
4. **Forward selection is 2.5–3.0× more expensive** than the selected bundle on the families
   where pruning pays, explaining the COMP-2 negative.

## What was not demonstrated

- No capability gain: solve is identical to static all-lever.
- No new computational primitive.
- No third-order RSI improvement.
- No external replication. Every verifier is same-team.

## Boundary condition

Selection pays only when (i) the sufficient bundle is much cheaper than the full catalog,
(ii) a cheap probe can detect which mechanism is necessary, and (iii) the held-out workload
amortizes the selection cost. When these fail — as on the depth-2 family — static all-lever
remains the better architecture, and the selector correctly says so.

## Conclusion

**Recursive selection has demonstrated value in the backward, cost-aware direction**, as an
efficiency architecture, not as a capability gain. Static all-lever remains the strongest
capability baseline.
