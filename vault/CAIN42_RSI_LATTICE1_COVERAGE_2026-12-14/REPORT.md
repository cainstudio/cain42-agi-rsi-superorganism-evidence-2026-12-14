# RSI-LATTICE-1 — the declared probe grid is the capability boundary: a cover-silent band is a silent false commit, and declaring it closes the gap

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LATTICE-1-DECLARATION-COVERAGE` · **Prereg SHA-256:** `4eaf98b6c9029699…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`LATTICE_EXTENSION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 4,800 · Primitive applications: 853,248**

## 1. Why this study

BOUND-6 closed specific magnitude-ladder gaps; AUDIT-4/TIER-2 varied order and budget. The
remaining question is **declaration coverage**: a divergence band with no declared cover or audit
probe in it cannot be witnessed by any domain-safe policy. This study measures two distinct
cases and the repair:

- `MAG100_120`: a **cover-detectable** band (a declared probe lands in it);
- `MAG140_160`: a **cover-silent** band (no cover or audit probe lands in it).

## 2. Mechanism

- `DECL`: the standard cover + ladder (no probe in 140–160).
- `DENSE`: the same mechanism with two extra declared probes (`110`, `150`).
- `ORACLE`: the true band (information upper bound).
- `COINCIDENT_EXT`: the f=0 control defined over the **extended** observable set, so the
  boundary moves with the declaration instead of leaking.

## 3. Design — frozen before test seeds

12 fresh seeds × 16 tasks × 7 groups (five bands, paired coincident, head). Primary: DECL on
`MAG140_160` false-commits (solve ≤ 0.05, false ≥ 0.90) and DENSE solves it (solve ≥ 0.90,
false ≤ 0.05); aligned bands unchanged; coincident boundary preserved under extension.

## 4. Results

| band | DECL solve / false / labels | DENSE solve / false / labels | ORACLE |
|---|---:|---:|---:|
| `MAG20_38` | 1.000 / 0 / 16 | 1.000 / 0 / 18 | 1.000 |
| `MAG60_72` | 1.000 / 0 / 20 | 1.000 / 0 / 22 | 1.000 |
| `MAG100_120` | **0.000 / 0.000** / 2 (detect 1.000) | **0.000 / 0.000** / 2 (detect 1.000) | 1.000 |
| `MAG140_160` | **0.000 / 1.000** / 25 | **1.000 / 0.000** / 21 | 1.000 |
| `LEN20_38` | 1.000 / 0 / 20 | 1.000 / 0 / 22 | 1.000 |

- **H1 ✅** `MAG140_160` DECL solve 0.000, false 1.000: the cover-silent band is a **silent false
  commit**.
- **H2 ✅** DENSE solve 1.000, false 0.000 at 21 labels: declaring `150` closes it.
- **H3 ✅** `MAG100_120` is **cover-detectable**: both arms detect 1.000, false 0, solve 0 at 2
  labels. **Detection is not solve** — this is the BOUND-5 detection-to-solve gap, not a
  coverage gap.
- **H4 ✅** aligned bands unchanged (DENSE +2 labels from the two extra probes).
- **H5 ✅** coincident: DECL false 1.000; COINCIDENT_EXT DENSE false 1.000. **The f=0 boundary
  moves with the declaration**; it is not closed.
- **H6 ✅** head correct (DENSE +2 labels).
- **H7 ✅** ORACLE 1.000 on every band.

## 5. What genuinely changed

1. **Two distinct covert-band mechanisms are separated:** cover-**detectable** (detected, then
   abstained) and cover-**silent** (silently false-committed). Only the second is a coverage gap.
2. **A silent gap is closed by a declaration, not a mechanism.** Adding `150` turns 0.000/1.000
   into 1.000/0.000 at 21 labels; the cost of the extra probes is +2 labels on every task.
3. **The information boundary moves with the declaration.** `COINCIDENT_EXT` false-commits 100 %
   under the extended set; the f=0 boundary is declaration-relative, not absolute.
4. **The cover itself is part of the observation grid.** `MAG100_120` is detected because a
   cover probe lands in it; a band's fate depends on cover + audit coverage, not the audit alone.

## 6. Verification and compute

- Replay verifier: **1,344 rows / 4,800 arm-evaluations, 0 mismatches**. The extended declaration,
  paired coincident and band families are reimplemented; the sealed tier/cover/search components
  are imported read-only.
- **853,248** charged primitive applications; 28.6 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 7. Limits

- Two gap geometries; `100–120` and `140–160` are single examples. Other bands may be detectable
  or silent depending on the cover probes.
- The DENSE values `110`, `150` were chosen for these gaps; a broader distribution needs a
  coverage design.
- `COINCIDENT_EXT` is constructed over the extended set; its false-commit is the correct
  declaration-relative boundary, not a failure of the mechanism.
- Constructed OBS families; one host; **0 external replications**.
- Detection-to-solve on cover-detectable bands is not addressed here (BOUND-5).

## 8. Architecture update

The synthesis object now distinguishes:

```
declared-detectable band  -> cover detects -> detect/abstain (2 labels)
cover-silent band         -> no declared probe in band -> silent false commit
declared probe in band    -> witness synthesis -> solve (21 labels)
```

The declared probe set is an explicit capability parameter, and the f=0 boundary is relative to
it.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-LATTICE-2 — coverage-aware declaration design.** The current ladder covers some bands and
not others; the next design question is how many declared probes are needed to cover a **band
distribution**.

1. Draw bands from a declared distribution (axis, lattice-relative position, width), including
   between-lattice gaps.
2. Choose `m` declared probes by coverage optimization (e.g. greedy max-coverage, geometric
   spacing) and measure the **silent-gap false rate vs m** and the label cost.
3. Compare with the current ladder and an oracle probe set; primary silent-gap false ≤ 0.05 at
   the smallest `m` that covers ≥ 0.95 of the distribution, with aligned-band solve unchanged.
4. Pair each declaration with its own `COINCIDENT_EXT`; report the boundary movement and keep
   head/union controls.
