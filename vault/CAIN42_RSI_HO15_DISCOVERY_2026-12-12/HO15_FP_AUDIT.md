# RSI-HO-15 — FALSE-POSITIVE AUDIT (PROVISIONAL RESULT)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Audit verdict:** **`META_DISCOVERS_PROVISIONAL_FP_FLAGGED`**

## 1. Provenance

- RFC-3161 token: **Verification: OK**
- All five frozen code hashes: **match**
- Prereg contains H1–H4 and the decision rule
  `META_DISCOVERS_REPRESENTATION iff H1 and H2 and H3`.

## 2. Preregistered outcome

| Hypothesis | Requirement | Observed | Pass |
|---|---|---|---:|
| H1 | held(A) ≥ 0.70 × held(B_PAIR) | 0.875 / 0.7778 = 1.125 | **YES** |
| H2 | held(A) − held(C_ABLATED) ≥ +0.15 | +0.875 | **YES** |
| H3 | both levers active ≥70% of A seeds | 100% / 100% | **YES** |
| H4 (secondary) | held(A) − held(CM) ≥ +0.05 | +0.3993 (22/24) | **YES** |

Per the frozen rule, the verdict `META_DISCOVERS_REPRESENTATION` is supported.
The effect is large: the cold-start loop discovers the `{beam, two_stage}` pair
from task evidence and reaches `0.875` held-out versus `0.476` for CM.

## 3. The defect

| Arm | False positives |
|---|---:|
| A_DISCOVER | **4 / 24 seeds** |
| B_PAIR | 1 / 24 |
| CM | 0 / 24 |

The preregistered decision rule has **no zero-FP gate**, but the campaign's
standing standard does. A 4/24 treatment FP rate is material: it means the
discovery process produced near-miss candidates that passed the visible split
and failed hidden evaluation. The reported solves are evaluator-rejected FPs
(so the solve rate is not inflated), but the **FP rate itself** is above the
standard used elsewhere in this lineage.

## 4. Conclusion

- **Supported by its own preregistration:** yes.
- **Compliant with the campaign's zero-FP standard:** **no**.
- Therefore the result is **provisional**, not yet promotable. This is an audit
  flag, not a dismissal of the capability signal.

## 5. Exact next experiment

**HO-15b — zero-FP replication.**
- Same prereg hypotheses and arms, with an explicit **zero-FP gate** added
  before execution.
- 24 fresh drand seeds, fresh held-out pairs.
- Require H1–H3 **and** A FP = 0 (B_PAIR and CM FP also reported).
- Independent verifier, versioned engine artifact.

Falsifier: the zero-FP gate removes the effect, or A's FPs persist.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
