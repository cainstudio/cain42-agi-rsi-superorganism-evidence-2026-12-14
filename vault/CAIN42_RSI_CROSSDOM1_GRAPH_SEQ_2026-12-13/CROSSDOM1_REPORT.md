# RSI-CROSS-DOM-1 — cross-data-type selection composes a sequence primitive and a graph primitive

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-CROSS-DOM-1` · **Prereg SHA-256:** `e6b0b31285dc31ba…` (RFC-3161 frozen after dev calibration, before held-out)
**Verdict:** **`CROSS_DOMAIN_SELECTION_SUPPORTED`** — H1–H5 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

XCOMP-1 and MULTIPRIM-1 composed primitives of the **same** input type. CROSS-INV-1 showed
the invention procedure transfers to graphs. The untested step was **cross-data-type**
selection: can one process retain a sequence primitive and a graph primitive, route by input
type, and invoke them conditionally on a family that also needs the engine's depth-3/depth-2
mechanisms?

## 2. Design

Family per seed (8 tasks): S1 sequence length-gated scaling (2), G1 graph 1-hop/2-hop
aggregation (2), D3 depth-3 (2), D2 depth-2 (2). Catalog: 10 levers + `LEN_SCALE` +
`GRAPH` = 12 options. Engine first; on failure route by input type: graph → graph synthesis
(54 programs); sequence → fast `LEN_SCALE` fit. `ALWAYS` fits the relevant primitive on
every task. Dev calibration on 3 seeds predicted a **10.69%** conditional saving; H3 was
frozen at **8.55%** (80% of the prediction). Held: 12 fresh drand seeds, 480 rows, 0 FP.

| arm | S1 | G1 | D3 | D2 | mean ops | P1/P2 routes |
|---|---:|---:|---:|---:|---:|---:|
| **ALL12** | **0.958** | **1.000** | **1.000** | **1.000** | **802.3** | SEQ 23/24, GRAPH 24/24 |
| NO_GRAPH | 0.958 | 0.000 | 1.000 | 1.000 | 792.6 | 23/0 |
| NO_SEQ | 0.000 | 1.000 | 1.000 | 1.000 | 741.9 | 0/24 |
| ALL10 | 0.000 | 0.000 | 1.000 | 1.000 | 732.2 | — |
| ALWAYS | 0.958 | 1.000 | 1.000 | 1.000 | 899.6 | 23/24 |

* **H1 ✅** ALL12 covers S1 0.958, G1/D3/D2 1.000 (all ≥0.95).
* **H2 ✅** removing the graph primitive zeroes G1; removing the sequence primitive zeroes S1.
* **H3 ✅** ALL12 802.3 ≤ (1−0.0855) × 899.6 = 822.7 → **10.8% saving**.
* **H4 ✅** 802.3 ≤ 1.50 × 732.2 = 1,098.3.
* **H5 ✅** correct primitive used on 23/24 S1 and 24/24 G1 tasks (both ≥0.90).
* **Verdict: `CROSS_DOMAIN_SELECTION_SUPPORTED`.**

## 3. Analysis errata (disclosed)

The first analysis pass reported H5 ❌ because the routing counter compared the `used` label
to the task **kind** (`S1`/`G1`) instead of the primitive label (`SEQ`/`GRAPH`), yielding 0
counts. The raw rows were correct (23 SEQ, 24 GRAPH). A separate correction script
recomputed the stats/flags/verdict from the **same raw rows**; no hypothesis, threshold, seed
or row was changed. Result: H5 ✅ and the verdict moves from `PARTIAL` to
`CROSS_DOMAIN_SELECTION_SUPPORTED`. The correction is recorded in
`CROSSDOM1_RESULTS.json → analysis_correction` and `fix_crossdom1_analysis.py`.

## 4. What the data establish

1. **Cross-data-type composition works.** One process retains a sequence primitive and a
   graph primitive, routes by input type, and covers all four task types. Removing either
   primitive zeroes exactly its type.
2. **Conditional invocation saves 10.8%** versus always fitting the relevant primitive,
   matching the dev-calibrated prediction (10.69%).
3. **Capability-for-compute:** ALL12 is +9.6% over ALL10 (802.3 vs 732.2) for two extra task
   types; ALWAYS is +22.9% (899.6). Conditional invocation cuts the cross-domain tax by more
   than half.
4. **One S1 fit failure (23/24)** is a parameter-identifiability boundary, not a routing
   failure; the graph primitive is 24/24.
5. **No dominance:** ALL10 is cheapest but covers only D3/D2; each single-primitive arm is
   cheaper but loses a type.

## 5. Honest scope

Constructed four-type family (2 tasks per primitive type); 12 held seeds; one host; the
router is an input-type dispatch, not a learned classifier; **external replications: 0**.
The sequence primitive is fitted with INV-5's fast fitter; the graph primitive uses the
54-program synthesis space from CROSS-INV-1.

## 6. Gate status

* **B (new primitives): PASS, bounded** — sequence and graph classes.
* **C (compositional discovery): PASS, bounded** — cross-data-type composition of two
  invented primitives + engine mechanisms.
* **D (composition-preserving selection): PARTIAL** — retention/routing works; no compute
  dominance.
* **E (superior selection): FAIL** — no dominance; ALL10 cheaper where primitives are absent.
* **G (capability per compute): PARTIAL/POSITIVE** — 10.8% below always-fit; +9.6% vs ALL10
  for two extra types.
* **H (second-order): PASS** per SO-3R's 70-seed replication.
* **I third-order: FAIL** (SO-3). **K: PARTIAL/POSITIVE** (graph invention; constructed).
  **O: FAIL** (0 external).

## 7. Exact next objective — CROSS-DOM-2

1. **Out-of-range graph parameters** (larger/denser graphs, different aggregates) to test
   generalization beyond the fitted graph sizes.
2. **Learned cross-type router** compared with the fixed type dispatch on a harder family
   where the input type is ambiguous or the engine fails for multiple reasons.
3. **External reproduction package** for the primitive line; 0 external now.

## 8. Evidence

`CROSSDOM1_PREREGISTRATION.json/.tsq/.tsr` (frozen after dev calibration) ·
`CROSSDOM1_RESULTS.json` (480 rows; `analysis_correction` recorded) ·
`verify_crossdom1_offline.py` (zero CAIN imports; recomputes means, ops, routing, flags and
verdict; `VERIFY_LOG.txt` PASS) · `fix_crossdom1_analysis.py` (analysis correction) · code
`cain/meta_evo_v10/crossdom1_graph_seq.py`.
