# CAIN-42 invention registry

**Rule used here:** an invention is listed according to **how it was found**, not according to how its package describes it. A parameter adjustment is never listed as an invention. "Novel" means new *to CAIN's own library*, as checked by CAIN's anti-wrapper and novelty gates. **Novelty relative to the scientific literature was not assessed** by any CAIN study, and this audit did not assess it either.

| Grade | Meaning |
|---|---|
| **A: found by the system** | The system searched or compressed its way to a primitive or rule that it was not given, and validated it on withheld tasks. |
| **B: designed in the research loop, validated** | The research agent or operator wrote the mechanism. A preregistered study then showed it works against controls. It is an engineering invention, not a self-discovery. |
| **C: hand-specified template + parameter fit** | The template was written by hand and the system only fits its parameters. The benchmark may be admitted *by construction*. |

## Grade A: found by the system

| Invention | Date | Problem it solved | How it was found | Result vs control | Inherited later? | Evidence |
|---|---|---|---|---|---|---|
| **19 library primitives** (autonomous primitive inventor) | 2026-12-11 | 37/40 KSR-81R tasks reachable with the Tier 1–2 library; 3 frontier tasks at 0% solve | Search over a fixed DSL (`SEQ_SCAN`, `TWO_STAGE_COMP`, `FIXPOINT_ITER`, `WINDOW_REDUCE`) with anti-wrapper + V0-novelty gate + boundary stress | 4 previously unreachable tasks unlocked; ablation +0.0967 at 1.003× ops; +0.0688 on unfamiliar `automata_pattern`; 0 FP | Yes, inside RSI-SO-2 (NO_PRIMITIVE_INVENTION ablation −0.054) | [registry JSON](data/CAIN_NEW_PRIMITIVE_REGISTRY.json), [bundle](https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence) |
| Primitives invented by compression (OOS-1) | 2026-12-13 | Construction outside the catalog | Library compression of discovered programs | `CONSTRUCTION_AND_LIBRARY_SUPPORTED` (M1, H1–H5) | Feeds OOS-4 / OOS-10 | [package](vault/CAIN42_RSI_OOS1_OPEN_SYNTHESIS_2026-12-13/) |
| Primitives from primitives (OOS-4), iterated (OOS-10) | 2026-12-13 | Reuse of discovered compositions | A discovered composition is promoted to a primitive, repeatedly | `PRIMITIVES_FROM_PRIMITIVES_SUPPORTED` (P1–P7); `ITERATED_PROMOTION_SUPPORTED` (R1–R5) | Yes (iterated by design) | [OOS-4](vault/CAIN42_RSI_OOS4_PRIMITIVE_PROMOTION_2026-12-13/), [OOS-10](vault/CAIN42_RSI_OOS10_ITERATED_PROMOTION_2026-12-13/) |
| Residual-driven template induction (INV-2) | 2026-12-13 | Who proposes the primitive family? | "The system proposes the primitive family" from residual errors | `TEMPLATE_INDUCTION_SUPPORTED` (H1–H6) | — | [package](vault/CAIN42_RSI_INV2_TEMPLATE_INDUCTION_2026-12-13/) |
| Cross-domain invention (CROSS-INV-1) | 2026-12-13 | Does the invention *process* transfer? | Same process applied to a graph domain | `CROSS_DOMAIN_PRIMITIVE_INVENTED` (H1–H6) | — | [package](vault/CAIN42_RSI_CROSSINV1_GRAPH_2026-12-13/) |
| Evaluator-induced selection rules (PGI-2/3/4R) | 2026-12-13 | A hand-designed short-input rule carried the result | The evaluator induces the length prior and band from its own harvest | `LENGTH_PRIOR_INDUCED_AND_REDISCOVERS_DESIGN`; `BAND_INDUCED_FROM_EXPERIENCE`; `LONG_BAND_INDUCED`. Counter-result: PGI-1 `PRIOR_NOT_INDUCED`; PGI-5 `NOT_SUPPORTED` | — | [PGI-2](vault/CAIN42_RSI_PGI2_ROBUST_INDUCTION_2026-12-13/) |
| Prior-free pairwise screen (HO-17) | 2026-12-12 | Discovery depended on a hand-authored bundle (HO-15/16) | Learned pairwise screen | `LEARNED_BUNDLES_REPLACE_PRIOR` | — | [package](vault/CAIN42_RSI_HO17_LEARNED_BUNDLES_2026-12-12/) |

