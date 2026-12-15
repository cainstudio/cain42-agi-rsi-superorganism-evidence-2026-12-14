# RSI-HO-14 — Depth-3 Composition: Representation vs Search Policy

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `DEPTH3_REPRESENTATION_SUPPORTED`
**Policy:** `POLICY_SUPERIOR` at 600 ops · `POLICY_NOT_SUPERIOR` at 300 ops

## What was run

- Five **new primitives** absent from the frozen engine: `cummax`,
  `rle_values`, `digit_sum_seq`, `median3`, `rank_transform`.
- Depth-3 targets `reducer(atom2(atom1(x)))`; 12 dev pairs, 8 unseen held-out
  pairs; 24 dev and 24 disjoint held-out seeds; two budgets (600, 300).
- Arms: frozen v4 engine; new-primitive structured/random depth-3; existing-atom
  structured/random depth-3.
- 480 runs; **1,682,190 actual ops**; 237 rejected hidden-eval candidates,
  **0 accepted false solutions**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho14.py .
```

Recomputes all 20 arm means per budget, all seven paired contrasts and CIs, every
gate, and the false-positive total. Tamper tests: 2/2 detected.

## Result at 600 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| frozen v4 | 0.0625 | 0.0000 | 3391 |
| new-primitive structured | **1.0000** | **1.0000** | 3757 |
| new-primitive random | 0.8819 | 0.8073 | 4082 |
| existing-atom structured | 0.1042 | 0.0000 | 6816 |
| existing-atom random | 0.1250 | 0.0000 | 6675 |

Contrasts (24 paired seeds): representation **+0.9375** [0.912, 0.963], 24/24;
new-vs-existing **+0.8958** [0.874, 0.917], 24/24; structured-vs-random
**+0.1181** [0.0889, 0.1473], 21/3/0; held representation **+1.0000**, 24/24.

At 300 ops the representation lift is still +0.5139 [0.468, 0.560], but the
structured policy does **not** beat random (−0.0625 [−0.140, 0.015]): at a tight
budget, random search over the same depth-3 space is as good or better.

## Interpretation

The robust causal ingredient is **representation**: new primitives plus depth-3
composition, not the hand-built search order. The frozen atom catalog cannot
substitute (+0.896 gap). Search policy is budget-dependent: structured wins at
600 ops and is cheaper than random (3757 vs 4082 ops/task), but not at 300.

## Limits

Tasks are constructed from the new catalog; held-out pairs are unseen
combinations of the *same* primitives. This is not open-ended compositional
generalization. No external replication (0). The v2 preregistration crashed
before producing any result; its bytes and TSA are preserved as
`*_V2_ABORTED`, and v3 reuses the identical seeds and design. Nothing here
establishes AGI, RSI or Level E.
