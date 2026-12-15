# RSI-AUDIT-2 — the audit witness is enough to construct the undeclared band; exact synthesis costs O(log range) labels, not two

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AUDIT-2-WITNESS-BAND-SYNTHESIS` · **Prereg SHA-256:** `465b7cfcddfc2666…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`AUDIT2_SOLVE_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 4,224 · Primitive applications: 1,039,488**

## 1. Why this study

AUDIT-1 converted undeclared-type silence into safe refusal: held-out band detection 0.807, false
commits 0.193, but **solve 0.000**. Refusal is not a solve. Its exact next objective was to use
the audit witness to extend the ontology. This study tests whether the witness is sufficient to
**construct** the divergent program, and what that costs in labels.

## 2. Mechanism

The OBS/BOUND truth is `sum(x) + 1` on a divergence set. For a contiguous length band:

1. identify the base `id:sum` from the visible data (trivial for these families, labels 0);
2. run a declared length-ladder audit (`8,16,…,128`) until a probe returns `sum+1`; the witness
   length `L*` is inside the band;
3. binary-search the lower boundary on `[1, L*]` and the upper on `[L*, 160]` using membership
   probes `[1]*L` (monotone on each side);
4. commit `sum(x) + 1 if lo ≤ len(x) ≤ hi else sum(x)` after checking every label.

Arms: `INFER` (this mechanism), `INFER2` (the proposed ≤2-label repair: two probes, assume a
width-3 band around `L*`), `REFUSE` (stop at the witness), `ORACLE` (true band), `EXT16` (16 extra
probes, no inference), `NORMAL` (commit the base). Boundaries: `COINCIDENT` (f=0) and
`HEAD_ONLY`.

## 3. Design — frozen before test seeds

12 fresh drand seeds × 16 tasks. Two held-out bands: `len 20–38` and `len 60–72` (both absent
from the declared OBS bands 40–56/80–96/110–124). 384 band tasks, 192 coincident, 192 head-only.
Primary: `INFER` solve ≥ 0.95, false ≤ 0.05; each band ≥ 0.90; `ORACLE` ≥ 0.95; `REFUSE` solve
≤ 0.05; `COINCIDENT` solve ≤ 0.05; `HEAD_ONLY` false ≤ 0.01. The ≤2-label repair is an explicit
negative sub-hypothesis (H3).

## 4. Results

| arm | solve | false | abstain | labels | band ops |
|---|---:|---:|---:|---:|---:|
| **INFER** | **1.0000 (384/384)** | **0** | 0.000 | **17.0** | 34 |
| INFER2 | 0.0000 | **384 (100 %)** | 0.000 | 6.5 | 13 |
| REFUSE | 0.0000 | 0 | 1.000 | 4.5 | 9 |
| ORACLE | 1.0000 | 0 | 0.000 | 0.0 | 0 |
| EXT16 | 0.0000 | 0 | 1.000 | 20.5 | 41 |
| NORMAL | 0.0000 | **384 (100 %)** | 0.000 | 0.0 | 0 |

Per band (`INFER`): `BAND20_38` solve 1.000, false 0, **15 labels**; `BAND60_72` solve 1.000,
false 0, **19 labels**.

- **H1 ✅** pooled solve 1.000, false 0/384 (CP95 0.00774).
- **H2 ✅** both bands at 1.000.
- **H3 ✅** `INFER2` solve 0.000: **the proposed ≤2-label repair fails** and false-commits 100 %.
- **H4 ✅** `REFUSE` solve 0.000; refusal alone does not solve.
- **H5 ✅** `ORACLE` 1.000.
- **H6 ✅** `COINCIDENT` solve 0.000; every committing arm false 1.000. The f=0 boundary holds.
- **H7 ✅** `HEAD_ONLY` solve 1.000, false 0.000. No false alarms.
- **H8 ✅** 17 labels ≤ 24.

## 5. The cost finding

Exact band synthesis needs two boundary searches: **Ω(log range)** probes, measured at 15 labels
for the 19-wide band and 19 labels for the 13-wide band (including 3–6 audit probes). The
≤2-label target is not achievable for exact hidden correctness: with two probes the band is
assumed, not identified, and `INFER2` false-commits every task. The honest trade is:

```
refusal:   0.0 solve, 0 false, 4.5 labels
synthesis: 1.0 solve, 0 false, 17.0 labels
```

The witness converts refusal into solve, at a label cost proportional to the log of the search
range. A width prior or a declared band family could reduce the cost; without one, the bound is
information-theoretic.

## 6. What genuinely changed

1. **The audit witness is sufficient for a contiguous band.** A safe-refusal mechanism became a
   solver for the undeclared type: 0.000 → 1.000 solve, 0 false, on two held-out bands.
2. **The ≤2-label objective was falsified, not relaxed.** `INFER2` is a preregistered negative
   result: assumed bands are not identified bands.
3. **The cost is explicit.** 4.5 labels refuse; 17 labels solve. The next design question is
   cost-aware synthesis, not another fixed probe count.
4. **The boundary is preserved.** Coincident (f=0) still defeats every committing arm; the
   head-only control has no false alarms.

## 7. Verification and compute

- Replay verifier: 768 rows / 4,224 arm-evaluations, **0 mismatches**. The new band mechanism is
  independently reimplemented; the OBS task framework is imported read-only as the frozen,
  already-sealed substrate (same disclosure as AUDIT-1's verifier). This is internal replay, not
  external replication.
- **1,039,488** charged primitive applications; 17.6 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 8. Limits

- Length bands only; magnitude bands, unions of intervals and non-contiguous types are untested.
- The audit ladder is declared; a different ladder changes the witness cost (not the boundary
  search bound).
- Constructed families; one program class (`id:sum`); one host; **0 external replications**.
- The base is trivially identified for these tasks; the study isolates the band-construction
  layer, not base identification.
- The coincident control still false-commits; no observable method can solve it.
- Replay determinism and cryptographic sealing are not scientific truth.

## 9. Architecture update

The audit/refusal stage now has a **constructive continuation**:

```
audit witness → boundary search over a declared divergence class → constructed program
```

Refusal remains the safe fallback when the class is not identifiable within budget. The
architecture must expose the divergence class (here: contiguous length interval) as a declared
assumption; the cost of construction is O(log range), not O(1).

No AGI / RSI / Level-E change. The public status line is unchanged.

## 10. Exact next objective

**RSI-AUDIT-3 — cost-aware divergence synthesis and multi-axis classes.** The measured trade
(4.5 labels refuse vs 17 solve) makes the next question a decision problem, not a probe count.

1. **Axis selection:** after a witness, decide whether the divergence class is length, magnitude,
   or a union, and synthesize the right one; include a family where the witness is ambiguous.
2. **Multiple intervals:** test a two-band divergence with a declared max-component prior; measure
   the extra boundary cost and whether it stays within a preregistered budget.
3. **Cost-aware policy:** synthesize only when the expected solve gain justifies the labels,
   compared with refusal at a matched label budget; primary endpoint solve per label on a mixed
   family, with the coincident and head-only controls.
4. If the axis cannot be identified from the witness, the honest conclusion is that the
   divergence class is a declared assumption and the architecture must expose it, not claim
   autonomous open-ended ontology extension.
