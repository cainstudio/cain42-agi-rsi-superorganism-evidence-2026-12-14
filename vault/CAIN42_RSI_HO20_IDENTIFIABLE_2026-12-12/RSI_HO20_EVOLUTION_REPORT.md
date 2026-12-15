# CAIN-42 EVOLUTION REPORT — RSI-HO-20

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `a43dec838`
**Evidence package:** `CAIN42_RSI_HO20_IDENTIFIABLE_2026-12-12/`
**Frozen verdict:** `IDENTIFIABILITY_FIRST_SUPPORTED`

---

## 1. The limitation targeted

HO-19 was a negative: with aliased dev tasks, frequency-based vocabulary
discovery recovered only 1.4–3.5 of 6 latent atoms. That failure was diagnosed
as **non-identifiability**, not a search defect. HO-20 tests the complement:
construct dev tasks where the latent atom is uniquely identified, then ask
whether discovery transfers and whether simple frequency suffices.

## 2. What was built

- Dev tasks are constructed with long inputs (20–30) and a uniqueness filter:
  **exactly one Gen-1 atom** fits each task's visible splits.
- U = 6 atoms with ≥3 unique reducers each.
- Held targets are compositions of two U atoms with new reducers.
- Operators: `UNIQUE` (union of unique fitting atoms), `FREQ` (top-6 winners),
  `RANDOM` (6 uniform), `SINGLE` (Gen-1 single-atom), `FULL` (all pair
  compositions, capped budget).
- 16 fresh seeds; **621,983 actual ops**; 8 rejected candidates, 0 accepted.

## 3. Raw results

| operator | held solve | ops/task |
|---|---:|---:|
| SINGLE (predecessor) | 0.0000 | 6654 |
| **UNIQUE (identified)** | **1.0000** | **1693** |
| FREQ (top-6 winners) | 1.0000 | 1754 |
| RANDOM (equal size) | 0.0234 | 3394 |
| FULL (all atoms, capped) | 0.1016 | 18067 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| UNIQUE − RANDOM | **+0.9766** | [0.9403, 1.0128] | 16/0/0 |
| UNIQUE − SINGLE | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |

Recovery: **6.0/6** for UNIQUE and **6.0/6** for FREQ.

## 4. Gates

| gate | outcome |
|---|---|
| H1 separability: every dev task uniquely identified | PASS |
| H2 UNIQUE recovery 6/6 | PASS (6.0) |
| H3 UNIQUE − RANDOM ≥0.30 | PASS (+0.9766) |
| H4 UNIQUE ≥0.50 | PASS (1.0000) |
| H5 FREQ recovery ≥5 | PASS (6.0) |

**Primary verdict: `IDENTIFIABILITY_FIRST_SUPPORTED`.**

## 5. Compute and false positives

- 16 seeds; **621,983 actual ops**.
- 8 candidates were flagged by the independent evaluator and rejected. Accepted
  false solutions: **0**.
- UNIQUE is the cheapest operator per task (1693 ops vs 6654 SINGLE, 18067
  FULL): the identified pool prunes search.

## 6. What genuinely improved

1. **The HO-19 negative is explained and closed**: discovery fails under
   aliasing (HO-19) and succeeds under separability (HO-20). The binding
   constraint is identifiability, not the clustering/frequency rule.
2. **Discovery transfers**: the identified vocabulary solves depth-2 held
   compositions that single-atom search cannot (0.000 → 1.000, 16/16).
3. **Frequency suffices under separability**: FREQ also recovers 6/6 and reaches
   1.000. No elaborate clustering is needed once the data identify the atoms.
4. **Constraining the pool is essential at fixed compute**: the unconstrained
   FULL pool reaches only 0.102 at the same budget; the discovered pool reaches
   1.000 at ~1/10 the ops.

## 7. What remains unproven

- Separability is **constructed** (long inputs + uniqueness filter); U is
  selected from the given catalog. Held targets are compositions of U by design.
- The system does not *choose* probes to make atoms separable; it is given a
  separable set.
- No open-ended invention, no recursive improvement of the improvement process,
  no AGI, no external replication.

## 8. Exact next research objective

**Active identifiability.** Give the system a query budget over task inputs and
let it choose probes that separate candidate atoms, then compare active probing
against passive random dev examples at equal query cost. Controls: passive
random probes, random active probes, full enumeration. Falsifier: active
probing does not reduce the number of examples or queries needed to identify
the vocabulary. That is the step from *being given identifiability* to
*engineering it*.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a boundary characterization on a constructed substrate: discovery is
possible when the data identify the primitives, and impossible when they do not.
It is not evidence of general intelligence or recursive self-improvement.
