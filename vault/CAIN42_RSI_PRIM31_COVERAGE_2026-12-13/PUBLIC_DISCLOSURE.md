# RSI-PRIM-31 — Public Scientific Disclosure

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-31-COVERAGE-CONSTRAINED-THIRD-ORDER`
**Parent:** PRIM-30 (`e93fbcbb1`)
**Prereg payload SHA-256:** `f5a8c525e5d3e3f548bdc5c1753ffe9944dbf418c3d365d15cb612c153e57ffe`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**External replications:** `0`

**Verdict:** **`COVERAGE_THIRD_ORDER_NOT_SUPPORTED`**

PRIM-31 tested the obvious repair to PRIM-30's third-order failure: constrain the controller to preserve capability coverage across every regime type the task grammar can generate, including an unseen `STATEFUL` regime. The confirmatory result is negative, and it is preserved.

## What happened

- The coverage-constrained selector evaluated **50** candidate second-order policies.
- **Zero** were eligible: **32** fell more than 0.005 below the default on development solve; **18** failed the per-regime coverage constraint on `UNSEEN` or `MIX`.
- The selector fell back to the default. T3C is therefore identical to the second-order default, and the preregistered improvement conditions (H1–H3) cannot hold.
- The fallback default had **2/24** hidden-wrong accepts on the confirmatory hold streams (mean `0.083` per stream), so H6 (zero false positives) also failed.

## What the failure teaches

1. **The coverage constraint was infeasible.** It required 90% of the *best fixed strategy per regime*. The default itself cannot meet that on `MIX` and `UNSEEN`; the best fixed strategies reach `0.75` and `0.50`, while the portfolio reaches about `0.62` and `0.21`. A feasible constraint must be **default-relative** (“no more than 0.05 below the current process on any regime”), not “beat the best fixed strategy on every regime”.
2. **The budget was not hard.** The 1×/2×/5× arms overshot their targets (`1,914–5,212` ops/task vs a `408`-op 2× target) because the portfolio checks the cap only before starting a strategy. H4 is an implementation failure, not a valid compute-matched result.
3. **The default has a fresh-seed false positive.** One hidden-wrong program was accepted on 12 hold streams. It is small but real and must be added to the adversarial failure register.
4. **PRIM-30's failure replicates.** The frozen PRIM-30 policy still gains on S1/S2 (`0.850 → 0.867`) and still loses on independent S3 (`0.865 → 0.762`) and new S4 (`0.855 → 0.770`) because it disables the primitive strategy. The diagnosis is robust to fresh seeds.

## The positive result

The **sub-invention trigger** worked. The inherited library solved `0/48` new-factor-pair depth-4 tasks. Anchor-prescreened library lookup plus bounded flat search solved **48/48** at `1,009.8` ops/task versus `910.0` for flat search (`1.11×`). The trigger recovered cold-start composition at a small overhead instead of failing or paying a large library-scan cost.

## What is not claimed

- No third-order improvement is demonstrated.
- No compute-matched adaptive advantage is demonstrated.
- No successor is promoted.
- External replication remains zero.

## Next experiment

RSI-PRIM-32: default-relative coverage, a hard per-task budget with cost-aware skipping, isolation of the `2/24` false positives into a named adversarial case, and reuse of triggered programs as inherited primitives. A new preregistration and new held-out seeds are required. The PRIM-31 negative result must not be overwritten.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
