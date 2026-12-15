# RSI-HO-13B — DIVERSITY GATE: THE ELITE SATURATES, SPREAD DOES NOT BUY IDENTITY

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-13B-DIVERSITY-GATE`
**Preregistration SHA-256:** `cf7cbb66e1e7108b…`
**RFC-3161 timestamp:** verified
**Verdict:** **`SUBSTRATE_CANNOT_SUPPORT_SELECTION`**
**Integrity:** standalone verifier (fold replay, power replay, verdict replay, tamper) — see `verify_ho13b_offline.py`

---

## 1. The falsification attempt

HO-10P/11 concluded that exact Top-1 selection fails because the candidate pool
is a broad δ-equivalence class. That law makes a strong, falsifiable prediction:
build a pool with deliberately separated capability levels, and identifiability
should return.

This study did exactly that. The pool P_G mixes, by construction:

* the three mechanisms the V5 campaign measured as strong
  (`L4_M1`, `L4_M2`, `L4_M3`);
* the V5 level-3 and level-2 references;
* the HO-6 specialist;
* six knob variants spanning the operator space.

12 architectures, 96 fresh task draws, cross-fitted 48/48.

Preregistered gate: **tier ≤ 4 of 12 AND max−min spread ≥ 0.10 on both folds.**
Primary: **P(exact Top-1 at 32 draws/arch) ≥ 0.60** (chance 1/12 = 0.083).

## 2. Result

| Fold | top-tier size | spread | gate |
|---|---:|---:|---|
| A→B | **7 / 12** | **0.335** | FAIL |
| B→A | **8 / 12** | **0.314** | FAIL |
| full sample | **7 / 12** | **0.324** | — |

The spread condition passed *massively*: 0.32 is more than **10× the SESOI**.
The tier condition failed: **7–8 of 12 architectures still sit within 0.03 of
the best**.

| M (draws/arch) | P(exact Top-1) | 95% CI | P(tier hit) | chance |
|---:|---:|---|---:|---:|
| 8 | 0.117 | 0.107–0.127 | 0.976 | 0.083 |
| 16 | 0.121 | 0.112–0.132 | 0.989 | 0.083 |
| 32 | **0.125** | 0.115–0.135 | 0.999 | 0.083 |
| 48 | 0.000 | — | 1.000 | — |

(M=48 is degenerate for this metric — the evaluation half is exhausted, so the
board mean equals the half mean and the target is a different half's argmax. It
is reported for completeness and excluded from interpretation.)

**The elite is `L4_M1`, `L4_M2`, `L4_M3`, `V1`, `V2`, `V4`, `V5` — seven
mechanistically different configurations, all within 0.03 of each other.**

## 3. What this establishes (a stronger law than before)

The divergence hypothesis was the best hope of reviving selection. It is
**rejected in the form tested**:

> Overall pool spread is *not* the causal variable. The causal variable is
> **top-cluster separation**. This substrate's elite saturates at a common
> capability, so widening the pool with weaker arms raises the spread by 10×
> without separating the top. Under saturation, no arrangement of candidate
> arms yields a separated winner, and exact identity remains at ~1/|tier|.

This is consistent with the independent representation-limit probe (graph and
dynamic families floor at 0 levers for every architecture): the engine's lever
space is low-dimensional, so strong policies converge on the same mechanism.

## 4. Decision consequence

Per the preregistered rule, the gate failed, so the verdict is
`SUBSTRATE_CANNOT_SUPPORT_SELECTION`. The planned follow-on — *engine
expressiveness extension* — is now the required next step, not an optional one.

The one remaining positive line is the compute-matched capability signal
(HO-12 secondary, tested as a primary endpoint in RSI-HO-13A).

## 5. Limitations

* One pool construction; "spread" was widened with weak arms, which cannot
  separate the elite by design. A pool built from *strong but different*
  mechanisms could in principle behave better — but this study shows the
  available strong mechanisms already saturate together.
* Constructed microcosm; δ=0.03 is the programme's standing SESOI.
* External replication: **0**.

## 6. Measured compute

| Item | Runs | Wall |
|---|---:|---:|
| Board matrix (12 archs × 96 draws) | 1,152 | see `RSI_HO13B_RESULTS.json` |

## 7. Evidence index

* `RSI_HO13B_PREREGISTRATION.json` / `.tsr`
* `RSI_HO13B_RESULTS.json` — score/ops matrix, folds, power curve
* `verify_ho13b_offline.py`
* `cain/ho10_power/diversity_pool.py`, `cain/ho10_power/phase_ho13b_diversity.py`
