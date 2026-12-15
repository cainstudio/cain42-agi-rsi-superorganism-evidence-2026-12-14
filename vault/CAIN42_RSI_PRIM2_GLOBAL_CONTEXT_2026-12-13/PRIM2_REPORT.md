# RSI-PRIM-2 — a second, structurally different primitive: global-context gating

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-2-GLOBAL-CONTEXT` · **Prereg SHA-256:** `2dec7ab743bdd0e2…`
(RFC-3161 verified, frozen before the held-out salt)
**Verdict:** **`SECOND_PRIMITIVE_INVENTED`** (H1–H6 all ✅)
**External replications: 0 · Model calls: 0**

## Why this study

INV-1/2/3 and COMP-4 all operate on **one** primitive family: a length-gated transform
(scale/neg/shift on the long side) and its composition with an existing generator. The
open-endedness question is whether the system can synthesize a **structurally different**
primitive for a different capability gap — not another parameter of the same template.

## Capability gap

Functions that compare every element to a **global aggregate**, then reduce the mask:

- `count_eq_max(x) = #{ i : x[i] = max(x) }`
- `count_eq_min(x) = #{ i : x[i] = min(x) }`
- `sum_idx_eq_max(x) = Σ { i : x[i] = max(x) }`

None is expressible by the engine's single atoms, 2-stage pairs, or eight depth-3 recipes.
Measured: **engine 0.000 on every task at 1× and 8× budget** (128 tasks per family).

## Synthesis space (generic typed IR; no task-specific names)

| aggregate | mask | reducer |
|---|---|---|
| `max`, `min` | `eq01`, `ge01`, `le01`, `idx_eq` | `sum`, `count`, `max` |

`program = reduce(mask(x, aggregate(x)))` — 24 programs. The system enumerates the space on
train+adv+test and selects an exact fit; `hidden_eval` is scoring-only. This is program
synthesis over a generic IR, not a supplied transform template.

## Held-out result (16 fresh drand seeds × 8 variants per family = 128 tasks each)

| family | engine 1× | engine 8× | **synthesized** | random program | ablate | selected program | catalog matches | fit ops | engine 8× ops |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| A count-max | 0.000 | 0.000 | **1.000** | 0.180 | 0.000 | `sum(eq01(x,max))` | **0** | 22.0 | 1,290.4 |
| B count-min | 0.000 | 0.000 | **1.000** | 0.125 | 0.000 | `sum(eq01(x,min))` | **0** | 27.7 | 1,260.3 |
| C idx-sum-max | 0.000 | 0.000 | **1.000** | 0.023 | 0.000 | `sum(idx_eq(x,max))` | **0** | 41.2 | 1,113.5 |

- **H1 ✅ GAP** engine 0.000 at 1× and 8× on all three families.
- **H2 ✅** synthesized programs solve 1.000; **0 false positives**.
- **H3 ✅ NOVEL** zero catalog-equivalent 2-stage/3-stage matches on every task; the selected
  programs differ across families.
- **H4 ✅ CAUSAL** ablation 0.000; synthesized vs random: **105/0, p = 2.5e-32**;
  **112/0, p = 1.9e-34**; **125/0, p = 2.4e-38**.
- **H5 ✅ TRANSFER** the same procedure selects `eq01/max`, `eq01/min`, and `idx_eq/max` for the
  three families — a method, not a fixed answer.
- **H6 ✅ COST** fit cost 22–41 ops versus 1,114–1,290 for the 8× engine.
- **Verdict: `SECOND_PRIMITIVE_INVENTED`.**

## What this establishes

1. **Two structurally different primitive classes have now been synthesized.** Length-gated
   transforms (INV-1/2/3) and global-context gating (this study). The invention procedure is
   not tied to one template.
2. **The gap is representational, not budgetary.** Eight times the engine budget solves nothing;
   a 24-program synthesis solves everything.
3. **The primitive is causal and novel.** Removal returns solve to 0.000; no catalog 2-stage or
   3-stage candidate matches on any task.
4. **The procedure transfers.** Different target programs are selected for different families.

## What this does not establish

- The **grammar is declared** (aggregate × mask × reducer); the system synthesizes within it.
  It does not invent the grammar itself.
- The space is small (24 programs); this is bounded synthesis, not open-ended program invention.
- Constructed families, one host, one team; 16 held-out seeds; **0 external replications**.
- No third-order RSI claim; no AGI/RSI/Level-E promotion.

## Next objective (exact)

**Compose the two invented primitive classes.** Build a family that requires both a length-gated
transform (INV-1) and a global-context gate (PRIM-2), e.g.
`count_eq_max(gated_scale(x))`, and test whether the composed system solves it at 1.000 while
either primitive alone fails. This tests whether independently invented primitives compose —
the next step from one invention to an accumulating primitive vocabulary.

## Evidence

`PRIM2_PREREGISTRATION.json/.tsq/.tsr` · `PRIM2_RESULTS.json` (384 raw rows; selected programs;
fit ops; novelty counts) · `verify_prim2_offline.py` (zero CAIN imports; `VERIFY_LOG.txt` PASS) ·
code `cain/meta_evo_v10/prim2_global_context.py` (hash in the prereg).
