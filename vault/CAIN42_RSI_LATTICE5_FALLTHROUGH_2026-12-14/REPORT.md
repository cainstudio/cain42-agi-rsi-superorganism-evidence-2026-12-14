# RSI-LATTICE-5 — the fallthrough repair recovers certified coverage without unlocking f = 0

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LATTICE-5-FALLTHROUGH` · **Prereg SHA-256:** `4012bfc8a5f25b84…`
(RFC-3161 frozen before the test seeds)
**Verdict:** **`FALLTHROUGH_REPAIR_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 12,288 · Primitive applications: 3,645,436**

## 1. Why this study

LATTICE-4 was `NOT_SUPPORTED`: a spacing-`s` sweep certifies every band of width `≥ s−1`, but the
tier returns immediately when the cover detects, and the cover detects interior bands without ever
identifying them (102/102 abstentions at ~2 labels). Certified cells were therefore capped at
`1 − P(cover detects)`. Its exploratory diagnostic (frozen seeds) suggested that *falling
through* on detection-without-identification recovers certified cells to 1.000, and that a
declared audit certificate restores the f = 0 boundary. This study confirms both on fresh seeds.

## 2. Mechanism (one control-flow change, one scoring change)

```
before:  if cover.detected:            return cover_result        # abstains; declaration unused
after:   if cover.detected and cover.identified: return cover_result
         else: fall through into REORDER + sweep(s)               # all labels charged
```

Coverage is still the pigeonhole class: spacing `s` covers **every** band with `w ≥ s−1`, and the
early stop keeps the cost conditional on the witness.

**Audit certificate (52 inputs, declared before any test seed, never shown to the controller):**
lengths `1…256` and magnitudes `1…2050` (both signs), including in-domain ladder points and
extreme tails. A program is correct only if it matches the truth on the 12 hidden inputs **and**
on all 52 audit inputs. This makes hidden-sample overfitting visible: no interval band can satisfy
the COINCIDENT audit (it would have to contain 4, 7, 1030 and 2050 while excluding
1, 2, 3, 5, 9, 17, …, 513 and 1025).

## 3. Design

- 12 fresh drand seeds × 2 axes × 4 widths × 8 tasks = **768 band tasks**, plus 96 HEAD and 96
  COINCIDENT controls.
- Arms: `EXIT`/`FALL`/`OFF` × `ESC{4,8,16}` (9), `FALL_CURRENT` (fallthrough, no sweep),
  `RAND8` (compute-matched random decoration, FALL), `ORACLE`, `NORMAL`, `ABSTAIN_ALL`.
- Sweep sizes: `s=4` 22 len + 257 mag; `s=8` 6 + 128; `s=16` 0 + 64.
- Dev calibration (4 declared seeds) passed H1–H6 before freezing; thresholds come from the
  covering theorem and the study spec, not from test tuning.

## 4. Result — certified cells 1.000, boundary intact

| cell | EXIT8 | FALL8 | OFF8 | FALL_CURRENT |
|---|---|---|---|---|
| len w1 | .198 / .781 | .219 / .781 | .219 / .781 | .125 / .875 |
| len w3 | .448 / .490 | .500 / .500 | .500 / .500 | .344 / .656 |
| len w8 | .729 / 0 | **1.000 / 0** | **1.000 / 0** | .615 / .385 |
| len w20 | .469 / 0 | **1.000 / 0** | **1.000 / 0** | **1.000 / 0** |
| mag w1 | .229 / .740 | .260 / .740 | .260 / .740 | .021 / .979 |
| mag w3 | .427 / .562 | .438 / .562 | .438 / .562 | .031 / .969 |
| mag w8 | .979 / 0 | **1.000 / 0** | **1.000 / 0** | .062 / .938 |
| mag w20 | .927 / 0 | **1.000 / 0** | **1.000 / 0** | .115 / .885 |

(solve / false under the hidden + 52-input audit certificate.)

- **H1 ✅** every certified cell (`w ≥ s−1`, `s ∈ {4,8,16}`, both axes; 12 cell-arm combinations)
  has FALL solve **1.000**, false **0.000**. Pooled certified solve: EXIT4 0.839, EXIT8 0.776,
  EXIT16 0.698 → **FALL4/8/16 = 1.000**.
- **H2 ✅** uncertified point bands remain false: mean FALL8 **0.760**, FALL16 **0.849** at width 1.
- **H3 ✅** f = 0 is not unlocked: COINCIDENT false **1.000**, overfit **1.000** for FALL8, FALL16,
  OFF8 and OFF16 (37–46 labels). The audit certificate does its job.
