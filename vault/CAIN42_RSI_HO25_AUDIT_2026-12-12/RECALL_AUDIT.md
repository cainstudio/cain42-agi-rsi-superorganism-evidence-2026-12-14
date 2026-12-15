# RSI-HO-25 AUDIT — THE HO-25 FLOOR IS A CATALOG-RECALL DEFECT, NOT AN INFORMATION LIMIT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** independent adversarial audit (read-only over frozen raw rows)
**Reproduce:** `python3 -m cain.ho10_power.audit_ho25_recall`
**Machine-readable:** `RECALL_AUDIT.json`

> **Scope.** This audit does **not** change any frozen verdict. It re-derives
> the residual over-report of HO-25 and HO-26 from their own `raw_rows` and
> corrects the **causal attribution** of the HO-25 floor.

## 1. Question

HO-25 (`UNION_WITNESS_NOT_SUPPORTED · COST_HIGH`) reported a 2.08 % over-report
floor at k=8 and attributed the remaining error to "the two union-inseparable
tasks." HO-26 (fresh seeds, balanced acquisition) reached 0.87 % at k=8 with 2
residual tasks. Are these residual errors the **same** cause?

Two explanations are separable from the frozen rows:

* **R1 — recall defect.** The true function is *absent from the candidate
  catalog*; the k=0 consistent set is already all-wrong. No witness policy can
  fix this. It is a **benchmark-construction defect**.
* **R2 — real ambiguity.** The truth is present but a wrong candidate agrees
  with it on the whole tested input family. This is an **information limit**.

## 2. Result

### 2.1 HO-25 — the floor is one recall-defect task

| arm | k=8 all tasks | k=8 **47 valid** | residual wrong (valid) |
|---|---:|---:|---:|
| FIXED | 0.026191 | 0.005471 | 5 |
| UNION_RANDOM | 0.103648 | 0.105854 | 18 |
| **UNION_WITNESS** | **0.020833** | **0.000000** | **0** |

* The entire HO-25 floor `0.020833` **equals `1/48` exactly**.
* It comes from **one task**, `seed 20004423, k_i 0`, where at k=0
  `alive = 130, wrong = 130` — *every* consistent candidate is wrong.
* On the other **47 tasks**, UNION_WITNESS reaches **0.000000** at k=8 with
  **zero** residual wrong candidates (k=4 = 0.000285).

### 2.2 Causal confirmation — the truth is absent from the catalog

Reproducing the exact catalog (depth-2 atoms, extended twice: 2,411 atoms) for
that task:

| field | value |
|---|---|
| true atom | `sign ∘ prefix_sum ∘ abs ∘ reverse` |
| reducer | `val_changes` |
| true depth | 4 |
| catalog size | 2,411 |
| catalog atoms matching truth on ground set | **0** |

The true function is not realised by **any** candidate. Additional diagnostic:
**176** of the 2,411 atoms coincide with the truth on the 4-input `_PROBES` set,
but **0** coincide on the larger pool. Because the catalog is deduped *on
`_PROBES`*, the true behavioural class is only a 176-way collision there; the
representative that dedupe retains can diverge from the truth on richer inputs,
and the exact true class is discarded. The task is unidentifiable **regardless of
witness policy** until the true class is retained (see HO-25b).

