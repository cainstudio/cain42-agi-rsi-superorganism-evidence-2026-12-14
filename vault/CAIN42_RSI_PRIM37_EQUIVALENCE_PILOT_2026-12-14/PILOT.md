# RSI-PRIM-37 — Domain-Equivalence Certification Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** PRIM-36 pilot (`3c9a045a0`)
**Evidence:** `PILOT_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

PRIM-35 resolved all 7 known hidden-wrong accepts with one active witness query, but 297 of 427 ambiguous program pairs had no witness under random or structured search. PRIM-36 showed that better witness search adds only 4 pairs. The remaining question was whether the 297 are a latent soundness risk or merely **domain-equivalent programs**.

## 2. Method

For each of the 427 ambiguous pairs (12 PRIM-35 confirm seeds × S1/S2):

- **Domain sample:** 5,000 inputs with lengths 1–20 and values −9..9.
- **OOD sample:** 5,000 inputs with lengths 1–30 and values −20..20.
- Count the first input where the two programs disagree.

## 3. Result

| set | pairs | domain-separated | domain-equivalent on 5,000 | OOD-only |
|---|---:|---:|---:|---:|
| random/structured witness | 130 | 130 | 0 | 0 |
| **no witness** | **297** | **0** | **297** | **0** |
| total | 427 | 130 | 297 | 0 |

- Exactly the **130 witnessed pairs** are genuinely distinct on the domain.
- All **297 no-witness pairs agree on 5,000 domain samples** and are therefore **domain-equivalent on the sample**.
- **Zero pairs** were separated only out-of-domain; the OOD search adds no new distinctions.

## 4. Interpretation

The PRIM-35 non-identifying set is **benign on the sampled domain**: accepting either program in a no-witness pair does not create a hidden-wrong accept on that domain. The 7 observed false accepts were all in the 130 witnessed set and were fixed by the active query.

This is a sample-level certification, not a proof of semantic equivalence. It is, however, a strong characterization: the mechanism's residual ambiguity is concentrated entirely in pairs that are indistinguishable on the declared input domain, not in unrepaired dangerous pairs.

## 5. Exact next objective — RSI-PRIM-38

1. **Symbolic/exhaustive equivalence** for the 297 pairs on the declared domain (or a principled proof bound), replacing sample certification.
2. **String-domain transfer.** Apply PRIM-35 active witnesses and PRIM-37 equivalence certification to the string feature basis; test whether the mechanism transfers.
3. **OOD relevance test.** Determine whether the hidden evaluation ever leaves the declared domain; if it does, the equivalence certificate must be conditioned on the actual deployment domain.
4. **Query-budget selection.** Use equivalence certification to skip queries for the 297 and reserve the one-query budget for the 130; measure labels per resolved false accept.
5. **Permanent register.** Keep the 130 distinct pairs, the 297 equivalent-on-sample pairs, and the 7 PRIM-33 false accepts.

No confirmatory claim is made. The pilot characterizes the residual ambiguity; it is not a new capability.

## 6. Evidence

- `PILOT_RESULTS.json`: 427 pairs with domain/OOD separation flags.
- `cain/meta_evo_v10/prim37_equivalence.py`: sampling and certification code.
- No preregistration, no Merkle seal, no gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
