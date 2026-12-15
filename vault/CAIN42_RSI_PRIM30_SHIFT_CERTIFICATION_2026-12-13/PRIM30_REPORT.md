# RSI-PRIM-30 — same-distribution validation certifies the wrong primitive; structural probes repair it

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-30-SHIFT-CERTIFICATION` · **Prereg SHA-256:** `3ce8049da69a4678…`
(RFC-3161 frozen after the design pilot, before any held row)
**Verdict:** **`SHIFT_CERTIFICATION_GAP_CONFIRMED_AND_REPAIRED`** — G1–G4 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

PRIM-28 and PRIM-29 both certify a discovered primitive by exact fit on a **held-out set drawn
from the same distribution** as the visible data. PRIM-29's own exploratory shift probe showed the
failure mode: a family using `max(...)` was observationally identical to a single monomial on the
sampled domain. That raises a direct falsification question about the new result:

> Is the hidden check a real certification, or only a same-distribution consistency check that can
> accept a primitive which is **extensionally wrong** where the distribution changes?

This study constructs the ambiguity deliberately, rather than waiting to stumble on it.

## 2. Construction

Two pairs of declared primitives are **exactly equal on the discovery domain**:

| family | discovery domain | true primitive | decoy | why equal on discovery |
|---|---|---|---|---|
| **A** | nonnegative lists containing 0 | `len·range` | `len·max` | `min = 0` ⇒ `range = max` |
| **B** | 0/1 lists | `len·sum` | `len·sum_sq` | `v² = v` for 0/1 ⇒ `sum_sq = sum` |

Every visible example, and every held-out example from the same domain, fits **both** primitives
exactly. The out-of-distribution set is different by construction:

* A-OOD: values −9…9 with at least one negative ⇒ `range > max`.
* B-OOD: values 0…4 with at least one value > 1 ⇒ `sum_sq > sum`.

The task is the true primitive. The solver sees only the discovery-domain visible/held data and
accepts the first candidate in a task-specific permutation. Whether it accepts the true term or the
decoy is decided by the permutation, not by the data.

## 3. Arms

| arm | acceptance rule |
|---|---|
| **STD** | visible exact fit + same-distribution held exact fit (the PRIM-28/29 rule) |
| **PROBE** | STD + exact agreement with the task black box on **12 declared structural probes** (6 inputs with negatives, 6 with values 0…4 and at least one > 1); mismatching candidates are rejected and the scan continues. Each probe costs 2 charged ops (candidate evaluation + oracle query). |

Controls use domains where the twins are distinguishable from the start (A: values −9…9 with a
negative; B: values 0…4 with a value > 1). Both arms should solve; PROBE must not cost more than
1.5×.

## 4. Preregistered hypotheses and result

| # | hypothesis | result |
|---|---|---|
| **G1** | ambiguous, STD: same-dist held solve ≥ 0.95 and OOD solve ≤ 0.70 | ✅ **1.000** same-dist, **0.604** OOD (29/48) |
| **G2** | ambiguous, PROBE: OOD solve ≥ 0.90 and same-dist solve ≥ 0.95 | ✅ **1.000** OOD (48/48), **1.000** same-dist |
| **G3** | controls: PROBE solve ≥ STD − 0.02 and PROBE ops ≤ 1.5 × STD ops | ✅ 1.000 vs 1.000; **2,938 vs 2,438 ops (1.21×)** |
| **G4** | STD attribution: accepted-decoy tasks OOD-fail ≥ 0.95; accepted-true tasks OOD-solve ≥ 0.95 | ✅ **19/19** decoy tasks fail OOD; **29/29** true tasks pass |

**Verdict: `SHIFT_CERTIFICATION_GAP_CONFIRMED_AND_REPAIRED`.**

### Primary table

| group | arm | same-dist solve | OOD solve | decoy accepted | ops |
|---|---|---:|---:|---:|---:|
| ambiguous (n=48) | STD | 1.000 | **0.604** | **19/48 (39.6%)** | 3,631 |
| ambiguous (n=48) | PROBE | 1.000 | **1.000** | 0/48 | 7,098 |
| control (n=24) | STD | 1.000 | 1.000 | 0/24 | 2,438 |
| control (n=24) | PROBE | 1.000 | 1.000 | 0/24 | 2,938 |

The gap is not noise: **19 of 48 tasks (39.6%) were certified by the same-distribution hidden
check while the accepted primitive was the wrong twin**, and all 19 failed off-distribution. The
contingency is exact — accepted decoy → OOD fail, accepted true → OOD pass (G4).

### Probe separation

The verifier recomputed how many of the 12 probes distinguish the decoy on each ambiguous task:
**min 6, max 12, zero tasks with no separating probe**. The repair is therefore not a lucky probe
draw; every task had at least six independent chances to reject the decoy.

## 5. What the data establish

1. **A same-distribution hidden set is not a certification gate.** Exact fit on held-out data from
   the training distribution accepted an extensionally wrong primitive 39.6% of the time, with a
   1.000 "hidden solve" score.
2. **The failure is attributable, not statistical.** Every OOD failure is exactly a case where the
   decoy was accepted; every accepted true term passed OOD (19/19 and 29/29).
3. **A small structural probe set closes the gap.** 12 probes (8 charged ops per accepted
   candidate) removed all 19 errors at 1.21× control cost, with no solve regression.
4. **The result narrows PRIM-28/PRIM-29's scope.** Their "0 hidden-wrong" numbers are correct
   *within their sampled distribution*; they do not establish extensional correctness. The PRIM-29
   verdict stands as a statement about that distribution, not as a general certification of the
   inferred primitive.

## 6. What the data do **not** establish

* **Constructed twins.** The two ambiguities are designed. Real tasks may contain other
  observational equivalences the 12 probes do not separate; the probe set is a declared design
  choice, not a general theory of validation.
* **Black-box query access.** PROBE assumes the system may query the task on new inputs and receive
  labels. That is true here and in active-learning settings; it is not true for a frozen offline
  test set.
* **Probe cost is small only because the candidate set is small.** A larger basis would pay 24 ops
  per accepted candidate; adaptive probe selection is untested.
* **One host, one domain family, external replications 0.** No AGI/RSI upgrade.

## 7. Verification and compute

`verify_prim30_offline.py` (zero CAIN imports) re-implements the algebra, the basis, the solver and
the probe rule; reads the exact dumped task data; **replays all 144 rows** (accepted term, OOD
result, decoy flag, exact ops), recomputes the aggregates, attribution, flags and verdict, and
recomputes per-task probe separation:

```
replayed rows: 144
charged ops (rows + inference): 16105 + 285 = 16390
AMB STD: same-dist 1.000 OOD 0.604 decoy 19/48
AMB PROBE: same-dist 1.000 OOD 1.000 decoy 0
CTL STD/PROBE ops: 2438 / 2938 (1.21x)
probe separation per ambiguous task: min 6, max 12, n_with_zero 0
flags {'G1': True, 'G2': True, 'G3': True, 'G4': True}
PRIM30 VERIFIED
```

Compute: **16,390** charged primitive applications and oracle queries, no model calls.

## 8. Gate status

* **C (compositional discovery): unchanged** — this study tests validation, not discovery.
* **E (selection): NEGATIVE/BOUNDARY** — same-distribution hidden selection is unsound as a
  certification rule.
* **G (capability per compute): POSITIVE (bounded)** — the repair costs 1.21× on controls.
* **I (third-order): unchanged.**
* **O (external): FAIL (0).**
* **Validation gate: new finding** — any claim of the form "the primitive is correct" must specify
  the distribution under which it was validated, or include structural/OOD probes.

## 9. Exact next objective — PRIM-31: adaptive probe selection and OOD re-certification

1. **Adaptive probes.** Choose the next probe to maximize predicted twin separation (e.g., probe
   inputs that make the surviving candidates disagree), instead of a fixed 12-probe set. Target:
   same repair with ≤50% of the queries on the ambiguous families, at ≤1.1× control cost.
2. **Re-certify PRIM-29 under OOD hidden.** Re-run the schema claim with the hidden set drawn from a
   structurally shifted distribution, and with PROBE enabled. Prediction: the 1.000 in-distribution
   result survives; any drop is attributable to a specific twin/feature equivalence.
3. **Probe the scheduler boundary.** Apply the same certification test to the HO-11
   constraint/scheduling family, where the hand-designed schema already reaches 1.00: does
   same-distribution validation certify a schema that fails on shifted instances?
4. **Preserve the negative result.** Keep the 19 certified-but-wrong cases as a named failure set
   (`PRIM30_ROWS.json`); future mechanisms must be scored on it, not only on fresh random tasks.

## 10. Evidence

`PRIM30_PREREGISTRATION.json/.tsq/.tsr` · `PRIM30_RESULTS.json` · `PRIM30_ROWS.json` (144 rows) ·
`PRIM30_TASKS.json` (exact task data) · `PILOT.json` (dev only) · `verify_prim30_offline.py` +
`VERIFY_LOG.txt` · code `cain/meta_evo_v10/prim30_shift_certification.py`.
