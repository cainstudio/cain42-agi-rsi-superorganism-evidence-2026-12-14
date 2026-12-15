# BUNDLE-AWARE SELECTOR — DEV-DERIVED BUNDLE DOES NOT RECOVER ALL-LEVER

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design (no leakage)

- **Derive on dev:** leave-one-lever-out over the 4 LODO meta-dev domains
  (algebraic, graph, sequential, dynamic), 6 dev seeds. Keep levers whose
  removal lowers dev solve by more than 0.02.
- **Confirm on protected:** the derived bundle vs ALL vs CM on the 8 unseen
  domains, 24 fresh seeds, preregistered + RFC-3161.

Derived bundle (5 of 10): `dual_register_grammar`, `fail_fast`,
`fixpoint_graph_grammar`, `stage1_beam_abstraction`,
`two_stage_compositional_synth`.

Notably, `three_stage_pipeline_synth` was dropped on dev (delta 0.0 there) even
though it matters on the unseen set.

## 2. Confirmatory result (24 fresh seeds, 64 tasks)

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| **ALL (10 levers)** | **0.9486** | 11,698 | 0 |
| BUNDLE (5 levers) | 0.8594 | 11,204 | 0 |
| CM | 0.3665 | 39,710 | 0 |

- BUNDLE − ALL: **−0.0892** (95% CI −0.0961 to −0.0823), **0/24 wins**
- Ops ratio: **0.9578×**
- BUNDLE − CM: **+0.4928**
- **Verdict: `BUNDLE_DOES_NOT_RECOVER`**

## 3. Interpretation

A bundle selected on the dev domain family transfers well against the control
(+0.49) but loses **8.9 points** against the full catalog. The minimal sufficient
set is **domain-dependent**: dropping `three_stage_pipeline_synth` on dev costs
~10 points on the unseen family.

So bundle-aware selection does not repair the recursive component either. The
full, static, hand-specified catalog is more robust than any dev-derived subset
tested.

## 4. Status

| Claim | Status |
|---|---|
| Dev-derived bundle recovers ALL on unseen domains | **NO** (−0.0892, 0/24) |
| Bundle still beats CM | **YES** (+0.4928) |
| Static all-lever remains the best architecture | **YES** |
| Recursive selection component adds value | **NO** on this benchmark |
| External replication | **0** |

## 5. Evidence

- `RSI_HO21_BUNDLE_DEV.json`
- `RSI_HO21_BUNDLE_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO21_BUNDLE_RESULTS.json`
- Code: `cain/meta_evo_v10/ho21_bundle.py`
- External replication: **0**