- **H4 ✅** HEAD: EXIT8 and FALL8 solve **1.000**, false 0, 159 labels (the observability floor).
- **H5 ✅** `FALL_s − OFF_s` solve = **0.000** on all certified cells: fallthrough is free relative
  to dropping the cover (label overhead 2–4; e.g. len w8 32.0 vs 29.2).
- **H6 ✅** ORACLE 1.000, NORMAL false 1.000, ABSTAIN_ALL 0/0 on every cell.

## 5. Causal decomposition

1. **Fallthrough is the repair.** The cover detects 98/768 bands and identifies **0**; under EXIT
   those 98 are lost. FALL turns them into solved tasks.
2. **The sweep is still necessary, axis-dependently.** `FALL_CURRENT` (no sweep) solves `len w20`
   1.000 — the 21-probe lattice already covers width-21 length bands — but `mag w20` only 0.115,
   `len w8` 0.615, `mag w8` 0.062. The sweep supplies what the lattice lacks on magnitude.
3. **Spacing is causal, not compute.** `RAND8` (same probe count, uniform random) is 0.250 (len)
   and 0.260 (mag) below FALL8 on width-8 cells.
4. **The certificate, not the declaration, governs f = 0.** With hidden-only scoring the same
   sweeps "solved" the coincident; under the audit set they cannot. Boundary movement is a
   property of the evidence, not only of the probe set.

## 6. What genuinely changed

- The deployed tier now **separates detection from identification**: a detected-but-unresolved
  cover no longer suppresses the declaration.
- The declaration carries a **certified coverage class with a price**: `w ≥ s−1` for
  `s`-spacing, bought conditionally (6 + 128 probes for width ≥ 7).
- Correctness is certified **out of sample** (52 declared inputs), so “solve” now means
  truth-matching, not hidden-sample matching.
- Quantified frontier: coverage certainty for width ≥ 7 costs 159 labels on silent tasks;
  point-band certainty costs ≈569 extra probes and is not certified by `s ∈ {4,8,16}`.

## 7. Verification, sealing, compute

- Independent replay: **960 rows / 12,288 arm-evaluations, 0 mismatches**; band sampling,
  EXIT/FALL/OFF flow, audit scoring, random decoration, synthesis, every aggregate and all six
  verdicts recomputed. Sealed modules imported read-only.
- **3,645,436** charged primitive applications; 57.4 s; **0 model calls**; 0 external API calls.
- **External replications: 0.** Internal integrity ≠ truth.

## 8. Limits

- The certificate is one-sided: `w ≥ s−1` is guaranteed; `w < s−1` is probabilistic (width-1
  FALL8 still solves 0.219–0.260 by luck).
- Cost is the observability floor: silence is not discriminable, so no-error tasks pay the sweep
  (159 labels for `ESC8`).
- Interval bands only (`a ≥ 2`); tails, unions and non-interval divergence sets are out of scope.
- Constructed OBS families; one host; **0 external replications**.

## 9. Architecture update

```
cover.DETECTED and cover.IDENTIFIED  ->  commit
cover.DETECTED and not IDENTIFIED    ->  escalate (declaration + sweep), do not return
silent                               ->  escalate; commit only after the certified depth
score                                ->  hidden AND declared audit set
f = 0                                ->  unsolvable under the audit certificate
```

No AGI / RSI / Level-E change. The public status line is unchanged.

## 10. Exact next objective

**RSI-LATTICE-6 — cost-aware sweep depth under a declared band prior.**

The repair works but is expensive on the common silent path. The next question is capability *per
label*: choose the sweep depth from a declared prior over widths to minimise expected labels
subject to a false-commit budget.

1. Declare a prior over `(axis, width, position)` and a loss `λ·false + labels`.
2. Arms: fixed `s ∈ {2,4,8,16}`, a two-stage escalation (`32 → 16 → 8`), and a cost-aware policy
   that stops when the marginal false reduction no longer pays for the probe.
3. Primary: at false ≤ 0.05, the cost-aware policy's expected labels ≤ 0.80× the best fixed `s`;
   certified-cell solve unchanged; COINCIDENT still false 1.000 / overfit ≥ 0.90.
4. Pair every policy with its own audit certificate and keep HEAD, ORACLE, NORMAL, ABSTAIN
   controls.
