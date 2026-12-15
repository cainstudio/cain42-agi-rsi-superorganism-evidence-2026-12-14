# COMP-2 public disclosure draft

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED**
**External unaffiliated replications: 0**

## What was tested

Whether a task family can be built that genuinely requires depth-3 composition, and whether
recursive forward selection then recovers the composition-relevant mechanisms that static
all-lever execution already has.

## What was demonstrated

1. **A composition-exposing family exists.** On a family built from `abs_max(diff1(diff1(x)))`
   across eight input regimes, the depth-3 lever is causally necessary: with it, solve is 1.000;
   without it, 0.000. No single other lever, no 2-stage combination, and no compute-matched
   nonrecursive search solves the family (all 0.000; 0 false positives). A depth-2 surrogate
   family is solved at 0.990 without the lever, showing the difficulty is specifically depth-3.
2. **The previous failure was discovery-set blindness.** COMP-1's dev set gave the depth-3 lever
   a marginal gain of exactly 0.000, so no selector could have chosen it. On a separate dev salt
   that exposes the lever, the marginal gain is +1.000 and forward selection finds it in one step.
3. **Static all-lever execution remains strongest.** Forward selection recovered **6 of 10**
   levers, matched static solve (1.000 vs 1.000), and cost **6.14×** the total operations of
   static all-lever once its dev-selection work is charged (327,923 vs 53,376). It did not
   recover all ten levers and did not beat static on capability.

## What was not demonstrated

- No new computational primitive was invented; the family exercises an existing lever.
- No third-order RSI improvement is claimed. A prior audit found the third-order end-to-end
  effect below its preregistered SESOI with a corrected Holm p of 0.096.
- No external replication. Every verifier is same-team.

## Corrections and deviations

- Two candidate depth-3 recipes were rejected before the freeze: one is behaviourally identical
  to a 2-stage function, the other is repaired by the CEGIS lever. Both are preserved.
- The frozen random control was mis-implemented (it drew all dropped levers). A corrected
  post-hoc control gives a random mean of 0.250 and a max of 1.000; only bundles containing the
  necessary lever solve. The primary verdict does not depend on the defective control.

## Conclusion

In this experimental family, **static all-lever execution is the strongest demonstrated
architecture; recursive selection has no demonstrated value under the tested conditions.**
The result is a negative for recursive-selection superiority and a positive for the diagnostic
claim that discovery-set composition, not selector design, was the bottleneck.
