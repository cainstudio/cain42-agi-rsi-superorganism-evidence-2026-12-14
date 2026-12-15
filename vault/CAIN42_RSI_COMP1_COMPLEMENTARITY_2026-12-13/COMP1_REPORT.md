# RSI-COMP-1 — composition-preserving selection is limited by the discovery set, not the selector

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMP-1-COMPLEMENTARITY` · **Prereg SHA-256:** `2c9aa7f7…` (RFC-3161 frozen after the non-sealed dev stage, before confirmation)
**Verdict:** **`NOT_SUPPORTED`** (H1/H2/H4 ❌; H3/H5 ✅)
**External replications: 0 · Model calls: 0**

## Why this study

HO-21 derived a 5-of-10 lever bundle by leave-one-lever-out (LODO) on four dev domains.
It dropped `el_three_stage_pipeline_synth` (dev removal delta 0.0), and the bundle then
scored 0.8594 against 0.9486 for the static all-lever engine on 8 protected domains
(0/24 wins). That is the signature of a **complementary** lever: redundant when every
lever is present, load-bearing in a reduced bundle. LODO tests removal from ALL; it cannot
see a lever whose value appears only after other levers are removed.

This study tested the natural fix: **forward complementarity selection**. Start from LODO,
and add a dropped lever only if its marginal gain *to the reduced bundle* on dev is
> +0.02. If the complementary lever is visible on dev, FWD should recover ALL10 at a lower
lever count. If it is not visible, no selector can recover it.

## Stage 1 — non-sealed dev (4 LODO domains, 12 fresh seeds)

LODO bundle (5): `dual_register_grammar`, `fail_fast`, `fixpoint_graph_grammar`,
`stage1_beam_abstraction`, `two_stage_compositional_synth`.

Marginal gain of adding each dropped lever to LODO (`COMP1_DIAG.json`):

| dropped lever | dev marginal gain |
|---|---:|
| `el_three_stage_pipeline_synth` | **0.0000** |
| `el_cegis_residual_repair` | 0.0000 |
| `el_io_signature_prior` | 0.0000 |
| `el_semantic_dedup` | 0.0000 |
| `el_adaptive_budget_allocator` | −0.0292 |

No lever crossed the +0.02 threshold, so **FWD = LODO** (forward_steps = []). The dev set
is structurally blind to the missing lever's value, not merely noisy about it.

## Stage 2 — frozen confirmation (8 protected unseen domains, 24 fresh drand seeds)

| arm | solve | levers | ops | FP |
|---|---:|---:|---:|---:|
| **ALL10** | **0.9479** | 10 | 11,720 | 0 |
| LODO (HO-21 rule) | 0.8594 | 5 | 11,317 | 0 |
| **FWD** | **0.8594** | 5 | 11,317 | 0 |
| RAND (5 random dropped levers) | 0.2656 | 5 | 2,769 | 0 |
| CM (compute-matched nonrecursive) | 0.3874 | 0 | 39,234 | 0 |

* **H1 ❌** FWD vs LODO: **0/0, p = 1.0** (identical bundles; no added lever).
* **H2 ❌** ALL10 − FWD = **+0.0885** > 0.03.
* **H3 ✅** FWD vs RAND: **24/0, p = 6.0e-8**. Which 5 levers are chosen matters enormously;
  this is not a "more levers" effect.
* **H4 ❌** FWD − LODO = 0.0000 < 0.03.
* **H5 ✅** ops(FWD)/ops(ALL10) = **0.9656** ≤ 1.05.
* FWD vs ALL10: **0 wins / 24 losses**. ALL10 dominates on every seed.

**Verdict: `NOT_SUPPORTED`.**

## What the data actually say

1. **The bottleneck is the discovery set.** The dev domains assign exactly zero value to
   the three-stage lever, so a forward rule, a backward rule, or any other selector using
   only those domains cannot know to include it. The failure is not selector noise; it is
   missing information.
2. **Composition is still load-bearing.** The LODO bundle beats a random same-size bundle
   24/0 (0.8594 vs 0.2656). The levers that LODO *does* keep are causally necessary; the
   problem is one omitted complement.
3. **Static ALL10 remains the strongest measured architecture** (0.9479, 8 domains, 24 fresh
   seeds, 0 FP), consistent with HO-18/HO-21. It is not beaten by any selection rule tested.
4. **Cheap selection cannot substitute for coverage.** FWD costs 0.966× ALL10 and loses
   0.089 absolute. The 3.4% op saving is bought with a 9-point capability loss.

This is a negative result for V8 gates C/D/E (compositional discovery / composition-
preserving successor selection / superior selection across discovery sets). It is a
**positive diagnostic**: it identifies the exact missing ingredient — a dev family that
exposes the complementarity — rather than another selector variant.

## Honest scope

Constructed domains; 12 dev seeds and 24 fresh confirm seeds on one host; the dev stage is
non-sealed and the confirm is sealed after it; the endpoint is task solve, not an external
benchmark; the lever catalog is fixed at 10; **external replications: 0**. The study does
not show that a better discovery set exists; it shows that the current one is insufficient.

## Evidence

`COMP1_DEV.json` (non-sealed dev), `COMP1_DIAG.json` (marginal gains), `COMP1_PREREGISTRATION.json/.tsq/.tsr`
(frozen after dev, before confirm), `COMP1_RESULTS.json` (120 raw arm-seed rows),
`verify_comp1_offline.py` (zero CAIN imports; recomputes means, contrasts, flags, verdict,
bundle identity and the dev diagnostic), `VERIFY_LOG.txt`, code
`cain/meta_evo_v10/comp1_complementarity.py`.

## Exact next objective — COMP-2

**Design a composition-exposing discovery set before selecting.** Build dev tasks on which
`el_three_stage_pipeline_synth` has a nonzero marginal gain (depth-3 composition tasks whose
solutions require the three-stage pipeline), verify that gain on a *separate* dev salt, and
only then run forward selection. Preregister the prediction that FWD then recovers ALL10 at
≤6 levers. If no such dev family can be constructed within budget, the correct V8 conclusion
is that static all-lever execution is the strongest architecture and recursive selection has
no demonstrated value in this family.
