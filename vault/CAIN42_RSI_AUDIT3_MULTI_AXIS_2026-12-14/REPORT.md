# RSI-AUDIT-3 — the witness identifies the divergence axis; length and magnitude bands are both constructible, unions are refused

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AUDIT-3-MULTI-AXIS-SYNTHESIS` · **Prereg SHA-256:** `dc90b55e76342709…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`AUDIT3_MULTI_AXIS_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅ H9 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 7,488 · Primitive applications: 1,982,208**

## 1. Why this study

AUDIT-2 constructed a **length** band from an audit witness (17 labels). The concurrent
two-region audit shows a **magnitude** band (`20 ≤ max|x| ≤ 38`) is a distinct hidden region that
length audits miss. Detection was studied; **synthesis on the correct axis was not**. This study
asks whether the witness can identify the axis and construct the program.

## 2. Mechanism

1. Identify the base `id:sum`.
2. Run an **interleaved, domain-safe** length/magnitude ladder
   (`[1]*L` for L ∈ {8,…,128}; `[V]` for V ∈ declared magnitudes {1,2,3,5,9,17,33,65,129})
   until a probe returns `sum+1`.
3. **Axis diagnosis by cross-probe:** a length hit `L*` is cross-probed at `[L*]` (magnitude
   `L*`, length 1); a magnitude hit `V*` at `[1]*V*` (length `V*`, magnitude 1). If the cross
   probe also diverges, the truth is an out-of-class union → **refuse**; otherwise the axis is
   identified.
4. Binary-search the band boundaries on the diagnosed axis.
5. Commit `sum+1` on the band.

Arms: `MULTI`, `AXIS_ORACLE`, `LENGTH_ONLY`, `MAG_ONLY`, `REFUSE`, `NORMAL`; families
`LEN20_38`, `MAG20_38`, `LEN60_72`, `MAG60_72`, `UNION20_38`, `COINCIDENT`, `HEAD_ONLY`.

## 3. Design — frozen before test seeds

12 fresh drand seeds × 16 tasks/cell. 768 axis tasks (4 cells), 192 union, 192 coincident,
192 head-only. Primary: `MULTI` pooled solve ≥ 0.90, false ≤ 0.05; each cell ≥ 0.85; axis
recovery ≥ 0.95; wrong-axis arms fail; union refused; coincident/head boundaries hold.

## 4. Results

| arm | solve | false | abstain | axis recovery | labels |
|---|---:|---:|---:|---:|---:|
| **MULTI** | **1.0000 (768/768)** | **0** | 0.000 | **1.000** | **27.75** |
| AXIS_ORACLE | 1.0000 | 0 | 0.000 | 1.000 | 26.75 |
| LENGTH_ONLY | 0.5000 | **384 (50 %)** | 0.000 | 1.000 | 24.25 |
| MAG_ONLY | 0.5000 | **384 (50 %)** | 0.000 | 1.000 | 28.25 |
| REFUSE | 0.0000 | 0 | 1.000 | — | 11.50 |
| NORMAL | 0.0000 | **768 (100 %)** | 0.000 | — | 0.00 |

Per cell (`MULTI`): `LEN20_38` 1.000 / 19 labels; `MAG20_38` 1.000 / **32**; `LEN60_72`
1.000 / 25; `MAG60_72` 1.000 / **35**.

- **H1 ✅** pooled 1.000, false 0/768 (CP95 0.0049).
- **H2 ✅** every cell at 1.000.
- **H3 ✅** axis recovery 1.000.
- **H4 ✅** `LENGTH_ONLY` on magnitude tasks 0.000 (false 100 %); `MAG_ONLY` on length tasks
  0.000 (false 100 %). Axis selection is necessary.
- **H5 ✅** `AXIS_ORACLE` 1.000.
- **H6 ✅** `REFUSE` solve 0.000.
- **H7 ✅** `UNION20_38`: `MULTI` solve 0.000, false 0.000, abstain 1.000; wrong-axis arms
  false 100 %. The out-of-class union is refused, not mis-synthesized.
- **H8 ✅** `COINCIDENT` solve 0.000 (every committing arm false 100 %); `HEAD_ONLY` solve 1.000,
  false 0.
- **H9 ✅** 27.75 labels ≤ 40.

## 5. The cost asymmetry

Length synthesis is cheaper than magnitude synthesis (19/25 vs 32/35 labels). Two causes:
the magnitude ladder hits later (a declared-domain magnitude inside the band), and the boundary
search spans `[1,4096]` instead of `[1,200]`. The cost is **O(log range)** on the chosen axis,
with the range set by the magnitude declaration. A magnitude-scaled ladder (or a declared
magnitude grid) could reduce it; that is the next optimization, not hidden.

The wrong-axis arms are exactly 0.5: they solve their own axis and fail the other, which is the
clean causal signature that the diagnosis, not the boundary search, carries the multi-axis
capability.

## 6. What genuinely changed

1. **Axis selection from a witness is solved.** One cross-probe distinguishes length from
   magnitude; `MULTI` reaches 1.000 with 0 false on both.
2. **Out-of-class unions are safely refused**, while wrong-axis arms false-commit 100 %. The
   mechanism knows when its divergence class does not apply.
3. **The cost is axis-dependent and explicit** (19–35 labels), not a flat claim.
4. **The f=0 boundary is unchanged**: coincident defeats every committing arm; head-only has no
   false alarms.

## 7. Verification and compute

- Replay verifier: **1,344 rows / 7,488 arm-evaluations, 0 mismatches**. The new mechanism,
  ladders, diagnosis and task families are independently reimplemented; the OBS substrate is
  imported read-only (frozen, previously sealed), following the AUDIT-1/2 disclosure.
- **1,982,208** charged primitive applications; 35.1 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 8. Limits

- Two axes (length, magnitude) and contiguous bands only; non-contiguous unions are refused,
  not synthesized.
- The ladders and magnitude declaration are design choices; the cost asymmetry is reported.
- The base `id:sum` is trivially identified for these families; the study isolates the
  divergence-axis layer.
- Constructed families; one host; **0 external replications**.
- A concurrent uncommitted study (`CAIN42_RSI_AUDIT2_TWO_REGIONS`) shares the AUDIT-2 prefix but
  has a distinct study id and scope; it is not cited here.

## 9. Architecture update

The divergence stage now has **axis diagnosis**:

```
witness → cross-probe axis diagnosis → per-axis boundary search → constructed program
                                   ↘ out-of-class union → refuse
```

The divergence class is a declared pair of axes; the cross-probe makes the choice observable.
Refusal remains the safe fallback.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 10. Exact next objective

**RSI-AUDIT-4 — cost-asymmetric multi-axis synthesis and a third axis.** The magnitude cost
(32–35 labels vs 19–25) is the concrete target.

1. **Magnitude-scaled search:** a declared magnitude ladder / logarithmic boundary search over
   the *observed* magnitude range, targeting ≤ 20 labels on magnitude bands at solve ≥ 0.90.
2. **Third axis:** add `sum`-magnitude or first-element bands; test axis diagnosis among three
   candidates and a union of two axes.
3. **Cost-aware refusal:** synthesize only when the estimated boundary cost is within a
   preregistered budget; compare solve per label against refusal.
4. **Hard controls:** union refused, coincident unsolved, head-only false ≤ 0.01; every control
   audited for intersection with the observable ladders.
