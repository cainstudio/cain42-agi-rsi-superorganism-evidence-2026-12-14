# RSI-INH-2 — the selector inherits the invented primitive, but pruning yields no compute gain

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-INH-2-PRIMITIVE-SELECTION` · **Prereg SHA-256:** `25ccf8cd21cafccd…` (RFC-3161 frozen after selection, before held-out)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H4 ✅ H5 ✅ · H3 ❌
**External replications: 0 · Model calls: 0**

## 1. Why this study

Three discoveries landed independently: a genuine length-gated scaling primitive (INV-1/2),
template-family induction (INV-2-TEMPLATE), active parameter identification (INV-3), and a
cost-aware backward selector that prunes pure-overhead levers on homogeneous families
(COMP-3). The untested higher-order step was **inheritance**: can the selector retain the
invented primitive on a mixed family, without being told which task type needs it, and prune
the rest?

## 2. Design

Candidate catalog: the 10 levers **plus** `LEN_SCALE` = 11 options. Mixed family, 8 tasks
per seed:

* **L** (3 tasks): length-gated scaling — needs `LEN_SCALE`; the engine has no such atom.
* **D3** (3 tasks): depth-3 recipes — need `three_stage`.
* **D2** (2 tasks): depth-2 recipes — need `stage1_beam + two_stage`.

Selector: cost-aware backward elimination on a selection/validation split (seeds
9701–9706 / 9711–9716): remove an option if all three task types stay within 0.02 and mean
ops do not rise >5%, then confirm on validation. It is not told which type needs which
mechanism. Held-out: 12 fresh drand seeds.

## 3. Selection result

Removed in order: `dual_register_grammar`, `cegis_residual_repair`,
`fixpoint_graph_grammar`, `semantic_dedup` — each with no solve loss and no ops increase.
**Final bundle (7 options, 6 levers + primitive):**
`adaptive_budget_allocator, fail_fast, io_signature_prior, stage1_beam_abstraction,
three_stage_pipeline_synth, two_stage_compositional_synth, + LEN_SCALE`.

The selector **kept the invented primitive**, `three_stage`, and the `beam`/`two_stage`
pair — the three mechanisms the mixed family needs.

## 4. Frozen held-out result (12 fresh seeds, 480 rows)

| arm | options | L | D3 | D2 | mean ops |
|---|---:|---:|---:|---:|---:|
| ALL11 | 11 | 0.972 | 1.000 | 1.000 | 1,081.5 |
| **SELECTED** | **7** | **0.972** | **1.000** | **1.000** | **1,079.9** |
| ALL10 (no primitive) | 10 | **0.000** | 1.000 | 1.000 | 788.7 |
| SELECTED_NO_PRIM | 6 | 0.000 | 1.000 | 1.000 | 787.1 |
| ONLY_PRIM | 1 | 0.972 | 0.000 | 0.000 | 1,074.3 |

* **H1 ✅** SELECTED solves L 0.972, D3 1.000, D2 1.000 (all ≥0.95).
* **H2 ✅** SELECTED includes `LEN_SCALE`.
* **H3 ❌** SELECTED ops 1,079.9 vs ALL11 1,081.5: **0.15% lower**, not the predicted 5%.
* **H4 ✅** ALL10 L solve 0.000 ≤0.05 — the primitive is necessary.
* **H5 ✅** no D3/D2 regression.
* False positives: 0.

**Verdict: `PARTIAL`.**

## 5. What the data establish

1. **Selective inheritance works.** The selector retained the invented primitive without a
   hint, and with it the bundle covers all three task types. Removing the primitive
   collapses L solve to 0.000; removing the depth-3 lever or the beam/two-stage pair
   collapses D3/D2. This is a genuine composition of independently discovered mechanisms.
2. **The pruning prediction fails for a measurable reason.** The four removed levers cost
   almost nothing in actual ops on this family (0.15% total), so removing them cannot yield
   a 5% gain. This is the COMP-3 reconciliation from the other side: pruning pays only when
   the removed levers are pure overhead **with real op cost**, not merely unused on paper.
3. **The primitive fit dominates the cost.** `LEN_SCALE` is fitted on **every** task,
   including D3/D2, adding ~290 ops/task; `ONLY_PRIM` costs 1,074 ops even though it cannot
   solve D3/D2. A **conditional invocation** gate (fit the primitive only when the engine
   fails or the residual signature matches a gated-scaling family) is the obvious next
   lever. It could cut the mixed-family overhead by ~25% while preserving L coverage.
4. **No architecture dominance.** ALL10 is cheaper (788.7) but cannot L; SELECTED covers
   all types at 1,079.9 (+37% ops). The primitive buys capability, not compute efficiency.

## 6. Honest scope

Constructed mixed family (3 L + 3 D3 + 2 D2 task types); passive `LEN_SCALE` fit (INV-3's
active fit would reduce parameter ambiguity but is not used here); 12 held seeds; one host;
**external replications: 0**. The selector is cost-aware backward elimination, not an
open-ended invention process.

## 7. Gate status

* **Gate B (new primitive): PASS, bounded** (INV-1/2; inherited here).
* **Gate C (compositional discovery): PARTIAL** — the selector composes primitive + depth-3
  + depth-2 coverage, but no efficiency gain.
* **Gate D (composition-preserving selection): PARTIAL** — inheritance works; pruning does
  not pay on this family.
* **Gate E (superior selection): FAIL** — no dominance; ALL10 cheaper where L is absent.
* **Gate H/I/K/O:** unchanged (H partial/family-specific; I fail; K fail; O 0).

## 8. Exact next objective — INH-3

**Conditional primitive invocation.** Add a cheap gate before fitting `LEN_SCALE`:
run the engine first; if it fails, compute a residual signature (e.g., ratio of
`reducer(k·x)` to `reducer(x)` across two lengths) and fit only when the signature matches a
gated-scaling family. Preregister the prediction that this preserves L coverage (≥0.95)
while cutting mixed-family ops by ≥15% versus SELECTED. If it works, the inherited
primitive becomes cost-competitive; if not, the primitive remains a capability-only
addition and the mixed-family architecture has no compute advantage.

## 9. Evidence

`INH2_PREREGISTRATION.json/.tsq/.tsr` (frozen after selection, before held-out) ·
`INH2_RESULTS.json` (480 rows) · `verify_inh2_offline.py` (zero CAIN imports; recomputes
per-arm/per-type solve, ops, flags and verdict; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/inh2_primitive_selection.py`.