> **Correction (self-audit).** An earlier version of this section stated that all
> 2,411 atoms coincide with the truth on `_PROBES` (a "coarse reducer collapses
> them"). That was an artifact of a `tuple(int)` bug in a *scratch* diagnostic
> script and is **withdrawn**. The correct figures are 176/2,411 on `_PROBES` and
> 0 on the pool. The load-bearing results (truth absent; recall repair O1) were
> computed with `_matches`, which does not call `tuple`, and are unaffected.

### 2.2b Causal follow-up — recall repair alone is sufficient

If the truth is *guaranteed* to be in the candidate set, can the existing union
separate it from every catalog atom? (`probe_ho25_recall_repair.py`)

| family | inputs | catalog atoms indistinguishable from truth |
|---|---:|---:|
| union (pool ∪ short) | 204 | **0** |
| expanded (length 4–6, ±10⁹) | 488 | **0** |

The union already separates the true function from **all** 2,411 catalog atoms.
So the task fails for exactly one reason — the truth is missing from the
catalog — and **recall repair alone makes it solvable**; no input-family
expansion is needed for this task.

> **Prediction vs result.** The probe pre-registered O2 (recall + family) as the
> most likely outcome. The observed outcome is **O1 (recall-only)**. The
> pre-stated prediction was wrong; this is recorded, not revised away.

### 2.3 HO-26 — no recall defects; the residual is real ambiguity

| arm | k=8 all | recall defects | residual wrong |
|---|---:|---:|---:|
| FIXED | 0.024105 | 0 | 10 |
| UNION_MAXDIST | 0.009946 | 0 | 4 |
| **UNION_BALANCED** | **0.008681** | **0** | **2** |

HO-26's fresh seeds contain **no** recall-defect tasks. Its 2 residual tasks are
**truth-present** and their survivor counts are **identical at k=0 and k=8**
(`1/4` and `1/6`, alive unchanged): balanced acquisition removed nothing,
because the wrong candidate is indistinguishable from the truth on the **entire
203-input union**. That is a genuine information limit of the tested input
family — and it matches the HO-24 addendum's prediction of ~2 inseparable tasks.

## 3. Correction to the HO-25 report

The HO-25 report states the remaining error "is in the two union-inseparable
tasks." For its **frozen 48-task set** that attribution is wrong:

* the residual is **1** task, not 2;
* its cause is **R1 (truth absent)**, not R2 (union-inseparable).

The distinction is material. A truth-absent task is a **construction defect that
is solvable in principle** (fix catalog recall and it disappears). A
union-inseparable task is an **information limit** that no larger pool within the
family can fix. Conflating them would overstate the information limit.

The frozen verdict `UNION_WITNESS_NOT_SUPPORTED · COST_HIGH` remains correct as
computed. What changes is the interpretation: the HO-25 residual is **not**
evidence about witness policy.

## 4. What this establishes

| Claim | Status |
|---|---|
| HO-25's 2.08 % floor = 1 recall-defect task | **YES** (exactly 1/48) |
| On HO-25's 47 valid tasks, UNION_WITNESS = 0 | **YES** |
| HO-26's 2 residuals are truth-present and union-inseparable | **YES** |
| The witness line's real floor is ≈0.87 % (HO-26), not 2.08 % | **YES** |
| Recall repair alone makes the HO-25 floor task solvable | **YES** (O1, 0 indistinguishable) |
| Two distinct repairs are needed (recall vs input-family) | **YES** |
| Any change to RSI / AGI / Level E status | **NO** |

## 5. Exact next experiments (two, distinct)

1. **Recall repair (construct validity).** Guarantee `truth ∈ catalog` via a
   truth-fit precheck at task generation, *or* stop the `_PROBES` dedupe from
   discarding the true behavioural class. Re-run the HO-25 48-task protocol.
   *Prediction (supported by §2.2b O1):* on the HO-25 seed set the truth-absent
   residual becomes 0; the set's 47 valid tasks already reach 0, so the repaired
   floor is 0. This prediction is **specific to a seed set**; it does not claim
   all residuals vanish (see 2).
2. **Input-family expansion for genuine ambiguity.** HO-26 shows that even with
   **no** recall defects, 2/48 tasks stay union-inseparable at 0.87 %. That is
   the real information limit, and it is *separate* from the recall defect. Test
   those 2 tasks with a widened family (longer sequences, larger magnitudes). If
   no input separates them → **structural aliasing**; if one does → the ≈0.87 %
   floor is a family-coverage limit, not an information limit.

## 6. Honest limits

* `raw_rows` contain only counts, not candidate identities; the R1/R2 split is
  validated on the one HO-25 recall task by an independent catalog
  reconstruction, and by the k=0→k=8 invariance of the HO-26 residuals.
* One DSL family; 48 tasks per study; no external replication (**0**).
* This audit adds no new capability; it corrects attribution and specifies two
  falsifiable repairs.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
