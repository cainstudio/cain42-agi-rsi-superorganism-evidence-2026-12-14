# RSI-HO-25b — DEPLOYABLE RECALL REPAIR: RICH DEDUPE FIXES THE DEFECT BUT IS NOT A FREE WIN

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-25b-RECALL-REPAIR`
**Verdict:** **`RECALL_REPAIR_NOT_SUPPORTED`** (strict no-regression criterion)
**Evidence:** `RECALL_REPAIR_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho25b_recall_repair`

## 1. Question and causal hypothesis

The HO-25 audit found that HO-25's 2.08 % over-report floor was one task whose
true function was absent from the atom catalog. If the cause is the 4-input
`_PROBES` dedupe (a 176-way behavioural collision on `_PROBES`, 0 on the pool),
then **deduping the catalog on a richer probe set** should retain the true class
and remove the defect.

Pre-stated prediction: rich dedupe reduces recall defects ≥1 → 0 and the
recovered task's over-report falls to 0. Falsifier: a true class still collapses
under rich dedupe, or the repair regresses tasks that were already fine.

## 2. Design

- **std catalog:** `build_atom_catalog(depth=2)` + 2 extensions, deduped on the
  4-input `_PROBES` → 2,411 atoms (the production catalog).
- **rich catalog:** identical construction, deduped on ~70 diverse inputs
  (random POOL, ±10⁶ magnitudes, constants, alternating, short sequences) →
  **2,755 atoms (+14.3 %)**.
- **Discovery set:** HO-25's 48 tasks. **Fresh set:** HO-26's 48 tasks.
- Policy: max-distinctness (min-largest-group) witness over the union; k ≤ 8.
- Metric: `over = wrong/alive` (HO-25 convention; empty ⇒ 0.0).

## 3. Results

### 3.1 Recall defects (stage 1)

| catalog | recall-defect tasks (HO-25 set) |
|---|---:|
| std | **1** (`seed 20004423 k0`) |
| rich | **0** |

### 3.2 The recovered task (stage 2)

With the rich catalog the task is truth-present and resolves:

```
over: 0.9936 → 0.9333 → 0.8000 → 0.5000 → 0.0000 (k=4) → 0 …
```

It becomes solvable in **4 witness queries** — confirming the audit's O1 result.

### 3.3 Fair comparison on the discovery set (stage 3, all 48 tasks)

| catalog | k=8 mean over | k=4 mean over | per-task vs std at k=8 |
|---|---:|---:|---|
| std | 0.020833 | 0.020991 | — |
| **rich** | **0.000000** | 0.000391 | better 1, equal 47, **worse 0** |

### 3.4 Fresh-seed replication (stage 4, HO-26's 48 tasks — falsification)

| catalog | k=8 mean over | per-task vs std at k=8 |
|---|---:|---|
| std | 0.008681 | — |
| rich | 0.007687 | **worse 1** (0.000 → 0.002315), better 1 (0.250 → 0.200) |

There are **no recall defects** on the fresh seeds under either catalog. Rich is
slightly better on the mean, but the larger catalog **regresses one task by
0.23 pp** (a new near-equivalent candidate).

## 4. Verdict and the honest trade-off

**`RECALL_REPAIR_NOT_SUPPORTED`** under the pre-committed rule *"rich must not
regress any fresh task."* One fresh task regressed.

The mechanism finding is nevertheless **confirmed**: the HO-25 floor is a
dedupe-on-weak-probes recall defect, and rich dedupe eliminates it (1 → 0) and
resolves the task in 4 queries. The repair is **not a free, universally superior
change**: +14.3 % catalog size buys defect removal at the cost of one small new
ambiguity on fresh seeds.

**Decision guidance:** adopt rich dedupe only when recall defects are expected
(they are seed-dependent); otherwise the small ambiguity cost argues for the
smaller catalog. This is a **conditional** result, not a global upgrade.

## 5. Compute (honest)

Two catalog builds (~96 k compositions each); 96 tasks × 2 catalogs ×
(`|C| × 204` union predictions + greedy selection) ≈ a few million atom-input
evaluations, single core, minutes. All charged. No GPU, no external API.

## 6. Honest limits

- One DSL family; 48 + 48 tasks; the fresh set's regression is 1 task / 0.23 pp.
- The rich probe set was designed informed by the diagnosed task (possible
  optimistic bias on the discovery set; the fresh set is the real guard).
- A `tuple(int)` bug in an earlier *scratch* mechanism script produced a
  withdrawn claim (all-atoms-coincide); it did not affect any committed
  load-bearing result (those used `_matches`). Corrected in the HO-25 audit.
- Internal evaluation; **external replication = 0**.

## 7. Exact next objective — HO-28

**Recall-defect prevalence and targeted dedupe.** The repair only pays when a
recall defect exists, which is seed-dependent (1/48 in HO-25, 0/48 in HO-26).
Preregister: (a) estimate recall-defect prevalence over ≥500 fresh tasks per
catalog; (b) test a **cheap truth-fit precheck** that flags a task as invalid
before evaluation (no catalog change), versus rich dedupe; (c) accept rich dedupe
only if it removes ≥N defects with ≤1 regression per 100 tasks at ≤1.2× build
cost. Falsifier: defect prevalence is too low to justify the larger catalog.
