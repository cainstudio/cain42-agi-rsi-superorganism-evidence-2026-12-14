# RSI-PRIM-38 — String-Domain Active Identifiability: Null Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** PRIM-37 pilot (`357e541fe`)
**Evidence:** `PILOT_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

PRIM-35's active witness query repaired all 7 algebraic false accepts. PRIM-37 showed the remaining 297 ambiguous pairs are domain-equivalent on 5,000 samples. The next generalization question was whether the **mechanism transfers to the string domain**.

## 2. Setup

- 6 seeds × 4 string families (`ST1_monomial`, `ST2_additive`, `ST3_square`, `ST4_residual`) = 24 tasks.
- String basis: `len, count_a, count_b, count_c, distinct, max_run` (57 terms).
- Arms: exact quotient, bounded-residual quotient (`B=256`), precomputed brute force.
- 300 random witness strings per ambiguous pair (lengths 3–20, alphabet `{a,b,c}`).

## 3. Result

| metric | value |
|---|---:|
| tasks | 24 |
| EXACT accepted / hidden-wrong | 12 / **0** |
| BRQ accepted / hidden-wrong | 24 / **0** |
| BRUTE accepted / hidden-wrong | 12 / **0** |
| ambiguous pairs | 12 |
| witnesses found | **0** |
| resolved | 0 |
| single wrong program with no alternative | 0 |

**Pilot verdict:** the string task set has **no hidden-wrong accepts** for any arm and **no witness** for any ambiguous pair. The active-identifiability mechanism cannot be tested here because the baseline is already sound and the ambiguous pairs are indistinguishable on the sampled string domain.

## 4. Interpretation

This is a **null transfer result**, not a failure of the mechanism. The string families in PRIM-30/33 are too easy/separable: BRQ solves all 24 tasks with zero hidden-wrong accepts. There is no soundness gap for active probes to repair, and the 12 ambiguous pairs are likely equivalent on the sampled domain.

The correct conclusion is: **string-domain active identifiability is not demonstrated**, because the test bed lacks the failure mode. It does not refute transfer.

## 5. Exact next objective — RSI-PRIM-39

**Adversarial string tasks that induce known ambiguity.**

1. **Small-sample string families.** Reduce visible examples to 4–6 and add sparse label corruption or bounded residuals; target a non-zero hidden-wrong rate for at least one arm.
2. **Ratio/adversarial terms.** Include string-basis guarded ratios (e.g., `count_a // count_b`) that can overfit small visible sets; check whether two accepted programs disagree on fresh strings.
3. **Active witness test.** Once a failure mode exists, apply the PRIM-35 witness/query and PRIM-37 equivalence certification; measure false-accept reduction and labels per resolved false accept.
4. **Matched-cost controls.** Passive random strings, structured string battery, and a human-designed probe set at the same label budget.
5. **Permanent register.** Keep the 12 ambiguous string pairs and the null result; do not claim transfer.

A new preregistration and new held-out seeds are required. The null pilot must not be promoted as a transfer success.

## 6. Evidence

- `PILOT_RESULTS.json`: 24 tasks, per-arm accepts/hidden-wrong, 12 ambiguous pairs, 0 witnesses.
- `cain/meta_evo_v10/prim38_string_active.py`: string basis, arms, witness search.
- No preregistration, no Merkle seal, no gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
