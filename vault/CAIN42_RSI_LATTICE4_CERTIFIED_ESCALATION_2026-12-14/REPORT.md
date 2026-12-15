# RSI-LATTICE-4 — certified escalation fails on the deployed tier because detection suppresses escalation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LATTICE-4-CERTIFIED-ESCALATION` · **Prereg SHA-256:** `0cabe57b73c4d40c…`
(RFC-3161 frozen before the test seeds)
**Verdict:** **`NOT_SUPPORTED`** — H1 ❌ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ❌
**External replications: 0 · Model calls: 0 · Arm-evaluations: 10,560 · Primitive applications: 3,587,590**

## 1. Why this study

LATTICE-3 established that sparse declarations do not scale: coverage ≈ `1 − (1 − w/R)^m`, so
0.95 coverage of width-20 magnitude bands needs ≈150 probes. The proposed repair was
"coverage-aware refusal". That is not implementable from observables: a silent audit is
indistinguishable from a no-error task (POL-1), so refusing on silence refuses every no-error
task too.

The alternative tested here is **certified escalation**. A uniform probe sweep of spacing `s`
on an axis has a covering-theorem guarantee: any interval of `s` consecutive integers contains a
multiple of `s`; a band with width `w = b − a` spans `w+1` integers; therefore

> **every band with `w ≥ s − 1` contains a sweep probe.**

The declaration `REORDER + sweep(s)` therefore carries a *precomputable* coverage class, and
because the tier stops at the first witness, the cost is conditional: covered bands pay only up
to their witness; silent tasks pay the full depth. That is the honest price of certainty.

The lattice is asymmetric: length probes are already ≈spacing 8 (`40` and `56` are the only
missing multiples of 8), magnitude probes are ratio-2. So the sweep cost is dominated by
magnitude: 6 length probes complete the length grid; **128 magnitude probes** buy width ≥ 7.

## 2. Design

- Bands: axis ∈ {`len` (1–128), `mag` (1–1030)} × width ∈ {1, 3, 8, 20}; `a ≥ 2` (removes the
  len-1/mag-1 axis ambiguity); `a` uniform, `b = a + w`.
- 12 fresh drand seeds × 2 axes × 4 widths × 8 tasks = **768 band tasks**, plus 96 HEAD and 96
  COINCIDENT controls.
- Arms: `CURRENT` (21-probe lattice), `ESC2/4/8/16` (`REORDER + sweep(s)`), `RAND8`
  (compute-matched uniform-random probes, same 6+128 counts), `ESC8_CAP` (prior `2·V*+2`
  synthesis cap), `REFUSE` (abstain on silence), `ESC8_ABSTAIN`, `ABSTAIN_ALL`, `ORACLE`,
  `NORMAL`.
- Sweep sizes: `s=2` 54+514, `s=4` 22+257, `s=8` 6+128, `s=16` 0+64.

## 3. Confirmatory result — `NOT_SUPPORTED`

| cell | CURRENT | ESC2 | ESC4 | ESC8 | ESC16 | RAND8 |
|---|---|---|---|---|---|---|
| len w1 | .094 / .833 | **.927 / 0** | .406 / .521 | .198 / .729 | .094 / .833 | .198 / .729 |
| len w3 | .198 / .719 | **.917 / 0** | **.917 / 0** | .354 / .563 | .198 / .719 | .292 / .625 |
| len w8 | .479 / .271 | .750 / 0 | .750 / 0 | .750 / 0 | .479 / .271 | .563 / .188 |
| len w20 | .406 / 0 | .406 / 0 | .406 / 0 | .406 / 0 | .406 / 0 | .406 / 0 |
| mag w1 | .031 / .958 | **.990 / 0** | .521 / .469 | .313 / .677 | .229 / .760 | .292 / .698 |
| mag w3 | .031 / .969 | **1.000 / 0** | **1.000 / 0** | .531 / .469 | .240 / .760 | .427 / .573 |
| mag w8 | .042 / .948 | **.990 / 0** | **.990 / 0** | **.990 / 0** | .500 / .490 | .656 / .333 |
| mag w20 | .094 / .865 | **.958 / 0** | **.958 / 0** | **.958 / 0** | **.958 / 0** | .927 / .031 |

