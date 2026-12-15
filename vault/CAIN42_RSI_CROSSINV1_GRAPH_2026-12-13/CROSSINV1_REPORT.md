# RSI-CROSS-INV-1 — the invention process transfers to a graph domain

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-CROSS-INV-1-GRAPH` · **Prereg SHA-256:** `c98189c67d9c6b25…` (RFC-3161 frozen before held-out)
**Verdict:** **`CROSS_DOMAIN_PRIMITIVE_INVENTED`** — H1–H6 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

Every invented primitive so far operates on sequences: length-gated scaling (INV-1/2/5) and
global-context masks over a sequence (PRIM-2). The open generalization question is whether
the same synthesis-and-novelty procedure can invent a primitive for a **structurally
different input type**. This is the first test on graphs.

## 2. Capability gaps and synthesis space

Graph input `(adj, vals, _)`. Three families:

* `G2_hop1_max`: sum of vals in the 1-hop neighborhood of every max-valued node.
* `G3_hop2_min`: sum of vals in the 2-hop neighborhood of every min-valued node.
* `G4_hop1_count_max`: number of nodes in the 1-hop neighborhood of the max node(s).

Synthesis space (generic typed IR, no task names): aggregate ∈ {max,min}; mask ∈ {eq,ge,le};
neighborhood ∈ {self,1-hop,2-hop}; reduce ∈ {sum,count,max} → **54 programs**. Fit on
train+adv+test; `hidden_eval` is scoring-only.

**Validity gate (structural):** zero matches among the engine's graph fixpoint candidates
and all graph single-stage IR programs on train+adv+test. The engine's budget result is an
outcome (H1), not an admission criterion. All 72 tasks admitted with novelty 0.

## 3. Held-out result (12 fresh seeds × 3 families × 2 graph sizes = 72 tasks; 360 rows)

| arm | solve | mean ops |
|---|---:|---:|
| BASE (1,000) | **0.000** | 593.6 |
| BASE_8X (8,000) | **0.000** | 1,099.8 |
| **SYNTH** | **1.000** | **627.2** |
| RAND (random program) | 0.0556 | 627.2 |
| ABLATE (same cost, no primitive) | **0.000** | 627.2 |

* **H1 ✅** BASE_8X = 0.000 ≤0.10: the gap is representational.
* **H2 ✅** SYNTH = 1.000 ≥0.80.
* **H3 ✅** SYNTH > RAND, **12/12 seeds, p = 2.44e-4**.
* **H4 ✅** SYNTH > ABLATE, **12/12 seeds, p = 2.44e-4**.
* **H5 ✅** zero graph fixpoint/IR matches on every admitted task.
* **H6 ✅** SYNTH 627.2 ops = **0.570×** BASE_8X 1,099.8 (≤2×).
* False positives: 0.

**Verdict: `CROSS_DOMAIN_PRIMITIVE_INVENTED`.**

## 4. What this establishes

1. **The invention procedure is not sequence-specific.** The same structural-novelty gate
   and generic typed-IR synthesis invent correct graph primitives (`max/eq/1-hop/sum`,
   `min/eq/2-hop/sum`, `max/eq/1-hop/count`) on families the engine cannot solve at 8×.
2. **The gap is representational, not search.** The engine exhausts its graph candidates;
   extra budget does not help; ablation is exactly 0.
3. **The primitive is cheap.** Fit cost ~22–54 ops; total 627.2 vs 1,099.8 for the 8×
   engine. It is a bounded synthesis over a **supplied 54-program space**, not open-ended
   graph-program invention.
4. **This is a third primitive class** (sequence-length, sequence-global-context, graph
   aggregate/neighborhood), strengthening the open-endedness evidence beyond a single
   template.

## 5. Provenance and deviations

The first attempt froze a prereg and executed the held jobs, then crashed in the analysis
pass (`KeyError: 'SYNTH'` from an arm-key bug). **No results were written.** The failed
prereg is preserved as `CROSSINV1_PREREGISTRATION_ATTEMPT1_NO_RESULTS.*`; the experiment was
rerun under a fresh prereg with a corrected analysis driver (`run_crossinv1.py`). The core
evaluation is `crossinv1_graph._job`; the driver only freezes, executes and analyses. This
is a recorded analysis restart, not a change of hypothesis, endpoint or threshold.

## 6. Honest scope

Constructed graphs (6–10 nodes, random edges/vals); 72 held tasks; 54-program synthesis
space supplied; one host; **external replications: 0**. The result is a bounded
cross-structure invention, not open-ended graph algorithm discovery.

## 7. Gate status

* **B (new primitives): PASS, bounded** — three classes; graph class causally necessary.
* **C (compositional discovery): PASS, bounded** — sequence and graph primitives;
  cross-domain composition untested.
* **K (unfamiliar structures): PARTIAL/POSITIVE** — first non-sequence invention; still
  constructed, no external domain.
* **D/E selection: FAIL/PARTIAL** unchanged (no compute dominance in mixed selection).
* **H second-order: PASS** per SO-3R (70 seeds).
* **I third-order: FAIL** (SO-3). **O: FAIL** (0 external).

## 8. Exact next objective — CROSS-INV-2

1. **Out-of-range graph parameters** (larger graphs, denser edges, different aggregates)
   to test generalization beyond the fitted graph sizes.
2. **Cross-domain selection**: a mixed family requiring a sequence primitive, a graph
   primitive and the engine, with conditional invocation and a learned router.
3. **External reproduction package** for the primitive line; 0 external now.

## 9. Evidence

`CROSSINV1_PREREGISTRATION.json/.tsq/.tsr` (frozen before held-out) ·
`CROSSINV1_PREREGISTRATION_ATTEMPT1_NO_RESULTS.*` (preserved failed attempt) ·
`CROSSINV1_RESULTS.json` (360 rows) · `verify_crossinv1_offline.py` (zero CAIN imports;
recomputes means, ops, seed-level sign tests, flags and verdict; `VERIFY_LOG.txt` PASS) ·
`run_crossinv1.py` (analysis driver) · core code `cain/meta_evo_v10/crossinv1_graph.py`.
