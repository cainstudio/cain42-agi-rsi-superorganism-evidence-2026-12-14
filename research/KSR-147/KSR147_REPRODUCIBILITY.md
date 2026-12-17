# KSR-147 — reproducibility

All KSR-147 Phase 1 results are synthetic Monte-Carlo simulations, reproducible from this directory with
no CAIN code. Three engines exist and agree on substance:

| file | role | imports CAIN? |
|---|---|---|
| `r7_independent_verify.py` | independent cross-check (Bayesian, sandwich, misspecification, rare/boundary) | no (numpy+scipy) |
| `r7_generalization.py` | held-out grid + Beta-mixture misspecification | no (numpy+scipy) |
| `r7_escalation_and_power.py` | cluster-count escalation + gate power | no (numpy+scipy) |

## Environment

- Python 3.14 (works on 3.11+). `numpy` 2.x, `scipy` 1.16.x. No other dependencies.
- Fixed seed `20261217` throughout. Every random draw passes through a seeded `numpy.random.Generator`
  (`rng.beta`, `rng.binomial`, `stats.*.rvs(..., random_state=rng)`). This corrects the KSR-145
  `r6_methods.py` defect (unseeded `scipy.stats.rvs`), documented in `KSR146_BASELINE_RECONSTRUCTION.md`.

## Reproduce each result

```bash
# independent cross-check (writes r7_independent_results.json)
python3 -I r7_independent_verify.py

# held-out grid + misspecification (writes r7_generalization.json)
python3 -I r7_generalization.py

# escalation + power (writes r7_escalation_results.json)
python3 -I r7_escalation_and_power.py
```

`-I` isolates the interpreter (no user site-packages, no `cain` on `sys.path`).

## Expected outputs (key numbers to check)

1. `r7_independent_verify.py` → `reproduce_ksr146_grid` reproduces the KSR-146 numbers
   (point ICC coverage 0.869 at ρ=0.3,C=100; +0.2 margin 0.971–0.999). In `generalization`,
   the +0.2 margin falls to **0.920** at ρ=0.5,C=100 and **0.952** at ρ=0.4,C=100.
2. `r7_generalization.py` → minimum coverage over the held-out grid: point ICC **0.700**,
   +0.2 margin **0.921**, floor 0.5 **0.961**.
3. `r7_escalation_and_power.py` → +0.2 margin reaches ≥0.95 at high ICC only for **C ≥ 500**; the
   floor 0.5 has **gate power 0.000** at true rates 0.1%–0.5%; the floor 0.5 drops below 0.95 at ρ=0.6.

## Shared assumptions (common-mode caution)

Two independent codebases do **not** by themselves constitute independent scientific replication. The
three engines share: the same Beta-binomial data-generating process family, the same ANOVA ICC estimator,
the same Clopper–Pearson upper-bound formula, and the same seed. They differ in: scenario grids,
misspecification models, and additional methods (Bayesian, sandwich). A common-mode error in the shared
ICC/CP/DGP components would affect all three. Independent external replication is **0 / NOT OBTAINED**.

## What these numbers are NOT

They are synthetic coverage/power measurements, not evidence of recursive self-improvement. They do not
establish AGI, RSI, or LEVEL E. They only calibrate (and here, invalidate) one statistical gate.
