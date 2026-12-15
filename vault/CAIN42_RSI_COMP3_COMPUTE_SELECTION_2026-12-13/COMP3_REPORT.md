# RSI-COMP-3 — compute-aware selection cuts ops, but overfits the dev salt; static all-lever remains strongest

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMP-3-COMPUTE-SELECTION` · **Prereg SHA-256:** `a00fdb14…` (RFC-3161 frozen after dev, before held-out)
**Verdict:** **`NOT_SUPPORTED`** — H1 ❌, H2 ✅, H3 ❌, H4 ✅, H5 ✅
**External replications: 0 · Model calls: 0**

## Why this study

COMP-2/2R showed that static ALL10 solves the depth-3+depth-2 family at 767.2 ops, while
solve-margin forward selection (5 levers) matches solve at 908.2 ops. The diagnosis was
that a solve-margin rule cannot see **efficiency** levers (`fail_fast`, `dedup`, `prior`,
`alloc`) whose removal raises ops but not solve. COMP-3 tested two compute-aware rules on
the same frozen family:

* `FWD_SINGLE` — add a lever if it raises d3+d2 solve >0.02, or at equal solve lowers ops
  ≥5%; no multi-lever moves.
* `FWD_PAIR` — same, but when no single lever is eligible, evaluate all pairs and add the
  best eligible pair (crossing the `beam`/`two_stage` complementarity trap).

## Dev salt (3 seeds, non-sealed)

| rule | bundle | d3 | d2 | ops |
|---|---|---:|---:|---:|
| ALL10 | 10 | 1.00 | 1.00 | 767.6 |
| FWD_SINGLE | 3 | 1.00 | **0.00** | 494.4 |
| FWD_PAIR | 5 | 1.00 | **1.00** | 795.3 |
| LODO_COST | 5 | 1.00 | 1.00 | 795.3 |

`FWD_SINGLE` gets stuck at d3-only: `beam` and `two_stage` are each useless alone but
jointly solve d2. `FWD_PAIR` adds both and recovers d2 on dev. `LODO_COST` converges to the
same 5-lever bundle: `{adaptive_budget_allocator, fail_fast, stage1_beam_abstraction,
three_stage_pipeline_synth, two_stage_compositional_synth}`.

## Frozen held-out result (16 fresh drand seeds, 903 rows)

| arm | levers | d3 | d2 | mean ops |
|---|---:|---:|---:|---:|
| **ALL10 (static)** | 10 | **1.000** | **1.000** | **770.3** |
| FWD_SOLVE | 5 | 1.000 | 1.000 | 911.7 |
| FWD_SINGLE | 3 | 1.000 | 0.000 | 494.4 |
| **FWD_PAIR** | 5 | 1.000 | **0.688** | **798.6** |
| LODO_COST | 5 | 1.000 | 0.844 | 798.6 |
| ONLY3 | 1 | 1.000 | 0.000 | 824.1 |
| NO_BEAM | 9 | 1.000 | 0.000 | 512.9 |
| RAND (5, includes three_stage by chance) | 5 | 1.000 | 0.000 | 667.1 |
| CM | 0 | 0.000 | — | 733.0 |

* **H1 ❌** FWD_PAIR d2 **0.688** < ALL10 1.000 − 0.02.
* **H2 ✅** FWD_PAIR 798.6 ≤ 0.95 × FWD_SOLVE 911.7 = 866.1 (−12.4% ops).
* **H3 ❌** FWD_PAIR 798.6 > 1.02 × ALL10 770.3 = 785.7 (by 12.9 ops).
* **H4 ✅** 5 levers < 10.
* **H5 ✅** FWD_PAIR d2 0.688 > FWD_SINGLE d2 0.000 (the pair fallback crosses the dev trap).

**Verdict: `NOT_SUPPORTED`.**

## What the data actually say

1. **Compute-aware selection does reduce ops vs solve-only selection.** FWD_PAIR is 12.4%
   cheaper than FWD_SOLVE at nearly the same d3 coverage, confirming the efficiency-lever
   diagnosis. This is the first measured selection improvement in the COMP line.
2. **But it overfits the 3-seed dev salt.** FWD_PAIR solves d2 on 6/6 dev tasks but only
   68.8% of 32 fresh d2 tasks. The selected bundle is missing whatever `io_prior`/`dedup`
   contributed on the unseen seeds. The dev salt was too small to expose the variation.
3. **Static ALL10 remains strongest.** It is the only arm with d3=1.0 and d2=1.0, and it is
   faster than FWD_PAIR (770.3 vs 798.6). The selected bundle does not match it on solve or
   ops.
4. **The pair fallback is real but insufficient.** H5 passes: the pair rule escapes the
   `beam`/`two_stage` trap on dev. The failure is generalization of the selected bundle,
   not the pair mechanism itself.
5. **Control caveat:** the random 5-lever bundle happened to include `three_stage`, so its
   d3=1.0 is expected and it is not a "no critical lever" control. It still fails d2.

## Final answer

> **Static all-lever execution is the strongest demonstrated architecture in this
> experimental family. Compute-aware selection reduces ops relative to solve-only selection
> but does not match static all-lever on solve or compute, and its selected bundle
> overfits the dev salt. Recursive selection still has no demonstrated advantage over the
> static all-lever baseline under the tested conditions.**

## Honest scope

Constructed COMP-2R micro-family; 3 dev seeds, 16 held seeds; one host; 1000 ops/task;
0 FP; **external replications: 0**. The dev stage is non-sealed by design; the held stage
was frozen before evaluation. The result is a negative for compute-aware selection, with a
clear diagnosis (dev-salt undersampling) and a preserved partial success (ops reduction).

## Evidence

`COMP3_DEV_SELECTION.json` (non-sealed dev), `COMP3_PREREGISTRATION.json/.tsq/.tsr`,
`COMP3_RESULTS.json` (903 rows), `verify_comp3_offline.py` (zero CAIN imports; recomputes
arm stats, flags, verdict, bundle identity and the dev trap; `VERIFY_LOG.txt` PASS), code
`cain/meta_evo_v10/comp3_compute_selection.py`.

## Exact next objective — COMP-4

**Selection with a protected dev split.** Split the dev salt into selection and validation
halves; only add a lever if it improves solve or ops on the selection half **and** does not
regress on the validation half. Preregister the prediction that this removes the d2
overfit and reaches ALL10 solve at ≤1.02× ops with <10 levers. If it still fails, the
correct V8 conclusion is that no selection rule tested here beats static all-lever
execution, and the selection line should close in favour of static all-lever plus a
compute-only pruning pass.
