# RSI-OOS-4 — primitives from primitives: a discovered composition becomes a reusable primitive

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-4` · **Prereg SHA-256:** `a68a8873…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`PRIMITIVES_FROM_PRIMITIVES_SUPPORTED`** — P1–P7 all pass
**External replications: 0 · Model calls: 0**

## 1. Question

OOS-3 showed that two libraries learned from disjoint families compose zero-shot (`B(A(x))`
32/32) and a gate selects the right subset. The next recursion is to make the system's own
discovery a primitive: **after solving composition tasks, promote the discovered chain `B∘A`
into the library**, and ask whether the successor reaches programs that were previously out of
reach — without losing what it had.

## 2. Mechanism

* Libraries as in OOS-3: **A** = `win3_sum∘diff1`, `square∘prefix_sum`; **B** =
  `mod3∘prefix_sum`, `diff1∘square`.
* 12 composition development tasks are solved with the union; the full inner chain of each
  winning program is counted. The top two chains are promoted as **C1, C2** (4 base stages
  each): `win3_sum∘diff1∘prefix_sum∘mod3` and `square∘square∘prefix_sum∘diff1`.
  This is **learned promotion**, not a hand-written macro.
* Held tasks force the composite: depth-5 `A(u(C(x)))` and depth-8 `A(C2(C1(x)))`, both
  filtered at construction so the A+B union cannot solve them.
* The gate uses 3 proposal + 10 validation examples (13 of 14), so a candidate that matches a
  prefix but not the task cannot win. This was necessary: with 9-of-14 validation the gate
  locked onto a part and missed the composite.

Arms: `BASE`, `LIB_AB`, `LIB_C` (A+B+C), `GATE_AB`, `GATE_C`. 16 fresh drand seeds,
176 tasks (11 roles/seed).

## 3. Result

| arm | solve | mean ops | vs BASE |
|---|---:|---:|---:|
| BASE | 0.545 | 56,696 | 1.000× |
| LIB_AB | 0.727 | 54,902 | 0.968× |
| LIB_C | 1.000 | 23,508 | 0.415× |
| GATE_AB | 0.727 | 38,768 | 0.684× |
| **GATE_C** | **1.000** | **14,550** | **0.257×** |

| subset | LIB_C | LIB_AB | BASE | GATE_C |
|---|---:|---:|---:|---:|
| C-depth5 (`A(u(C(x)))`) | **1.000** (31,464) | 0.000 (137,718) | 0.000 (93,254) | **1.000** (18,513) |
| CC depth8 (`A(C2(C1(x)))`) | **1.000** (17,418) | 0.000 (137,718) | 0.000 (93,254) | **1.000** (14,525) |
| A/B/AB (plain) | 1.000 | 1.000 | 0.667 | 1.000 (2,684) |

* **P1 ✅** C-depth5: LIB_C 1.000; LIB_AB 0.000; BASE 0.000.
* **P2 ✅** depth-8: LIB_C 1.000; LIB_AB 0.000; BASE 0.000.
* **P3 ✅** GATE_C reaches both (1.000 / 1.000).
* **P4 ✅** GATE_C 14,550 ≤ 0.75 × 56,696 = 42,522 → **0.257×**; solve 1.000 ≥ 0.545.
* **P5 ✅** on A/B/AB tasks GATE_C 2,684 ≤ 1.10 × GATE_AB 8,374 → **0.321×**; solve equal.
* **P6 ✅** GATE_C selects a composite on **100%** of C tasks.
* **P7 ✅** 0/704 accepted solutions hidden-wrong.
* **Verdict: `PRIMITIVES_FROM_PRIMITIVES_SUPPORTED`.**

## 4. What the data establish

1. **A discovered composition can be reified as a primitive.** Two chains learned from
   composition dev tasks, promoted by frequency alone, make depth-5 targets reachable
   (32/32) where the union of their parts cannot (0/32).
2. **The recursion compounds.** The promoted primitives compose again: depth-8
   `C2(C1(x))` is solved 16/16 at 17,418 ops, while the un-promoted union exhausts at
   137,718 ops and solves none.
3. **No capability regression.** On A/B/AB tasks the successor is 0.321× the parts-only gate
   and solves everything; overall it is 0.257× base, 0.428× the un-promoted library.
4. **Gate validation matters.** With 9-of-14 evidence the gate chose a part and missed the
   composite on one depth-5 role; requiring 13-of-14 fixed it. This is a concrete
   false-engagement failure mode and its repair.

## 5. Honest bounds

* **C tasks are constructed** so the A+B union cannot solve them; "union fails" is a
  manipulation check, not a discovery. The real result is that the promoted composite
  reaches them at bounded cost.
* **The gate is a restricted search** over `A(L)`, `A(u(L))`, `A(L2(L1))`; it knows the
  library structure in advance.
* **The composites are 4-stage chains**, not new algorithms; promotion is frequency counting
  over winning chains.
* One constructed family, one host, **external replications 0**.
* Construction-time filtering (union search on candidate C tasks) charged separately:
  **725,935** ops, disclosed in the results.

## 6. Verification and compute

`verify_oos4_offline.py` (zero CAIN imports) re-implements the DSL and the 13-of-14 gate,
checks the prereg hash/status/external count/code hashes and the 176-task table, re-checks
depth-1 exclusion, rebuilds the gate subset for every GATE row, **replays all 704 accepted
solutions** and their hidden flags (0 wrong), re-runs union search on a C sample to confirm
the composite is necessary, and recomputes aggregates, contrasts, flags, verdict and the
promotion rule: **OOS4 VERIFIED**.

Compute: **33,162,719** charged primitive applications (BASE 9.98M, LIB_AB 9.66M, LIB_C
4.14M, GATE_AB 6.82M, GATE_C 2.56M) + 725,935 construction-filter ops + 36 dev tasks.
0 model calls.

## 7. Gate status

* **C (compositional discovery): PASS (bounded)** — first promotion of a discovered
  composition into a reusable primitive, and composition of promoted primitives.
* **D (composition-preserving selection): PASS/PARTIAL** — the gate selects composites or
  parts; still a restricted search.
* **E (superior selection): PARTIAL/POSITIVE** — GATE_C dominates BASE, LIB_AB, GATE_AB and
  LIB_C on this constructed mix.
* **G (capability per compute): PASS/POSITIVE (bounded)** — 0.257× base, 0.428× the
  un-promoted union, deeper reach.
* **I (third-order): FAIL/PARTIAL** — unchanged. **O (external): FAIL (0).**

## 8. Exact next objective — OOS-5: forgetting and pruning the promoted vocabulary

The promoted vocabulary will grow without bound if every composition is kept. The next
question is **which primitives to forget**:

1. Promote more composites than are useful (C1–C4), then compare: keep-all, frequency-prune,
   and usage-prune on a stream that switches families.
2. Prediction: pruning the low-usage composites cuts search cost on unrelated tasks by ≥15%
   without losing any C-task solve, and a decayed usage score beats a static frequency score.
3. Test whether a promoted primitive can be **decomposed back** into its parts when the
   composite no longer applies (reversible abstraction).
4. External stays 0; package OOS-1..4 as a reproduction kit.

## 9. Evidence

`OOS4_PREREGISTRATION.json/.tsq/.tsr` · `OOS4_RESULTS.json` (880 raw rows, subsets) ·
`OOS4_TASKS.json` (written by the run) · `verify_oos4_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos4_primitive_promotion.py`.
