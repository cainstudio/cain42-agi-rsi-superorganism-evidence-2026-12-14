# LEAVE-ONE-LEVER-OUT — THREE COMPOSITION LEVERS ARE JOINTLY NECESSARY

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Method

8 fresh seeds, 64 tasks (8 unseen domains), engine budget 1000, all 10 levers as
baseline, drop one lever at a time.

## 2. Result

| Removed lever | Solve | Δ vs ALL | Ops |
|---|---:|---:|---:|
| — (ALL) | **0.9570** | — | 11,601 |
| el_two_stage_compositional_synth | 0.3906 | **−0.5664** | 2,658 |
| el_stage1_beam_abstraction | 0.5977 | **−0.3594** | 2,527 |
| el_three_stage_pipeline_synth | 0.8535 | −0.1035 | 11,419 |
| el_dual_register_grammar | 0.8945 | −0.0625 | 12,710 |
| el_io_signature_prior | 0.9512 | −0.0059 | 11,272 |
| el_cegis_residual_repair | 0.9551 | −0.0020 | 11,599 |
| el_fail_fast | 0.9570 | 0.0000 | 16,565 |
| el_fixpoint_graph_grammar | 0.9570 | 0.0000 | 11,601 |
| el_adaptive_budget_allocator | 0.9570 | 0.0000 | 11,601 |
| el_semantic_dedup | 0.9707 | **+0.0137** | 11,682 |

Zero false positives in every arm.

## 3. Interpretation

- The capability is carried by **three composition levers acting jointly**:
  two-stage synthesis (−0.566), beam abstraction (−0.359), three-stage pipeline
  (−0.104).
- The remaining levers are individually near-neutral.
- `el_semantic_dedup` removal slightly **improves** solve (+0.0137), i.e. it is
  redundant or mildly harmful.

**Why the meta selector fails:** these levers are *complementary*. Removing the
beam or two-stage lever alone collapses capability, and adding either alone to a
sparse map may show no marginal gain on a small probe set. A marginal-utility
selector therefore cannot reliably assemble the trio; only joint/bundle selection
can.

## 4. Consequence

A repaired selector must test the composition levers **as a bundle** on a broad
validation set, not one at a time. That is the exact next experiment. The static
all-lever engine remains the strongest verified architecture; the recursive
component is dominated because its objective is mis-specified for complementary
levers.

## 5. Evidence

- `RSI_HO20_LOO.json`
- Code: `cain/meta_evo_v10/ho20_loo.py`
- External replication: **0**
