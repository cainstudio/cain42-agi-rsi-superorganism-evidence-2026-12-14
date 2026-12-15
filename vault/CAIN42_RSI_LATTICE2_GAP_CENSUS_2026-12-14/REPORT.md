# RSI-LATTICE-2 — the declaration's blind spots are the interior lattice gaps: 14 of 16 are silent false commits

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LATTICE-2-GAP-CENSUS` · **Attempt 2** · **Prereg SHA-256:** `a9e4faa1e547911c…`
(RFC-3161 frozen before the attempt-2 seeds)
**Verdict:** **`GAP_CENSUS_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 7,776 · Primitive applications: 1,293,120**

## 1. Why this study

LATTICE-1 tested two bands and separated cover-detectable from cover-silent. The missing piece
was a **census**: of the interior gaps of the declared audit lattice, how many are silent false
commits, and what does a blanket gap declaration cost? Attempt 1 is invalid and preserved (see §5).

## 2. Design

One band **strictly interior** to each gap between consecutive audit values:

- magnitude: `[10,16]`, `[21,29]`, `[41,57]`, `[73,121]`, `[137,249]`, `[265,505]`, `[521,1017]`;
- length: `[9,15]`, `[17,23]`, `[25,31]`, `[34,46]`, `[52,60]`, `[68,76]`, `[84,92]`,
  `[100,108]`, `[116,124]`;
- aligned controls `MAG20_38`, `MAG60_72`, `LEN20_38`.

Arms: `DECL` (standard cover + ladder), `DENSE_ALL` (one declared probe per gap center, fixed
before test), `ORACLE`, `NORMAL`; paired `COINCIDENT_EXT` over the extended observable set.
12 fresh seeds × 8 tasks/band; 2,016 tasks.

## 3. Results — 14 silent, 2 cover-detectable

| class | count | DECL | DENSE_ALL |
|---|---:|---|---|
| **cover-silent** | **14** | solve 0.000, **false 1.000**, 25 labels | **solve 1.000, false 0**, 13–35 labels |
| cover-detectable | 2 (`MAG` 73–121, `LEN` 34–46) | detect 1.000, false 0, **solve 0**, 2 labels | same (cover path) |
| aligned controls | 3 | solve 1.000 | solve 1.000 (+~2 labels) |

- **H1 ✅** 14 ≥ 3 silent gaps; DECL false 1.000 on each.
- **H2 ✅** DENSE_ALL solves every silent gap at 1.000/0; label cost is the probe's order
  position (13–35).
- **H3 ✅** the two cover-detectable gaps are detected but **not solved** (detection ≠ solve;
  BOUND-5's gap).
- **H4 ✅** aligned controls unchanged.
- **H5 ✅** coincident: DECL false 1.000; `COINCIDENT_EXT` DENSE_ALL false 1.000. The f=0
  boundary moves with the declaration, it is not closed.
- **H6 ✅** head correct; DENSE_ALL costs +16 labels (41 vs 25).
- **H7 ✅** ORACLE 1.000 on every band.

## 4. What genuinely changed

1. **The blind spot is quantified:** 14 of the 16 interior gap geometries are silent false
   commits under the current declaration; only 2 are cover-detectable.
2. **The repair is a blanket declaration:** 16 gap probes solve all silent gaps, but the cost is
   one probe per gap and up to 35 labels on the band — the current `DENSE_ALL` is the m=16
   endpoint of a coverage/cost frontier, not an efficient design.
3. **Order position is the cost:** the same declaration yields 13–35 labels depending on where
   the band's probe sits in the order; a coverage-aware order can reduce this.
4. **The boundary is declaration-relative:** the extended coincident still false-commits 100%.

## 5. Attempt 1 — INVALID, preserved

Attempt 1's gap bands were `center ± 4`; for narrow intervals this overlapped the lattice
endpoints (`MAG_GAP_13` = [9,17] contains 9 and 17; `LEN_GAP_12/20/28` = [8,16], [16,24],
[24,32]). Those bands were ladder-covered and solved 1.000, but the frozen "cover-detectable"
class required solve ≤0.05, so H3 failed for a construction reason. The attempt is preserved in
`ATTEMPT1_INVALID/` and not cited; attempt 2 uses strictly interior bands and fresh seeds.

## 6. Verification and compute

- Replay verifier: **2,016 rows / 7,776 arm-evaluations, 0 mismatches**. Gap bands, blanket
  declaration and extended coincident reimplemented; sealed tier/cover/search components imported
  read-only.
- **1,293,120** charged primitive applications; 37.3 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 7. Limits

- Gap geometries are defined by the audit lattice; a wider band spanning multiple values may be
  covered, and a narrower band inside a gap is still silent. Width is a parameter.
- `DENSE_ALL` is one probe per gap, not a cost-optimal covering; the m < 16 frontier is untested.
- The two cover-detectable gaps depend on the cover probe geometry; a different cover would move
  the classification.
- Constructed OBS families; one host; **0 external replications**.
- Detection-to-solve is not addressed (BOUND-5).

## 8. Architecture update

The declaration now has an explicit **coverage census**:

```
interior gap -> cover-detectable -> detect/abstain
             -> cover-silent     -> silent false commit
             -> declared probe   -> solve (cost = order position)
```

The blind-spot count (14/16) and the blanket-repair cost are measured, not assumed.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-LATTICE-3 — coverage-optimal declaration under a band-width distribution.** The m=16
blanket is the expensive endpoint; the next study chooses `m` declared probes to cover a
distribution of band positions and widths.

1. Sample bands from a declared joint distribution over axis, lattice-relative position, and
   width (including widths that span multiple values).
2. Design orders/declarations by greedy max-coverage and geometric spacing; measure silent-gap
   false vs `m` and the label cost.
3. Primary: silent-gap false ≤0.05 at the smallest `m` covering ≥0.95 of the distribution, with
   aligned solve unchanged; compare with the current ladder and an oracle probe set.
4. Pair each declaration with its own `COINCIDENT_EXT`; keep head/union controls and report the
   boundary movement.
