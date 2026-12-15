# RSI-AUDIT-4 — the magnitude search range is a controllable cost driver: witness-scaling cuts 4–7 labels with no solve change

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AUDIT-4-WITNESS-SCALED-MAGNITUDE` · **Prereg SHA-256:** `4bfcc25132fbadd9…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`SCALED_SEARCH_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 5,376 · Primitive applications: 1,396,992**

## 1. Why this study

AUDIT-3 synthesized length and magnitude bands at 1.000/0, but magnitude cost **32–35 labels** vs
length **19–25**. The boundary search used a fixed upper bound `MAXV = 4096` regardless of the
witness. This study tests the causal claim that the **declared search range** drives that cost:
after a magnitude witness `V*`, search `[1, 2·V*+2]` instead of `[1, 4096]`. The audit, axis
diagnosis, program construction and length search are unchanged.

## 2. Design — frozen before test seeds

12 fresh drand seeds × 16 tasks. Three magnitude bands `20–38` (lattice 33), `60–72` (65),
`200–260` (257), plus `LEN20_38` as a no-regression control, `COINCIDENT` and `HEAD_ONLY`.
Arms: `FIXED` (4096), `SCALED` (min(4096, 2V*+2)), `ORACLE` (true band), `REFUSE`, `NORMAL`.
Primary: SCALED solve ≥ 0.95, false ≤ 0.05 on all three magnitude bands; paired label reduction
mean ≥ 3 and strictly lower on ≥ 90 % of magnitude tasks; length unchanged.

## 3. Results

| cell | FIXED labels | **SCALED labels** | reduction | SCALED solve / false |
|---|---:|---:|---:|---:|
| `MAG20_38` | 32 | **25** | **−7** | 1.000 / 0 |
| `MAG60_72` | 35 | **29** | **−6** | 1.000 / 0 |
| `MAG200_260` | 41 | **37** | **−4** | 1.000 / 0 |
| `LEN20_38` | 19 | **19** | 0 | 1.000 / 0 |

- **H1 ✅** SCALED 1.000 / 0 false on all three magnitude bands.
- **H2 ✅** paired mean reduction **5.67 labels**, strictly lower on **100 %** of 576 magnitude
  tasks.
- **H3 ✅** length unchanged (19 = 19), solve 1.000.
- **H4 ✅** `ORACLE` 1.000; `REFUSE` solve 0.000; `NORMAL` false 1.000.
- **H5 ✅** `COINCIDENT` solve 0.000 (all committing arms false 1.000); `HEAD_ONLY` solve 1.000,
  false 0.
- **H6 ✅** SCALED mean magnitude labels 30.33 ≤ 32.

**The savings shrink as `V*` grows** (−7, −6, −4), consistent with `log₂(4096/(2V*))`: the scaled
bound removes the excess width above the witness, and for large witnesses the fixed bound is
already close. The audit position, not the boundary search, becomes the dominant cost for large
bands.

## 4. Accounting disclosure

The first execution crashed after the frozen run while reporting the aggregate
`primitive_applications`: the arm result omitted an `ops` field. No preregistered hypothesis uses
ops (the endpoints are solve/false/labels). The fix adds honest per-probe accounting
(`ops = base_ops + 2·probes`) and the **same frozen preregistration and test seeds** were
resumed; the scientific protocol was unchanged. This is disclosed here rather than hidden.

## 5. What genuinely changed

1. **The magnitude cost is a controllable parameter, not a fixed penalty.** A witness-scaled
   bound removes 4–7 labels with identical solve and no length regression.
2. **The cost law is visible:** savings track the excess search width; for large `V*` the audit
   ladder dominates.
3. **The honest floor:** the audit itself costs 14–20 labels on these cells; further gains must
   target the audit, not the boundary search.

## 6. Verification and compute

- Replay verifier: **1,152 rows / 5,376 arm-evaluations, 0 mismatches**. The new mechanism and
  families are independently reimplemented; the OBS substrate is imported read-only (frozen,
  previously sealed) — same disclosure as AUDIT-1/2/3.
- **1,396,992** charged primitive applications; 31.9 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 7. Limits

- Three magnitude bands; all intersect the declared magnitude lattice. A band between lattice
  points (e.g. 100–120) is **unobservable** to a domain-safe audit and is not tested here; that
  is a declaration-coverage boundary, not a search-range issue.
- Only FIXED vs SCALED; other bounds (e.g. `4V*`, a declared lattice) are untested.
- The base `id:sum` is trivial for these families; the study isolates the divergence layer.
- Constructed families; one host; **0 external replications**.

## 8. Architecture update

The divergence stage now has a **scaled search parameter**:

```
witness V* → boundary search over [1, min(cap, α·V*)] with α=2
```

The parameter is declared, measurable and reversible. Search and audit costs are separated in
the accounting, so the next optimization target is explicit.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-AUDIT-5 — audit-ladder cost and declaration coverage.** The remaining magnitude cost is
dominated by the interleaved audit (14–20 labels), and the declared magnitude lattice leaves
gaps.

1. **Adaptive audit:** after the first few probes, prioritise the axis with evidence (e.g. a
   length probe hit only low-magnitude inputs), targeting ≤ 20 labels on magnitude bands at
   solve ≥ 0.90.
2. **Declaration coverage:** test a band between lattice points (100–120) under a domain-safe
   audit; it is predicted unobservable (solve 0, false 1.0). Measure whether any domain-safe
   policy can close it, or whether the only fix is to extend the declared lattice.
3. **Cost-aware synthesis vs refusal:** compare solve per label under a fixed budget, with the
   coincident and head-only controls audited for overlap with every observable ladder.