### The 19 primitives in detail (from `CAIN_NEW_PRIMITIVE_REGISTRY.json`)

| ID | Domain | Kind | Discovered on task | AST size | Discovery ops | Boundary cases | Program (abridged) |
|---|---|---|---|---:|---:|---|---|
| `prim_alg_p4_cb1f9b3e` | algebraic | SEQ_SCAN | `alg_sum_sq_diff` | 22 | 31 | 5/5 | `if_pos_idx(add(acc, mul(sub(x, prev_x), sub(x, prev_x))), acc)` |
| `prim_alg_p4_b66a0e3d` | algebraic | SEQ_SCAN | `alg_prefix_shifted_max` | 13 | 47 | 5/5 | `add(acc, sub(x, p))` |
| `inv_alg_g3_5e0967f0` | algebraic | SEQ_SCAN | `alg_poly_drawdown` | 16 | 33 | 5/5 | `mod(add(mul(acc, p), x), 97)` |
| `prim_alg_p4_4c3a8e18` | algebraic | TWO_STAGE_COMP | `alg_poly_drawdown` | 32 | 566 | 5/5 | `stage1={"kind": "SEQ_SCAN", "init": "const_0", "step_ast": {"op": ", combiner=pipe_direct, stage2={"kind": "TW` |
| `prim_alg_p4_37da0ff4` | algebraic | SEQ_SCAN | `alg_clipped_rec_sum` | 16 | 233 | 5/5 | `max(0, sub(add(acc, x), p))` |
| `prim_gra_p4_9dd2aaaf` | graph | TWO_STAGE_COMP | `grp_reachable_val_sum` | 9 | 19 | 4/4 | `stage1={"kind": "FIXPOINT_ITER", "init": "src_1_else_0", "agg": "nb, combiner=emit_mask_sum_vals` |
| `prim_gra_p4_2f7f33e6` | graph | TWO_STAGE_COMP | `grp_dist_weighted_val` | 9 | 19 | 4/4 | `stage1={"kind": "FIXPOINT_ITER", "init": "src_0_else_99", "agg": "n, combiner=emit_weighted_vals` |
| `inv_gra_g3_d99312eb` | graph | FIXPOINT_ITER | `grp_cc_span` | 6 | 222 | 4/4 | `init=node_val, agg=nbr_min, relax=min_self_agg, emit=vec` |
| `prim_gra_p4_a34951f0` | graph | TWO_STAGE_COMP | `grp_cc_span` | 15 | 286 | 4/4 | `stage1={"kind": "FIXPOINT_ITER", "init": "node_val", "agg": "nbr_ma, stage1b={"kind": "FIXPOINT_ITER", "init":` |
| `prim_gra_p4_8dcfed99` | graph | TWO_STAGE_COMP | `grp_far_nodes_max` | 9 | 21 | 4/4 | `stage1={"kind": "FIXPOINT_ITER", "init": "src_0_else_99", "agg": "n, combiner=emit_ge3_max_vals` |
| `prim_seq_p4_ce375304` | sequential | WINDOW_REDUCE | `seq_window_k_max_sum` | 5 | 169 | 5/5 | `win_mode=param_k, agg=sum, emit=max_vec` |
| `inv_seq_g3_920347c8` | sequential | SEQ_SCAN | `seq_prefix_range_span` | 10 | 177 | 5/5 | `min(acc, x)` |
| `prim_seq_p4_07664926` | sequential | TWO_STAGE_COMP | `seq_prefix_range_span` | 23 | 652 | 5/5 | `stage1={"kind": "SEQ_SCAN", "init": "first_x", "step_ast": {"op": ", stage1b={"kind": "SEQ_SCAN", "init": "fir` |
| `prim_seq_p4_69b17796` | sequential | TWO_STAGE_COMP | `seq_longest_above_half_rmax` | 28 | 518 | 5/5 | `stage1={"kind": "SEQ_SCAN", "init": "first_x", "step_ast": {"op": ", combiner=pipe_above_half_z, stage2={"kind` |
| `prim_dyn_p4_f9577eb6` | dynamic | TWO_STAGE_COMP | `dyn_ewma_residual_abs` | 28 | 20 | 5/5 | `stage1={"kind": "SEQ_SCAN", "init": "const_0", "step_ast": {"op": ", combiner=emit_abs_x_minus_z` |
| `prim_dyn_p4_c42bd876` | dynamic | TWO_STAGE_COMP | `dyn_regime_switch_count` | 40 | 352 | 5/5 | `stage1={"kind": "SEQ_SCAN", "init": "const_0", "step_ast": {"op": ", combiner=pipe_direct, stage2={"kind": "SE` |
| `prim_dyn_p4_e72920cd` | dynamic | TWO_STAGE_COMP | `dyn_shock_persistence_max` | 43 | 509 | 5/5 | `stage1={"kind": "SEQ_SCAN", "init": "const_0", "step_ast": {"op": ", combiner=pipe_x_minus_z, stage2={"kind": ` |
| `inv_gra_g3_7148b102` | graph | FIXPOINT_ITER | `grp_far_nodes_max` | 6 | 104 | 4/4 | `init=src_0_else_99, agg=nbr_min, relax=min_self_agg_plus1, emit=vec` |
| `inv_dyn_g3_f8399c30` | dynamic | SEQ_SCAN | `dyn_ewma_residual_abs` | 25 | 33 | 5/5 | `if_pos_idx(floordiv(add(mul(acc, sub(100, p)), mul(x, p)), 100), x)` |


