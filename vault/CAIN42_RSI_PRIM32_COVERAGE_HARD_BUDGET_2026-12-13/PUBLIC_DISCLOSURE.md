# RSI-PRIM-32 — Public Scientific Disclosure

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-32-DEFAULT-RELATIVE-COVERAGE-AND-HARD-BUDGET`
**Parent:** PRIM-31 (`7d4793009`)
**Prereg payload SHA-256:** `3f4d68660416ec6953784ceca24b31f3dd97dc2e822fe7e11d7e0383aeaf7a97`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**External replications:** `0`

**Verdict:** **`COVERAGE_AND_INHERITANCE_NOT_SUPPORTED`**

PRIM-32 tested the two PRIM-31 repairs and one new inheritance mechanism. Two repairs worked, one new failure was exposed.

## What worked

- **Default-relative coverage** selected an eligible policy (`window=128`, λ=2e-6, all strategies enabled) and cut false regime alarms on S1/S2 from `0.432` to `0.204` and on independent S3 from `0.572` to `0.277`, while preserving solve (`0.858` vs `0.839`; `0.857` vs `0.866`). The hold paired solve test is `13–1–10` (`p=0.00183`).
- **Known failure probes.** The two PRIM-31 `NOISE/LINEAR` false positives are now solved correctly by `BRQ`; 0 false positives on the probe.
- **Sub-invention inheritance.** A triggered new-pair program was added to the library and reused on a second task at **24.0 ops** versus `910.0` for flat search (`0.026×`), with `48/48` direct library hits.

## What failed

- **New S4 order.** The long window is slow to forget: the `ADD` regime solved `0.43` versus the default's `0.92`, dropping overall S4 solve from `0.853` to `0.782`. The new order exposed an adaptation failure that the development orders did not.
- **Hard budget.** The upper-bound cost model enforced the cap (`203` ops against `388`), but at 2× the best frozen cost the adaptive portfolio solved `0.389` versus `0.444` for the frozen controller. Compute-matched adaptation is not demonstrated.

## Next experiment

RSI-PRIM-33: a change-point detector that shortens the window on a detected shift and lengthens it in stationary stretches; S4-like reordered orders in development; a two-stage cheap task classifier for hard budgets; and cross-lineage inheritance. A new preregistration and new held-out seeds are required. The PRIM-32 negative result must not be overwritten.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
