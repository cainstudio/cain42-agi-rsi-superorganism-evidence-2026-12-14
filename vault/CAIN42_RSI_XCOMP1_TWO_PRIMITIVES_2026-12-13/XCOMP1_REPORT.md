# RSI-XCOMP-1 — the two independently invented primitive classes compose

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-XCOMP-1-TWO-INVENTED-PRIMITIVES` · **Prereg SHA-256:** `6b6e53e4bd31bcb4…`
(RFC-3161 verified, frozen before the held-out salt)
**Verdict:** **`TWO_INVENTED_PRIMITIVES_COMPOSE`** (H1–H6 all ✅)
**External replications: 0 · Model calls: 0**

## Why this study

COMP-4 composed the length-gated primitive with an *existing* engine generator. PRIM-2
synthesized a second, structurally different class (global-context gating). This study asks
whether the two **invented** classes compose into a capability neither has alone:

    f(x) = global_program( gated_transform(x) )

## Families (the only order-changing gate is a sign flip)

Positive scaling and additive shifts preserve order and equality, so they are invisible to
global-context programs. The genuine composition is a **length-gated sign flip**:

| family | target |
|---|---|
| X1 | `count_eq_max(x)` if `len(x) < 10`, else `count_eq_min(x)` |
| X2 | `sum_idx_eq_max(x)` if `len(x) < 12`, else `sum_idx_eq_min(x)` |

Neither class solves these: the gate primitive has no global aggregate; the global program has
no gate and is wrong on the long side; the engine has neither.

## Composition space (fitted on dev; hidden scoring-only)

11 preprocessors (`id`, `scale(T,±2)`, `neg(T)`, `shift(T,±3)`, `T∈{10,12}`) × 24 global
programs (`aggregate × mask × reducer`) = 264 pairs. The fit enumerates the pair space on
train+adv+test and selects an exact match.

## Held-out result (16 fresh drand seeds × 8 variants per family = 128 tasks each)

| family | engine 1× | engine 8× | **composed** | gate only | global only | random | fit ops | engine 8× ops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| X1 | 0.000 | 0.000 | **1.000** | 0.000 | 0.000 | 0.055 | 155.5 | 1,557.8 |
| X2 | 0.000 | 0.000 | **1.000** | 0.000 | 0.000 | 0.008 | 255.6 | 1,156.5 |

- **H1 ✅ GAP** engine 0.000 at 1× and 8×; each component alone 0.000.
- **H2 ✅** composed 1.000 on both families; **0 false positives**.
- **H3 ✅ NOVEL** zero catalog 2-/3-stage equivalents; the selected global programs differ.
- **H4 ✅ CAUSAL** gate-only 0.000, global-only 0.000; composed vs random **121/0, p = 3.8e-37** and **127/0, p = 5.9e-39**.
- **H5 ✅ TRANSFER** the same procedure selects `eq01/max/sum` for X1 and `idx_eq/max/sum` for X2.
- **H6 ✅ COST** fit 156–256 ops vs 1,157–1,558 for the 8× engine.
- **Verdict: `TWO_INVENTED_PRIMITIVES_COMPOSE`.**

## Design corrections preserved (non-sealed dev)

Two dev designs were rejected for cause, documented in `XCOMP1_DEV_ATTEMPT1_SCALE_INVISIBLE.json`:

1. **Positive scaling is invisible** to global-context programs (`count_eq_max(scale(x)) =
   count_eq_max(x)`), so the first family was not a composition at all (global-only scored 1.0).
2. **Identifiability failure:** after switching to a sign flip, one visible split did not
   distinguish max-count from min-count, so the fitter chose `count_eq_min` and failed hidden
   (composed 0.875). Fixed by adding short and long **identifiability discriminators**
   (`[5,1,5]`, `[5,1,5]⁴+[5]`) to every split — a task-structure gate applied before scoring,
   not outcome selection.

## What this establishes

1. **Two independently invented primitive classes compose.** Length-gated control flow and
   global-context gating combine to solve a family that neither, and the engine, can solve at
   any tested budget.
2. **The composition is causal**: ablating either class returns solve to 0.000.
3. **The vocabulary accumulates**: the same procedure selects different global programs for
   different targets, and the primitive classes are reusable across compositions.
4. **It is cheap**: 156–256 fit ops, an order of magnitude below the 8× engine.

## What this does not establish

- The composition space is declared (11 × 24); the system fits a pair inside it.
- No new primitive is invented in this study; it composes the two existing invented classes.
- Constructed 1D families, one host, one team, 16 held-out seeds; **0 external replications**.
- No third-order RSI claim; no AGI/RSI/Level-E promotion.

## Next objective (exact)

**A third primitive class or grammar induction.** The remaining limit is that the composition
and synthesis spaces are declared. The next step is to induce the *space* — propose a new
operator category from residuals (e.g., stateful/recursive structure) rather than selecting
within a supplied grammar — and test it on a held-out family against the supplied-space upper
bound. If it fails, the declared-grammar limit is confirmed; if it succeeds, the line moves
from composing supplied primitives to extending the primitive vocabulary itself.

## Evidence

`XCOMP1_PREREGISTRATION.json/.tsq/.tsr` · `XCOMP1_RESULTS.json` (256 raw rows) ·
`XCOMP1_DEV_ATTEMPT1_SCALE_INVISIBLE.json` (rejected dev designs) ·
`verify_xcomp1_offline.py` (zero CAIN imports; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/xcomp1_two_primitives.py` (hash in the prereg).
