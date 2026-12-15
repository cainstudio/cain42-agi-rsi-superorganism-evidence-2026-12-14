# RSI-BOUND-5 addendum — the 22.2 % tail abstention is a magnitude-ladder coverage gap

**POST-HOC / EXPLORATORY — not part of the sealed BOUND-5 package and not a confirmatory result.**
**Status (unchanged): AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Diagnosis from the sealed BOUND-5 rows

The sealed BOUND-5 result reported declared tails at **solve 0.778, false 0, abstain 0.222**.
Re-reading the raw rows (no new seeds) localizes the abstention exactly:

- 384 / 1,728 tail tasks abstain.
- All 384 are `TAIL_MAG_513` (192) and `TAIL_MAG_1025` (192).
- Their `SYNTH` status is **`no_witness`** in every case; DETECT_SYNTH falls back to the cover,
  which detects but abstains.
- All length tails and the smaller magnitude tails (`MAG_9`, `MAG_65`) solve **1.000, false 0**.

## Cause

The AUDIT-3 magnitude ladder is

```
LADDER_V = (1, 2, 3, 5, 9, 17, 33, 65, 129)
```

while the declared OBS domain contains magnitudes up to **2049**. The ladder never probes
`513` or `1025`, so the audit cannot produce a witness for those tails. This is a **coverage
gap in the declared ladder**, not an axis-diagnosis or synthesis failure.

## Unsealed dev pilot (design evidence only)

Two dev seeds × 16 tasks per cell, with
`LADDER_V = (..., 129, 257, 513, 1025, 2049)`:

| family | solve | false | abstain | labels |
|---|---:|---:|---:|---:|
| `BAND_MAG_513_1025` | **1.0000** | 0 | 0 | 47.0 |
| `BAND_MAG_1025_2049` | **1.0000** | 0 | 0 | 49.0 |

This is a pilot, not evidence: it uses dev seeds and does not test the full family set. It shows
the diagnosis is actionable; it does **not** establish the fix.

## Cost trade

The longer ladder raises label cost from ~31 to **47–49** on the large-magnitude cells, above the
BOUND-5 H6 bound of 40. A BOUND-6 preregistration must either accept ≤50 labels for those cells
or use a **witness-scaled** ladder (the concurrent AUDIT-4 direction) to keep the cost down.

## Exact next objective

**RSI-BOUND-6 — magnitude-ladder closure and cost-aware scaling.**

1. Extend `LADDER_V` to the declared domain maximum (or scale it from the observed support).
2. Re-run the BOUND-5 tier on fresh seeds; primary: **pooled declared solve ≥ 0.90**, false
   ≤ 0.01; large-magnitude tails solve ≥ 0.90; held-out bands and head boundaries unchanged.
3. Add a cost endpoint: labels ≤ 50 for the large-magnitude cells, or a scaled ladder with
   labels ≤ 40 at unchanged solve.
4. Keep the union refusal, head false ≤0.01, and the f=0 coincident boundary.

## Bounds

This addendum is a post-hoc reanalysis of already-sealed rows plus an unsealed dev pilot. It is
not an external replication and must not be cited as a confirmatory result.
