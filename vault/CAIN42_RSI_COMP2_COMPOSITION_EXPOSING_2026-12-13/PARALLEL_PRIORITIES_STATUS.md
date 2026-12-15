# COMP-2 parallel priorities — status and designs

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## 1. Genuine primitive invention — NOT TESTED this cycle

COMP-2's depth-3 targets are hardcoded recipes already present in
`el_three_stage_pipeline_synth`, not newly invented primitives. A genuine invention test
remains open.

Existing evidence:
* SO-4 added V5 `WINDOW_SPAN`/`LATCH_TRANSITIONS` and V6 `WINDOW_KTH`; `NO_PRIMITIVE_INVENTION`
  collapsed from 0.8773 to 0.4273 in SO-2. This is a real, bounded operator invention.
* KSR-116's self-made concepts were negative (−0.08 to −0.09 below no memory); planner
  positives were narrow.
* No invented primitive has been validated on an externally authored, protected family.

Required design (not executed):
1. Define a capability gap that no combination of the 10 levers or 8 depth-3 recipes can
   express (verified by exhaustive search on the visible splits).
2. Propose one new primitive with an explicit operational specification.
3. Preregister a novelty/redundancy test against all existing catalog combinations under
   the same budget.
4. Ablate the primitive to establish causal contribution.
5. Evaluate on held-out tasks not used during invention, with independent seeds and full
   cost accounting.
6. Preserve the failure path if the primitive is redundant, ineffective or harmful.

## 2. Third-order RSI — NOT TESTED this cycle

Existing evidence:
* SO-3 (12-12) adaptive trigger selection: adaptive 0.8712/0.8788 vs best fixed
  0.8788/0.8939 at 3.6–3.8× ops; **THIRD_ORDER_MECHANISM_SELECTION_NOT_SUPPORTED**.
* SO-3 (12-11) Q1-vs-Q0: Q1 0.9479 vs Q0 0.9375, ops 0.8583; only
  **LEVEL3_META_EVOLUTION_PARTIALLY_SUPPORTED**.
* Gate K: the SO-4 successor does not transfer to 12 unseen families
  (0.7431 vs 0.7569; **FAMILY_SPECIFIC**).

Required design (not executed):
* Freeze the second-order improvement process and the evaluation tasks before testing.
* Arms: third-order adaptive controller; frozen second-order; compute-matched second-order;
  human-designed meta-controller; higher-order-disabled; nonrecursive/random controls.
* Endpoint: improvement in the **second-order process**, not just task score; persistence
  across generations; ablation of the higher-order operations.
* Preregister a minimum meaningful effect and a decision rule; preserve null/negative.

## 3. Independent reproduction — INTERNAL/OFFLINE ONLY

`REPRO_KIT/` contains the frozen manifest, raw results, verifier and an internal
frozen-salt rerun. It is not an unaffiliated replication. No external party has executed it.