(solve / false; full labels and Clopper-Pearson bounds in `LATTICE4_RESULTS.json`.)

- **H1 ❌** certified cells do **not** reach solve ≥0.90 on the deployed tier: `len w8` 0.750 and
  `len w20` 0.406, both certified for `s=8` (w ≥ 7). `mag w20` 0.958 is just above threshold,
  `len w20` is the clear failure.
- **H2 ✅** uncertified point bands remain false: `ESC8` 0.703 / `ESC16` 0.797 on width-1 cells.
- **H3 ✅** spacing is causal: `ESC8 − RAND8` solve = **+0.188 (len)**, **+0.333 (mag)** on
  width-8 cells despite identical probe counts.
- **H4 ✅** abstention is not free: `REFUSE` and `ESC8_ABSTAIN` false 0 but HEAD solve **0.000**,
  while `CURRENT` HEAD solve 1.000.
- **H5 ✅** the synthesis-range confound is null: `|ESC8 − ESC8_CAP| = 0.000` everywhere. The
  LATTICE-3 magnitude deficit was coverage, not the `2·V*+2` cap.
- **H6 ❌** the COINCIDENT control is *not* preserved: `ESC8`/`ESC16` score solve 1.000, false 0
  at 46/41 labels.

## 4. Root cause 1 — detection suppresses escalation

The tier returns immediately when the cover detects:

```python
if cover["detected"]:
    return cover_result          # <- abstains, and the declaration is never consulted
```

Measured over the 768 band tasks: **102 cover detections, 0 identified, 102 abstentions at a mean
of 1.98 labels, 0 false commits.** The cover is a pure detector for interior bands. Because it
short-circuits, certified cells are capped at `1 − P(cover detects)`:

- `len w20`: 57/96 detected → solve 39/96 = **0.406** for *every* arm;
- `len w8`: 24/96 detected → solve 72/96 = **0.750**;
- `mag w20`: 4/96 detected → 0.958.

On the 666 non-cover tasks the sweep is highly effective: `CURRENT` solves 132, **`ESC8` solves
432**. The declaration is not the bottleneck; the early exit is. Coverage success (a probe in the
band) is converted into abstention, so buying more coverage cannot help the tasks that already
have it.

## 5. Root cause 2 — the f=0 control was scored by a weak certificate

Under dense sweeps, `[v]` probes land outside the declared domain, so the COINCIDENT truth
(`sum+1` outside the domain) becomes *detectable*. The synthesized band `[4, 1030]` then matches
all 12 hidden inputs (lengths 129–192, so `max|x| ∈ [1,9]`) — hidden-sample overfitting, not a
solve.

A declared 52-input audit certificate (hidden + extreme lengths to 200 + magnitudes to 2049 +
in-domain ladder points) breaks it: for COINCIDENT every sweep arm scores **false 1.000,
overfit 1.000** (37–46 labels). The f=0 boundary holds; the previous "solve" was an artifact of
scoring on 12 inputs.

## 6. Exploratory diagnostic — the structural repair (NOT confirmatory)

Same frozen seeds, so this cannot confirm anything; it localises the cause and designs the next
study. Three variants of the same order: `EXIT` (deployed early exit), `FALL` (detection without
identification falls through into the full order), `OFF` (skip the cover), scored on
hidden + audit.

| certified cells | EXIT8 | FALL8 | OFF8 | FALL16 | OFF16 |
|---|---:|---:|---:|---:|---:|
| mean solve | 0.776 | **1.000** | **1.000** | **1.000** | **1.000** |

