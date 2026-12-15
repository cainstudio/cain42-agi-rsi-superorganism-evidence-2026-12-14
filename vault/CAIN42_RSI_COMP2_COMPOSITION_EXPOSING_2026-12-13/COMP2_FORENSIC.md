# COMP-2 Phase A — Forensic reconstruction

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Boundary commits:** `5bc66075f` (COMP-1) · `94ce6b3c2` (Gate-K + forensic baseline)
**Machine-readable:** `COMP2_FORENSIC.json`

## 1. Boundary commits inspected

`5bc66075f` contains COMP-1's code (`cain/meta_evo_v10/comp1_complementarity.py`), its
non-sealed dev files, prereg, 120 raw confirm rows, report, verifier and seal. The verifier
recomputes the reported values and passes.

`94ce6b3c2` contains the V8 Gate-K transfer study (`cain/meta_evo_v3/phase_v8_unseen_transfer.py`,
`CAIN42_RSI_V8_GATE_K_2026-12-13/`), the forensic baseline and the gate assessment. Gate K:
SO-4 successor 0.7431 vs predecessor 0.7569, NO_V5 0.7431, compute-matched 0.7639 on 12
unseen families; verdict `FAMILY_SPECIFIC`.

## 2. COMP-1 reconstruction

* Dev: 4 LODO domains (algebraic, graph, sequential, dynamic), 12 seeds.
* LODO bundle: `dual_register_grammar`, `fail_fast`, `fixpoint_graph_grammar`,
  `stage1_beam_abstraction`, `two_stage_compositional_synth`.
* Dropped-lever marginal gains to LODO: `three_stage` **0.0000**, `cegis` 0.0000,
  `io_signature_prior` 0.0000, `semantic_dedup` 0.0000, `adaptive_budget_allocator`
  −0.0292. FWD = LODO.
* Confirm: ALL10 0.9479, LODO/FWD 0.8594, RAND 0.2656, CM 0.3874; FWD vs ALL 0/24;
  FWD vs RAND 24/0; ops ratio 0.9656. Verdict `NOT_SUPPORTED`.

**Discrepancy found:** COMP-1's "forward complementarity" rule is a **solve-margin** rule.
It cannot recover a lever whose marginal value is compute (ops), not solve. This matters
for COMP-2 (see §4).

## 3. Engine and lever reconstruction

The universal engine is `cain/meta_evo_v4/empty_lib_engine_v4.py`. The 10 levers in
`EL_LEVER_CATALOG` are:

| lever | family | actual operation |
|---|---|---|
| `el_fail_fast` | search | early reject on train[0] |
| `el_semantic_dedup` | search | dedup candidate behavior |
| `el_io_signature_prior` | search | reorder atoms/reducers by I/O signature |
| `el_stage1_beam_abstraction` | abstraction | ephemeral atom beam |
| `el_two_stage_compositional_synth` | composition | reducer(atom(x)) search |
| `el_cegis_residual_repair` | cegis | residual repair of near-misses |
| `el_dual_register_grammar` | grammar | 6 fixed streaming/scan candidates |
| `el_fixpoint_graph_grammar` | grammar | graph fixpoint candidates |
| `el_three_stage_pipeline_synth` | composition | **8 fixed recipes** |
| `el_adaptive_budget_allocator` | efficiency | stage budget caps |

**Critical discrepancy.** `el_three_stage_pipeline_synth` is *not* a general depth-3
synthesizer. It is a fixed list of eight recipes. Only two are genuine three-stage
compositions over the universal atoms/reducers:

1. `abs_max(diff1(diff1(x)))` — true depth 3.
2. `sign_changes(nz_filter(diff1(x)))` — true depth 3.

The other six are two-stage (`drawdown(horner)`, `longest_pos_run(prefix_sum)`,
`max_prefix_zero(sign_pm1)`, `max(win3_span)`, `sum(win3_maj_pos)`,
`abs(x0)+sum(abs_diff1)`). The lever's name overstates its implementation.

**Why the old dev sets were blind.** T4/E8 contain no tasks whose target is recipe 1 or 2.
The lever therefore has exactly zero marginal gain on T4 (COMP-1), and a solve-margin
selector correctly (for that dev set) drops it. The failure was a **discovery-set/target
mismatch**, not a selector bug.

## 4. Shallow-shortcut audit

For every COMP-2 task, the generator checks all of:

* `reducer(atom(x))` for every `STAGE1_ATOMS` × `STAGE2_REDUCERS` pair;
* all 6 `DUAL_REG_CANDS`;
* all 628 `IR.enumerate_single_stage_space("sequential", "int")` programs.

A task is admitted only if none fits all visible pairs. In the 48-task dev family and the
48-task held-out family, **0 tasks admitted a shallow fit**.

## 5. Reproduction of the relevant baselines

Before constructing COMP-2, the engine was run on pilot tasks:
ALL10 solved 8/8; `ALL10 − three_stage` failed 8/8; `three_stage` alone solved 8/8;
`2STAGE_ONLY` failed 8/8. The confirmatory baseline reproduced this at 48/48, 0/48, 48/48,
0/48 respectively.

## 6. Recorded discrepancies / non-repairs

* COMP-1's LODO/FWD are solve-margin rules; no compute-margin selection was implemented.
* The "all 10 levers" recovery criterion mixes **capability** levers (`three_stage`,
  `two_stage`, `dual`, `gfix`, `cegis`) with **efficiency** levers (`fail_fast`, `dedup`,
  `prior`, `alloc`, `beam`). A solve-only family cannot make efficiency levers necessary.
* `three_stage` is a hardcoded recipe list, not an invented primitive.
* No historical result was modified; COMP-1 and Gate K files are untouched.
