# CAIN-42 EVOLUTION REPORT — RSI-HO-14

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `942780608`
**Evidence package:** `CAIN42_RSI_HO14_DEPTH3_2026-12-12/`
**Frozen verdict:** `DEPTH3_REPRESENTATION_SUPPORTED`
**Policy:** `POLICY_SUPERIOR` at 600 ops · `POLICY_NOT_SUPERIOR` at 300 ops

---

## 1. The limitation targeted

HO-13 broke the two-stage ceiling and showed the causal pair `{beam,
two_stage}`. It left two questions: (a) can the system compose *three* stages
over primitives it does not already have, and (b) is the sophisticated search
order doing the work, or is the representation? HO-14 answers both.

## 2. What was built

- `depth3_synth.py`: five new list primitives (`cummax`, `rle_values`,
  `digit_sum_seq`, `median3`, `rank_transform`) absent from the frozen engine,
  a general depth-3 synthesizer over `reducer(atom2(atom1(x)))`, and a
  **compute-matched random depth-3 control** over the same space.
- `phase_rsi_ho14.py`: preregistered two-budget study (600 / 300 ops), 24 dev
  and 24 disjoint held-out seeds, 12 dev and 8 unseen held-out pairs.
- `verify_ho14.py`: standalone recomputation of 20 arm means, 7 paired
  contrasts and every gate; 2/2 tamper mutations detected.

## 3. Raw results

### 3.1 600 ops (capability regime)

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| frozen v4 engine | 0.0625 | 0.0000 | 3391 |
| new-primitive structured depth-3 | **1.0000** | **1.0000** | 3757 |
| new-primitive random depth-3 | 0.8819 | 0.8073 | 4082 |
| existing-atom structured depth-3 | 0.1042 | 0.0000 | 6816 |
| existing-atom random depth-3 | 0.1250 | 0.0000 | 6675 |

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| new depth-3 − v4 | **+0.9375** | [0.9116, 0.9634] | 24/0/0 |
| new − existing atoms | **+0.8958** | [0.8744, 0.9172] | 24/0/0 |
| structured − random | **+0.1181** | [0.0889, 0.1473] | 21/3/0 |
| held new − v4 | **+1.0000** | [1.0000, 1.0000] | 24/0/0 |

### 3.2 300 ops (compute-constrained regime)

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| frozen v4 engine | 0.0243 | 0.0000 | 2953 |
| new-primitive structured | 0.5382 | 0.3802 | 3240 |
| new-primitive random | 0.6007 | 0.4167 | 3175 |
| existing-atom structured | 0.0833 | 0.0000 | 3536 |
| existing-atom random | 0.1007 | 0.0000 | 3507 |

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| new − v4 | **+0.5139** | [0.4679, 0.5599] | 24/0/0 |
| structured − random | −0.0625 | [−0.1396, 0.0146] | 5/3/16 |
| held new − v4 | +0.3802 | [0.3098, 0.4507] | 24/0/0 |

## 4. Gates

| gate | outcome |
|---|---|
| H1 v4 floor ≤0.15 | PASS (0.0625) |
| H2 representation ≥0.85 and ≥v4+0.50 | PASS (1.000, +0.9375) |
| H3 new primitives necessary ≤0.15 | PASS (0.1042) |
| H4 structured > random by ≥0.05 | PASS (+0.1181, CI low 0.0889) |
| H5 held ≥0.60 and ≥v4+0.40 | PASS (1.000, +1.000) |
| H6 low-budget lift ≥0.20 | PASS (0.5382, +0.5139) |

**Primary verdict: `DEPTH3_REPRESENTATION_SUPPORTED`.**

## 5. Compute and false positives

- 480 runs; **1,682,190 actual ops** (both budgets, both families).
- 237 candidate programs were flagged by the independent evaluator on
  `hidden_eval` and rejected. Accepted false solutions: **0**.
- At 600 ops the structured depth-3 arm is 1.108× the v4 engine's ops while
  solving 1.000 vs 0.0625 (capability per op is ~16×).

## 6. Verification and the aborted v2

- RFC 3161 verifies the stamped v3 prereg; v3 reuses the identical seeds and
  design.
- v2 was frozen at 08:02:15Z and crashed before writing any result
  (variable-name collision). Its bytes and TSA are preserved as
  `RSI_HO14_PREREGISTRATION_V2_ABORTED.*` and `RSI_HO14_TSA_V2_ABORTED.json`;
  `RSI_HO14_ABORTED_RUN_V2.json` records the cause.
- Standalone verifier: **PASS**. `sha256sum -c`: **PASS**. Merkle + Ed25519:
  **verified**. Tamper tests: **2/2 detected**.
- External replications: **0**. Independent review: **0**.

## 7. What genuinely improved

1. **General depth-3 composition over new primitives**: 0.0625 → 1.000 at 600
   ops, 24/24 paired wins, and 1.000 on unseen depth-3 pairs.
2. **The new primitives are necessary**: the same depth-3 search over the frozen
   atom catalog reaches only 0.104 (+0.896 gap, 24/24).
3. **Search policy is real but budget-dependent**: structured beats random by
   +0.118 and is cheaper at 600 ops, but random is equal/slightly better at 300
   ops. The robust causal ingredient is representation, not search order.
4. **Honest compute accounting**: the structured arm is 1.108× v4's ops; the
   capability gain is not hidden behind nominal operation counts.

## 8. What did not improve / remains unproven

- The held-out pairs are unseen *combinations of the same five primitives*, not
  a new primitive family. Open-ended compositional generalization is not shown.
- No recursive improvement, no selection advantage, no architecture promotion.
- The depth-3 synthesizer is still an enumerator over a hand-built catalog; it
  does not invent primitives.
- No external replication or independent review.

## 9. Exact next research objective

**Primitive induction, not primitive enumeration.**

1. Induce new atoms from task residuals (e.g., from near-miss programs) instead
   of hand-adding them, with a frozen induction procedure and a budget.
2. Preregister a conditional lift over two controls at equal budget: (a) an
   equal-size random-primitive catalog, and (b) the hand-built HO-14 catalog.
3. Test on a **new primitive family** whose atoms are not in any catalog, with
   dev/held/confirmatory separation.
4. Falsifier: induced atoms do not beat the random-primitive control at equal
   budget, or do not transfer to the new family. In that case the binding
   constraint is primitive *invention*, not composition or search.

## 10. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

The result is a constructed-substrate representation finding, not evidence of
general intelligence, open-ended composition, or recursive self-improvement.
