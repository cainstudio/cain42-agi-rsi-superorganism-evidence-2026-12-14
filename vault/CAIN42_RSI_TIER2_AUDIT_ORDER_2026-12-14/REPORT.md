# RSI-TIER-2 — audit order cuts both band and no-error cost; the ≤6-label target is impossible for four cells

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-TIER-2-AUDIT-ORDER` · **Prereg SHA-256:** `0892f86fc837f2fc…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`AUDIT_ORDER_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 9,216 · Primitive applications: 3,043,584**

## 1. Why this study

TIER-1's scaled tier reached 1.000 solve on held-out bands but paid **25 labels on
head/coincident** (no witness). POL-1 proved label-free gating is impossible: all families share
the same observable data. The only lever left is the **audit order** and an early stop: probe the
inputs most likely to witness the declared band classes first, and if none appears within `k`,
commit the base.

## 2. Mechanism — `cain/meta_evo_v10/tiered_gate.py`

Cover first (4 labels). On cover silence, probe the first `k` inputs of a declared order; on a
witness, cross-probe axis diagnosis + scaled boundary search; if no witness within `k`, commit
the base. Orders compared:

- `REORDER`: the four cell witnesses first (`33, 24, 65, 64`), then the rest;
- `LEN_FIRST`, `MAG_FIRST`: axis-priority controls;
- `FULL`: the current scaled tier (full ladder).

Arms: `FULL`, `R2`, `R4`, `R6`, `LF4`, `MF4`.

## 3. Design — frozen before test seeds

12 fresh seeds × 16 tasks × 8 families (4 held-out axis cells, one declared nonempty spot check,
union, coincident, head) = 1,536 tasks. Primary: `R4` AXIS solve ≥ 0.95, false ≤ 0.05;
head/coincident labels ≤ 10; `R4` labels below `FULL`; axis-priority controls fail the other axis;
union refused; `R2` (the ≤6-label target) fails for four cells.

## 4. Results

| arm | AXIS solve | AXIS false | AXIS labels | head/coin labels |
|---|---:|---:|---:|---:|
| `FULL` | 1.000 | 0 | 28.5 | **25** |
| `R2` | **0.500** | **50 %** | 12.0 | **6** |
| **`R4`** | **1.000** | **0** | **19.5** | **8** |
| `R6` | 1.000 | 0 | 19.5 | 10 |
| `LF4` | 0.250 | 75 % | 11.25 | 8 |
| `MF4` | 0.000 | 100 % | 8.0 | 8 |

Per cell (`FULL` → `R4` labels): `LEN20_38` 23→20; `MAG20_38` 29→16; `LEN60_72` 29→22;
`MAG60_72` 33→20. `R2` solves only the first two cells (`LEN20_38`, `MAG20_38`) and
false-commits the other two at 6 labels.

- **H1 ✅** `R4` AXIS 1.000, false 0/768 (CP95 0.0049).
- **H2 ✅** head solve 1.000 / false 0; coincident false 1.000; no-error labels **8 ≤ 10**.
- **H3 ✅** `R2` AXIS solve **0.500 ≤ 0.60**: the **≤6-label target fails** for a four-cell set.
- **H4 ✅** `R4` AXIS paired mean reduction **9.0 labels**, strictly lower on **100 %** of 768
  tasks.
- **H5 ✅** `LF4` on magnitude cells 0.000 (false 100 %); `MF4` on length cells 0.000 (false
  100 %). The order must cover both axes.
- **H6 ✅** union refused (solve 0, false 0) at 6 labels (`R4`) vs 10 (`FULL`).
- **H7 ✅** declared spot check detect 1.000 at 2 labels for both `FULL` and `R4` (cover path).

## 5. The frontier, stated

With a 4-label cover, the no-error cost is `4 + k`; covering four distinct band cells requires at
least four distinct probes, so **`4 + 4 = 8` is the floor** for this cell set. The ≤6 target is
information-theoretically impossible here, and `R2` demonstrates it: it saves 19 labels on
no-error tasks but loses half the bands. `R4` **dominates** `FULL` on both costs: fewer labels on
the bands (19.5 vs 28.5) and on no-error (8 vs 25) at the same solve.

**Honest caveat:** the `REORDER` list is tailored to the four declared cell witness values. This
establishes the cost frontier for a *declared* cell set, not a universal order over an unknown
cell distribution.

## 6. Verification and compute

- Replay verifier: **1,536 rows / 9,216 arm-evaluations, 0 mismatches**. The gate, orders and
  families are reimplemented; the sealed components (cover DP, scaled search) are imported
  read-only.
- **3,043,584** charged primitive applications; 104.6 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 7. Limits

- Constructed OBS families; four axis cells; one host; **0 external replications**.
- The reorder is tailored to the declared cell values; universal-order generalization is untested.
- The ≤6 target is impossible for this four-cell set; a smaller cell set or a different cover
  cost could move the floor.
- Declared families are detected, not solved (2 labels, as BOUND-4/5); this study does not change
  that.
- The f=0 coincidence boundary is unchanged.

## 8. Architecture update

The tier's audit is now a **declared order with an early stop**:

```
cover (4) -> first k declared probes -> witness? -> diagnose + scaled search
                                     -> silent?  -> commit base
```

The no-error cost is `4 + k`, and the band coverage is the set of cells whose witnesses lie in
the first `k`. The Pareto point is explicit and selectable.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-TIER-3 — universal audit order over an undeclared cell distribution.** The tailored order
is a design choice; the open question is generalization.

1. Draw held-out bands from a **declared distribution** (e.g., random intervals over the declared
   ranges) not known when the order is fixed.
2. Compare the tailored `REORDER` with coverage-optimal orders (geometric grid, max-min spacing)
   and an oracle order; primary solve ≥ 0.90 on the distribution at no-error ≤ 10, with the
   tailored order's advantage measured honestly.
3. Keep union refusal, coincident false, head correct, and audit every control for overlap with
   the order.
