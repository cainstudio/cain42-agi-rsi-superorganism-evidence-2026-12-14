# RSI-COMP-4 — an invented primitive composes with an existing mechanism to solve a class the engine cannot

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMP-4-INVENTED-COMPOSITION` · **Prereg SHA-256:** `21c7ca168fec3150…`
(RFC-3161 verified, frozen before the held-out salt)
**Verdict:** **`INVENTED_COMPOSITION_SUPPORTED`** (H1–H7 all ✅)
**External replications: 0 · Model calls: 0**

## Why this study

INV-1 invented a length-gated scaling primitive and solved a family the engine cannot; INV-2
induces gated-transform templates. Neither tests the **compositional** question: can an invented
primitive be combined with an existing mechanism to solve a task class that **neither component
solves alone**, and can the same selection procedure find a **different** composition for a
structurally different family?

This is the first test in the line of an invented primitive as a *component* rather than a
standalone solver.

## Composition space (declared; fitted on dev, hidden never used)

- Preprocessors: `id`; `gated_scale(T,k)`; `gated_neg(T)`; `gated_shift(T,c)` with
  `T ∈ {10,12}`, `k ∈ {2,−2}`, `c ∈ {3,−3}` (9 total).
- Generators: the engine's **eight depth-3 recipes** (the same set used in the INV-1 audit).
- A composition is `recipe(preprocess(x))`. The system enumerates the 72 pairs on
  train+adv+test and selects the first exact fit; `hidden_eval` is scoring-only.

## Families (8 task variants each; input lengths span both sides of the gate)

| family | true composition |
|---|---|
| X | `gated_scale(10,2)` then `abs_max(diff1(diff1(x)))` |
| Y | `gated_shift(12,−3)` then `drawdown(horner_97_b3(x))` |

## Held-out result (16 fresh drand seeds × 8 variants per family = 128 tasks each)

| family | engine 1× | engine 8× | **composed** | oracle | ablate recipe | ablate pre | random comp | fit ops | engine 8× ops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| X | 0.000 | 0.000 | **1.000** | 1.000 | 0.000 | 0.000 | 0.008 | 35.7 | 1,038.7 |
| Y | 0.000 | 0.000 | **1.000** | 1.000 | 0.000 | 0.000 | 0.039 | 114.1 | 1,035.7 |

* **H1 ✅ GAP** the engine solves nothing even at 8× budget: the gap is representational.
* **H2 ✅** composed solve 1.000 on both families (false positives: 0).
* **H3 ✅ SELECTION** the fitted composition is behaviourally identical to the true one on 100% of tasks.
* **H4 ✅ CAUSAL** removing either component (recipe or preprocessor) returns solve to 0.000.
* **H5 ✅ RANDOM** composed vs random composition: X **b/c 127/0, p = 5.9e-39**; Y **123/0, p = 9.4e-38**.
* **H6 ✅ TRANSFER** the same procedure selects **different** compositions for X and Y
  (`scale/absmax` vs `shift/drawdown`), so it is not a fixed answer.
* **H7 ✅ COST** fit cost 36–114 ops versus 1,036–1,039 for the 8× engine; ≤ 2× with margin.
* **Verdict: `INVENTED_COMPOSITION_SUPPORTED`.**

## What this establishes

1. **A compositional capability gain over the engine.** Tasks that no engine candidate solves at
   8× budget are solved at 1.000 by combining an invented primitive with an existing mechanism.
   Neither component alone solves them.
2. **The composition is causal, not correlational.** Ablating the preprocessing or the generator
   drops solve to 0.000 on every task.
3. **The procedure transfers.** It discovers a different composition for a different family,
   indicating a method rather than a memorised pair.
4. **It is cheap.** The fitted primitive costs tens of operations, not thousands.

## What it does not establish

- The **composition space is declared**; the system fits a pair within it. It does not invent the
  composition architecture from residuals.
- The primitive itself is INV-1's length-gated template; COMP-4 does not invent a new primitive.
- Constructed families, one host, one team; 16 held-out seeds; **0 external replications**.
- No third-order RSI claim; no AGI/RSI/Level-E promotion.

## Next objective (exact)

**Can the system propose the composition, not just fit one in a declared space?** From failing
tasks, infer that the residual is explained by a *preprocessing-then-generator* structure,
propose the composition type and the gate variable, and test it on held-out tasks against the
supplied-space upper bound. If it cannot propose the structure, composition remains a bounded
search; if it can, the line moves from "fit a supplied composition" to "discover a composition".

## Evidence

`COMP4_PREREGISTRATION.json/.tsq/.tsr` · `COMP4_RESULTS.json` (256 raw rows; selected pairs;
fit ops) · `verify_comp4_offline.py` (zero CAIN imports; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/comp4_invented_composition.py` (hash in the prereg).