- `len w20`: 0.406 → **1.000** (false 0, 10.1 → 24.3 labels);
- `len w8`: 0.750 → **1.000** (23.7 → 31.3 labels);
- `mag w8`: 0.990 → **1.000**; `mag w20`: 0.958 → **1.000**.
- Uncertified cells stay false: `len w1` FALL8 0.260/**0.740**, `mag w1` 0.323/**0.677** — the
  boundary is exactly at `w = s − 1`.
- HEAD stays correct: FALL8 1.000 at 159 labels; `OFF8` 155.
- Task rebuild mismatches: **0**; 8,640 arm-evaluations; 32.7 s.

So the certified-escalation mechanism is intact; the deployed control flow was hiding it. This is
a *structural* defect, not a declaration defect — and it is larger than the coverage gap that
LATTICE-2/3 studied.

## 7. What genuinely changed

1. **A covering theorem replaces a fitted law.** Width `w ≥ s − 1` is *certified* by a spacing-`s`
   sweep, independently of the band distribution. The empirical boundary matches it exactly.
2. **Coverage is a precomputable property of the order, not an emergent hope.** The declaration
   now carries a coverage class and a price (6 len + 128 mag probes for width ≥ 7).
3. **The dominant false/abstain path was found:** 102/102 cover detections abstain at ~2 labels
   and short-circuit the declaration. Detection ≠ identification, and the tier conflates them.
4. **The f=0 boundary is certificate-relative.** Hidden-only scoring made a dense sweep look like
   it solved the coincident; an audit certificate restores false 1.000. This is a measurement
   result that must be inherited by every future study.
5. **Spacing, not compute, does the work:** compute-matched random probes solve 0.188–0.333 less.

## 8. Verification, sealing, compute

- Replay verifier: **960 rows / 10,560 arm-evaluations, 0 mismatches**; band sampling, orders,
  random decoration, synthesis, every arm and every aggregate recomputed. Sealed modules imported
  read-only.
- Diagnostic: 960 rebuilt tables, 0 task mismatches, 8,640 arm-evaluations.
- **3,587,590** charged primitive applications; 41.5 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 9. Limits

- The certificate is one-sided: `w ≥ s − 1` is guaranteed, `w < s − 1` is probabilistic (a probe
  may still land in the band). Width-1 certainty costs ≈569 extra probes (54 len + 514 mag).
- Bands are intervals with `a ≥ 2`; unions, tails and non-interval divergence sets are not
  covered by the theorem.
- Escalation cost is paid on every no-error task (159 labels for `ESC8`), because silence is not
  discriminable. This is the observability floor, not an implementation detail.
- The diagnostic reuses frozen seeds and is exploratory; its 1.000 must be confirmed on fresh
  seeds before any claim.
- Constructed OBS families; one host; **0 external replications**.

## 10. Architecture update

```
declaration order  ->  coverage class (w >= s-1) + price (sweep size)
cover detection    ->  identified ? commit : FALL THROUGH (do not return)
silent state       ->  full sweep is the only information source
f = 0 boundary     ->  survives only under an out-of-sample certificate
```

No AGI / RSI / Level-E change. The public status line is unchanged.

## 11. Exact next objective

**RSI-LATTICE-5 — confirm the fallthrough repair under an audit certificate.**

1. Replace `if cover.detected: return` with `if cover.detected and cover.identified: return`,
   falling through otherwise (all labels charged).
2. Score every program on the declared 52-input audit set in addition to hidden inputs.
3. Fresh drand seeds; arms `EXIT`/`FALL`/`OFF` × `ESC4/8/16`; controls HEAD, COINCIDENT,
   ABSTAIN_ALL, ORACLE.
4. Predictions: certified cells FALL solve ≥0.95 / false ≤0.05; width-1 FALL false ≥0.50;
   COINCIDENT false ≥0.95 with overfit ≥0.90; HEAD solve ≥0.95; `|FALL − OFF| ≤ 0.05`
   (fallthrough is free relative to dropping the cover); ORACLE 1.000.
5. Primary endpoint: does fallthrough recover certified coverage **without** unlocking f=0?
   Report the coverage / false / labels triple and the per-cell Clopper-Pearson bounds.
