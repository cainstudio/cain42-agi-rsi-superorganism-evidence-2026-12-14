# RSI-HO-33 — RECALL-GATING THE HARD FAMILY: P=32 + CALIBRATED EVALUATOR IS THE VALID COMBINATION (BUT D4 FAILS)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-33-RECALL-GATED`
**Verdict:** **`P32_NOT_CONFIRMED`** (preregistered all-four gate fails on D4)
**Evidence:** `RECALL_GATED_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho33_recall_gated`

## 1. Question

HO-31's audit found 8/48 truths absent from the P=4 depth-4 catalog on the
calibrated family. HO-32 repaired the truth PROBES but kept the P=4 catalog, so
those 8 unsolvable tasks still cap capability. This applies the HO-25d operating
point (**P=32 dedupe**) to that family and measures the full
catalog × evaluator × budget grid under HO-32's superset truth.

## 2. Pre-registered gates and outcome

| gate | rule | outcome |
|---|---|---|
| D1 | defects(P32) < defects(P4) | **PASS** (8 → 1) |
| D2 | true(P32) > true(P4) @51.2k | **PASS** (0.771 → 0.875, OLD) |
| D3 | UNION gap = 0 at every budget under P32 | **PASS** (0.0 ×4) |
| D4 | false accepts(P32) ≤ false accepts(P4) | **FAIL** (3 → 5, OLD @51.2k) |

**Verdict `P32_NOT_CONFIRMED`** under the pre-committed all-four rule. The FAIL is
real and is not relabelled.

## 3. Full result (48 tasks, superset truth)

| catalog × evaluator | true @51.2k | gap @51.2k | false accepts @51.2k |
|---|---:|---:|---:|
| P4 + OLD | 0.7708 | +0.0625 | 3 |
| P4 + UNION | 0.8333 | 0.0000 | 0 |
| P32 + OLD | 0.8750 | +0.1042 | 5 |
| **P32 + UNION** | **0.9583** | **0.0000** | **0** |

UNION_BATTERY is gap-free and FP-free **at every budget under both catalogs**;
P32 raises its true capability monotonically (0.833→0.958 @51.2k, +12.5 pp).

## 4. What the failure teaches (the important part)

- P=32 **recovers most recall defects** (8→1) and **raises true capability**
  (+10.4 pp OLD, +12.5 pp UNION @51.2k).
- But a larger catalog gives the **uncalibrated OLD evaluator more look-alikes to
  wrongly accept**: FP 3→5, gap 0.063→0.104. D4 therefore fails.
- The **calibrated UNION evaluator is immune** (gap 0, FP 0) and benefits fully.
- **Conclusion:** the catalog fix and the evaluator fix are **complementary, not
  substitutable**. The best architecture on this family is
  **P32 catalog + UNION_BATTERY**, which reaches **true 0.958 with 0 FP**, versus
  the P4+OLD baseline's **0.771 with 3 FP** — **+18.7 pp true capability**.
- **Never use P32 with the OLD evaluator**: it trades recall defects for false
  accepts.

One defect remains at P=32, so this hardest family needs P>32 (or the precheck)
for a fully gated catalog.

## 5. Compute (honest)

2 catalog builds (P4 2,411; P32 2,708); 48 tasks × 2 catalogs × 4 budgets × 2 arms
= **768 solver runs** (≈ same cost as HO-31/32's 384 each, ~26 s) plus defect
checks over superset truth (377 probes). Single core. All charged.

## 6. Honest limits

- 48 tasks, one depth-4 family; FP counts of 3–5 are small (wide binomial CIs).
- The +18.7 pp is on a synthetic DSL family and is **not** a general capability or
  AGI claim.
- 1 residual defect at P32 means the family is not fully gated.
- Internal evaluation; **external replication = 0**.
- An earlier run of this study mistakenly rebuilt P32 with `depth_closure.extend`
  (which re-dedupes on the 4-probe default), silently collapsing P32→P4; the
  assertion `len(l3_32) != len(l3)` now guards against this.

## 7. Exact next objective — HO-34

**P=70 + UNION on the hard family, fresh seeds.** Preregister: P=70 should remove
the last defect (8→0) and push UNION true capability to ≥0.95 at 51.2k with gap 0
and FP 0, at ≤1.15× catalog size; replicate on 8 fresh seeds. Falsifier: P=70
still leaves a defect or introduces an FP under UNION. Also report P32+UNION as
the cost-minimal valid combination.
