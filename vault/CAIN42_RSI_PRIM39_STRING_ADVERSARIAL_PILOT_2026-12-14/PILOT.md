# RSI-PRIM-39 — Adversarial String Tasks: Null Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** PRIM-38 pilot (`479606ea7`)
**Evidence:** `PILOT_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

PRIM-38 showed the standard string families have zero hidden-wrong accepts, so active identifiability could not be tested there. PRIM-39 searched for a **string failure mode**: 4 train + 4 test examples, all four string families, 40 seeds (160 tasks), with exact quotient, bounded-residual quotient, and brute force.

## 2. Result

| metric | value |
|---|---:|
| tasks | 160 |
| hidden-wrong accepts | **1** (`ST1_monomial`, seed 18, BRQ) |
| ambiguous program pairs | 80 |
| pairs with a witness | **1** |
| resolved by the witness | 1 |

The single hidden-wrong accept rate is `0.6%`. Witness search finds only `1/80` ambiguous pairs. This is not enough to test a query mechanism at scale, and not enough to support a confirmatory study.

## 3. Interpretation

Small samples do not make the string families robustly ambiguous. The 80 ambiguous pairs are almost all **indistinguishable on the sampled string domain**, and the one failure case is a singleton. The string domain remains a poor transfer test bed for this mechanism as currently constructed.

This is a **null result**, not evidence of transfer and not evidence against it.

## 4. Consequence

Do not spend a confirmatory study on this string construction. Two honest options remain:

1. **Construct a deliberately ambiguous string family** with near-divisibility and sparse corruption at a scale that produces a stable failure rate (e.g., 100+ hidden-wrong cases), then rerun active witnesses and equivalence certification.
2. **Move to a harder domain** (small graph or sequence tasks) where hidden-wrong accepts are known to occur, and test the witness mechanism there.

Given that PRIM-35 is the strongest positive result of the line and still has **zero unaffiliated external replications**, the higher-value next cycle is the reproduction package and independent artifact review, not another weak string variant.

## 5. Exact next objective — RSI-PRIM-40

**Zero-CAIN reproduction package and independent artifact review for PRIM-35.**

1. Self-contained `reproduce_prim35.py`: algebraic regime stream, PRIM-33 adaptive policy, witness/query guard, passive control, statistics; stdlib only.
2. Frozen expected outputs for the 12 confirm seeds and a fresh-seed mode.
3. Offline verifier replaying the 130 distinct pairs and 297 domain-equivalent pairs.
4. Tamper tests and a failure register (7 false accepts, 304 no-witness pairs, 1 string failure case).
5. Invite unaffiliated researchers; record external replications only when genuinely completed.

Secondary track: graph/sequence active identifiability, only if a failure mode is demonstrated in development.

## 6. Evidence

- `PILOT_RESULTS.json`: 160 tasks, 1 hidden-wrong case, 80 ambiguous pairs, 1 witness.
- `cain/meta_evo_v10/prim39_string_adversarial.py`: construction and witness search.
- No preregistration, no Merkle seal, no gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
