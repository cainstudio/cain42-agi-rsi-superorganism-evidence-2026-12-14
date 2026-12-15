# RSI-HO-16 — BUNDLE ABLATION: DISCOVERY IS LARGELY A HAND-AUTHORED MENU

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-16-BUNDLE-ABLATION`
**Preregistration SHA-256:** `0f5ae6187cb0376a…`
**RFC-3161 timestamp:** verified
**Verdict:** **`DISCOVERY_DEPENDS_ON_HAND_BUNDLE`**

---

## 1. Why this study exists

RSI-HO-15 reported that the cold-start meta-loop discovers the composition
representation and reaches 0.875 on held-out pairs (ablation → 0.000). Before
that could be called "autonomous discovery", one hostile reading had to be
killed:

> `AGNOSTIC_SYNERGY_BUNDLES` is hand-authored and contains exactly
> `["el_stage1_beam_abstraction", "el_two_stage_compositional_synth"]` as a
> single proposal. The loop may simply be **selecting a pre-packaged pair a
> human wrote down**.

## 2. Design

Same family, same adaptation protocol, same held-out pairs, fresh seeds.

| Arm | Proposal space |
|---|---|
| A_CONTROL | bundles enabled (replicates HO-15) |
| **D_NO_BUNDLES** | `AGNOSTIC_SYNERGY_BUNDLES` cleared in-process; only generic arity-2/3 and singleton proposals remain |
| C_ABLATED | two-stage lever removed from the catalogue (negative control) |

R1: held(D) ≥ 0.70·held(A). R2: held(D) − held(C) ≥ +0.15.
`DISCOVERY_ROBUST_TO_BUNDLE_ABLATION` iff both.

## 3. Result

| Arm | held-out solve | beam rate | two-stage rate | meta ops |
|---|---:|---:|---:|---:|
| A_CONTROL | **0.8056** | 1.00 | 1.00 | 18,784 |
| **D_NO_BUNDLES** | **0.3368** | **0.38** | **0.38** | 8,198 |
| C_ABLATED | 0.0000 | 0.00 | 0.00 | 10,147 |

* R1 **FAIL**: ratio 0.3368 / 0.8056 = **0.418** (threshold 0.70)
* R2 **PASS**: D − C = **+0.337** (95 % CI +0.147 to +0.527)

**Verdict: `DISCOVERY_DEPENDS_ON_HAND_BUNDLE`.**

## 4. What the proposal space actually does without the bundle

Lever adoption frequency in the no-bundle arm (24 seeds):

| lever | count / 24 |
|---|---:|
| `el_three_stage_pipeline_synth` | 23 |
| `el_stage1_beam_abstraction` | 9 |
| `el_two_stage_compositional_synth` | 9 |
| `el_cegis_residual_repair` | 5 |
| `el_dual_register_grammar` | 5 |
| `el_fail_fast` | 5 |
| `el_fixpoint_graph_grammar` | 4 |
| `el_io_signature_prior` | 3 |
| `el_adaptive_budget_allocator` | 3 |
| `el_semantic_dedup` | 2 |

Without the human pair, the loop's most-adopted lever is the **wrong**
representation (`three_stage`, 23/24 — HO-13 showed it is redundant once
beam+two are present). It finds the correct pair in only 9/24 runs. The
human-authored bundle is doing the essential work of putting the right *pair*
on the menu.

## 5. Correct scientific claim

> Cold-start representation discovery is **partial and unreliable**: 38 % of
> runs recover the composition pair from primitive proposals (0.337 held-out vs
> a 0.000 causal floor), versus 100 % when a hand-authored two-lever bundle is
> available (0.806). **The human prior contributes the difference.**

This is a materially weaker claim than HO-15's preregistered verdict and it
supersedes it. HO-15's ablation (C = 0.000) remains valid and causal; what is
downgraded is the attribution to autonomous discovery.

## 6. Exact next objective — HO-17

The failure is precise: the proposal *space* is hand-authored, and the search
policy over it is weak (it prefers `three_stage`, which is redundant). The next
experiment must replace the hand-authored bundle list with a **data-driven
bundle generator** and ask whether it recovers the hand-authored performance
without the human pair:

1. On the adaptation probes only, estimate each lever's marginal gain
   (single-lever probe evaluations).
2. Form bundles from the top-k levers by estimated gain (all pairs, or
   greedy pair assembly) — no human pair list.
3. Run the cold-start loop with those generated bundles.
4. Preregistered acceptance: held ≥ 0.70 × hand-bundle control **and** ≥ 0.55
   absolute, with a causal ablation to the two-stage lever.

Prediction: a generic "probe each lever, pair the best" policy recovers most of
the hand-bundle advantage. If it does not, the proposal space itself — not the
policy — is the binding limitation, and the next work is to let the system
*invent* levers rather than select them.

## 7. Limitations

* Same constructed family and primitive catalogues as HO-15.
* One ablation of one bundle list; other hand-authored bundle entries were not
  individually tested.
* External replication: **0**.

## 8. Measured compute

| Arm | runs | meta ops (mean/seed) |
|---|---:|---:|
| A / C | 48 | 18,784 / 10,147 |
| D | 24 | 8,198 |

## 9. Evidence index

* `RSI_HO16_PREREGISTRATION.json` / `.tsr`
* `RSI_HO16_RESULTS.json` — raw rows, lever sets, per-seed outcomes
* `cain/ho10_power/phase_ho16_bundle_ablation.py`