**Auditor's reading.** These are real search achievements: each program was found by the system, passed boundary stress, and solved tasks the earlier library could not reach. Most of them are **re-derivations of familiar computations** inside CAIN's DSL. They include a running minimum (`min(acc, x)`), min-label propagation for connected components (`FIXPOINT_ITER`, `nbr_min`, `min_self_agg`), BFS-style distance relaxation (`min_self_agg_plus1`), an integer EWMA, and Horner-rule polynomial evaluation mod 97. They are "new primitives" for CAIN; they are not new algorithms for computer science. All 19 have `gen_discovered = 3` and unlock exactly one task each.

## Grade B: designed in the research loop, validated under preregistration

| Mechanism | Date | What it does | Result | Evidence |
|---|---|---|---|---|
| **Adaptive Discovery Stream V2** | 2026-12-11 | Adaptive discovery search replacing the static AI_SG design | 0.9789 vs HUMAN 0.8289 (+0.150 [+0.131, +0.169]) at **0.673×** compute, 30 seeds | [bundle](https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence) |
| **FULL_RECURSIVE_META_V3** (meta-policy updates + inheritance + invention + diagnosis) | 2026-12-12 | Updates its own search policy across generations | +0.040 vs first-order at 1.006× ops; +0.129 vs compute-matched at 0.807× | [RSI-SO-2](https://github.com/cainstudio/cain42-meta-evolution-rsi-so2-so3) |
| Elimination-designed queries (QUERY-2) | 2026-12-13 | Pick the input that best splits surviving hypotheses | Identifies an underdetermined program in one step (E1–E5) | [package](vault/CAIN42_RSI_QUERY2_ELIMINATION_2026-12-13/) |
| Version-space abstention (ABSTAIN-1) | 2026-12-13 | Turns silent induction failures into abstentions | `CALIBRATED_ABSTENTION_SUPPORTED` (H1–H6) | [package](vault/CAIN42_RSI_ABSTAIN1_VERSION_SPACE_2026-12-13/) |
| Two-layer key-agnostic gate (GATE-2) | 2026-12-14 | Closes the GATE-1 floor miss | `TWO_LAYER_GATE_SUPPORTED` | [package](vault/CAIN42_RSI_GATE2_KEYAGNOSTIC_2026-12-14/) |
| Magnitude-ladder closure (BOUND-6) | 2026-12-14 | Covers large-magnitude tails | pooled 0.833 → 1.000, large tails 0 → 1.000 at 31–39 labels | [package](vault/CAIN42_RSI_BOUND6_LADDER_EDGE_2026-12-14/) |
| Budgeted depth-3 (RESID-7) | 2026-12-14 | Turns a 5.27×-ops capability gain (RESID-6) into an efficiency gain | +0.0882 (+3 tasks), p = 3.05e-5, 1.057× ops; generic beam control gained 0 | [package](vault/CAIN42_RSI_RESID7_BUDGET3_2026-12-14/) |
| Structural shift probes (PRIM-30) | 2026-12-13 | Same-distribution validation certified the wrong primitive | `SHIFT_CERTIFICATION_GAP_CONFIRMED_AND_REPAIRED` | [package](vault/CAIN42_RSI_PRIM30_SHIFT_CERTIFICATION_2026-12-13/) |
| Governed journalled mission runner (E124) | 2026-11-20 | Resumable 12-hour runs with hash chain, signed checkpoints and refusal on corruption | 12.003 h, 0 failed cycles, 0 restarts (operational) | [FRONTIER](FRONTIER_2026-12-14.md) |

## Grade C: hand-specified template + parameter fit

| Item | What the package itself says | Why it is grade C |
|---|---|---|
| **LEN_SCALE** (INV-1, `PRIMITIVE_INVENTED`, "a genuinely new primitive") | `LEN_SCALE(T, k, reducer)`; "fitted per task by enumerating its parameter space … a bounded search (≤275 candidates)". Held-out: BASE 0.000, BASE_8X 0.000, INVENT **1.000** on 192 tasks | The template was written by hand in the study. Tasks are admitted only if no existing candidate fits *and* LEN_SCALE fits, so the 0 → 1.000 jump holds **by construction**. Valid as a test of the fitting procedure, not as autonomous invention. [package](vault/CAIN42_RSI_INV1_LEN_SCALE_2026-12-13/) |

Other packages whose verdicts claim an invention (PRIM-2 global-context gating, SCHEMA-1 parameter invention, XCOMP-1 composition) have their original verdicts in the [registry](RESEARCH_REGISTRY.md). **This audit did not grade how they were found** at the depth applied to INV-1, so they are not listed in grades A–C.

## Timeline of inventions

```mermaid
timeline
  title Inventions and mechanisms (sealed dates)
  2026-11-20 : E124 governed mission runner
  2026-12-11 : Stream V2 : 19 DSL primitives (autonomous inventor)
  2026-12-12 : FULL_RECURSIVE_META_V3 : HO-17 prior-free screen
  2026-12-13 : OOS-1 / OOS-4 / OOS-10 promotion : PGI-2/3/4R induced rules : QUERY-2 : ABSTAIN-1 : INV-1 LEN_SCALE (grade C) : INV-2 template induction : CROSS-INV-1
  2026-12-14 : GATE-2 : BOUND-6 ladder : RESID-7 budgeted depth-3
```

Before / after comparisons with measured data: [Stream V2](figures/stream_v2.svg) · [RSI-SO-2 arms](figures/rsi_so2_arms.svg).
