# RSI-HO-13 — COMPOSITIONAL SYNTHESIS BREAKS THE REPRESENTATION CEILING

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`COMPOSITIONAL_SYNTHESIS_NOT_SUPPORTED`**
**Prereg SHA-256:** `b6922055b9cc33b35e9b8ebee8aac6d955ee36fb60beca7881faa46bd11c16c3`
**RFC 3161:** verified (https://timestamp.sectigo.com)
**Wall time:** 13.97 s

> **Reading note.** The frozen main-effect gate for `two_stage` failed because
> the beam×two_stage interaction dilutes the main effect. The conditional
> decomposition in `RSI_HO13_POSTHOC_ADDENDUM.md` reports
> `two_stage|beam = +0.615 (24/24)` and `beam|two_stage = +0.573 (24/24)`, and
> shows `three_stage` is redundant once both are present. The frozen verdict is
> unchanged.

## 1. Design

Targets are two-stage compositions `reducer(atom(x))` built from the
engine's own primitive catalogs, at a fixed 150-op per-task budget. A
2^4 factorial of {beam, two_stage, three_stage, cegis} isolates the
causal contribution of composition. A 32-bundle pool (16 combos × two
efficiency configs) is selected on 24 dev pairs and tested on four
disjoint 12-pair families.

## 2. Phase A — representation causality

| effect | value | 95% CI |
|---|---:|---|
| floor (M0 / beam-only) | 0.0000 | — |
| `beam` | +0.2385 | [+0.2284, +0.2486] |
| `two_stage` | +0.2802 | [+0.2701, +0.2903] |
| `three_stage` | +0.1322 | [+0.1214, +0.1429] |
| `cegis` | -0.0059 | [-0.0151, +0.0033] |

- H1 floor: SUPPORTED
- H2 two-stage: NOT SUPPORTED
- H3 three-stage: SUPPORTED
- H4 cegis null: SUPPORTED

## 3. Phase B — cross-family selection

- Spearman(dev, mean held): **0.974** — H5 **SUPPORTED**.
- Pick `B_1110_E3` (dev 0.7170, 2432 ops/task).
- Top-tier hits: **1/4**, mean regret **0.0781** — H6 **NOT SUPPORTED**.
- Permutation p (10,000 shuffles): **0.0291** — H7 **SUPPORTED**.

| family | best | tier size | pick in tier | pick |
|---|---:|---:|---|---:|
| h0 | 0.5972 | 4 | yes | 0.5972 |
| h1 | 0.6528 | 4 | no | 0.5625 |
| h2 | 0.6250 | 3 | no | 0.5556 |
| h3 | 0.7361 | 1 | no | 0.5833 |

## 4. Compute

- 2,304 task runs; **1,438,512** actual ops.
- Flagged false positives: 191.
- Best utility bundle: `B_1110_E3` (0.6684) vs two-stage-only (0.5606).

## 5. What is and is not established

| claim | status |
|---|---|
| Single-stage search floors on two-stage compositions | SUPPORTED |
| `two_stage` causally lifts compositional solve | NOT SUPPORTED |
| `three_stage` adds a marginal lift at this budget | SUPPORTED |
| Dev ranking predicts cross-family held ranking | SUPPORTED |
| Dev-seeded selection lands in the top tier in >=3/4 families | NOT SUPPORTED |
| Selection beats a random bundle (permutation) | SUPPORTED |

Limits preserved: tasks are constructed from the engine's own catalogs;
this is a representation test, not open compositional generalization. The
families are disjoint but share primitive families. No external
replication (0). Nothing here establishes AGI, RSI or Level E.

## 6. Exact next experiment

**Compositional depth and novel primitives.** Hold the two-stage result
fixed and test (a) depth-3 compositions built from *unseen* primitives,
and (b) whether a two-stage schema discovered on one primitive family
transfers to another with no shared atom. Falsifier: two-stage synthesis
does not lift solve on the new primitive family, which would show the
result is catalog-specific rather than compositional.
