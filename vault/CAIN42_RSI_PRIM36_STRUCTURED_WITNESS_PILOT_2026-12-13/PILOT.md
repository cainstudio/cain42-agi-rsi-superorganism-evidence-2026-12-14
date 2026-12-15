# RSI-PRIM-36 — Structured Witness Search: Refused-Registration Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** PRIM-35 (`e74bd2ecb`)
**Evidence:** `PILOT_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

PRIM-35 showed that one active witness query removes the 7 PRIM-33 hidden-wrong accepts. But 304 of 412 ambiguous program pairs had **no witness** within 300 random lists. PRIM-36 asked whether a **structure-directed witness battery** (constant lists, range-1 lists, ascending/descending, alternating, extremes) separates more of those pairs than random search.

## 2. Result

On the 12 PRIM-35 confirm seeds × S1/S2 (427 ambiguous pairs):

| search | pairs with a witness |
|---|---:|
| random 300 lists | 126 |
| structured battery (~130 lists) | 130 |
| structured only (random missed) | **4** |
| combined | 130 |

Structured search adds **4 witnesses out of 427** (`0.9%` of pairs, `3.2%` of previously witnessed pairs). It does not materially change the non-identifying set; roughly **297 pairs remain unseparated** by either search.

## 3. Interpretation

The bottleneck is **not witness-search strategy**. The remaining pairs are either:

1. semantically equivalent on the domain (most likely), or
2. separable only outside the tested input domain (lengths 1–20, values −9..9), which may be irrelevant to the task.

This is consistent with PRIM-35's result: all 7 hidden-wrong accepts were among the pairs that *did* have a witness and were fixed; the no-witness pairs did not produce the observed false accepts on this domain.

## 4. Consequence

Do **not** spend a confirmatory study on structure-directed witness search. The next mechanism should be **equivalence certification**: for a no-witness pair, test agreement on a much larger/exhaustive domain and either certify domain-equivalence or find a separating OOD witness. Only pairs that are *not* equivalent should consume query budget.

## 5. Exact next objective — RSI-PRIM-37

1. **Equivalence certification.** For 297 no-witness pairs, test agreement on 10⁴–10⁵ inputs across the declared domain; if no disagreement, certify domain-equivalence and accept either program.
2. **OOD witness search.** For pairs that differ only outside the visible range, generate structural OOD inputs and measure whether the hidden evaluation ever leaves the domain.
3. **String-domain transfer.** Apply PRIM-35 active witnesses and PRIM-37 equivalence certification to the string feature basis.
4. **Label-budget selection.** Query only pairs that are neither domain-equivalent nor cheaply certifiable; measure labels per resolved false accept.
5. **Permanent registers.** Keep the 7 PRIM-33 false accepts, the 126 witnessed pairs, the 4 structured-only pairs, and the 297 no-witness pairs.

No confirmatory claim is made. The pilot is negative evidence: better witness search is not the main lever.

## 6. Evidence

- `PILOT_RESULTS.json`: 427 pairs, random/structured/combined witnesses, correctness on the first witness.
- `cain/meta_evo_v10/prim36_structured_witness.py`: structured battery and pilot code.
- No preregistration, no Merkle seal, no gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
