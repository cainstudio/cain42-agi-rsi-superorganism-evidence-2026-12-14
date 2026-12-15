# RSI-XFER-2 — the corrected selection/refusal protocol transfers prospectively to graphs, and the hidden-only boundary is real

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-XFER-2-GRAPH-TRANSFER-CORRECTED` · **Prereg SHA-256:** `14017c28c26bd655…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`TRANSFER2_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 24,384 · Primitive applications: 8,888,360**

> Attempt 1 is **INVALID** and preserved. Its coincident control leaked the hidden divergence
> through an observable battery input, which produced a spurious 81.8 % "abstention". With a
> disjoint control and fresh seeds, all eight gates pass and the hidden-only boundary defeats the
> mechanism exactly as expected. The leak is a process lesson, not a result.

## 1. Why this study

XFER-1 transferred GRAM-1's selection/refusal to strings but failed two gates for measurement
reasons: pooled predecessor failure was diluted by all-normal hidden sets (H5), and axis recovery
ignored behavioural equivalence (H8). XFER-2 fixes both estimands **before** testing a third,
structurally different domain: labelled undirected graphs.

## 2. Mechanism and corrections

- **Domain:** undirected graphs, `n` ∈ 2–9. Base branch `m(G)` (edge count).
- **Declared axes:** `n`, `maxdeg`, `components`, `iso`. **Held-out:** `triangles`, `spread`.
- **Battery:** paths, stars, cycles, matchings, cliques, one-edge+isolates, triangle books and
  controlled-spread graphs.
- **Validation:** disagreement-targeted over a 128-graph observable support (not random).
- **Corrected H5:** predecessor failure scored **abnormal-conditionally**, with the normal
  fraction of hidden reported.
- **Corrected H8:** recovery scored as **behavioural equivalence on 64 held-out graphs**, not
  axis identity.
- **Coincident control (attempt 2):** hidden graphs are generated after the observable sets and
  rejected if they appear in the union of visible, battery and support. This removes hidden
  leakage through the query channel.

### Attempt 1 — INVALID, preserved

`ATTEMPT1_INVALID/`: 157/192 coincident tasks contained at least one hidden graph that was also a
battery input. The battery label then returned `m+1` instead of `m`, no declared axis fit, and the
selector returned `no_candidate`. The apparent "safe abstention" was leakage. The attempt is
preserved and not cited; attempt 2 uses disjoint controls and fresh seeds.

## 3. Results — graph domain (12 fresh seeds, 3,264 rows)

| arm | in-domain solve | false | abstain | recovery | labels | ops |
|---|---:|---:|---:|---:|---:|---:|
| **SELECTOR** | **1.0000 (2304/2304)** | **0** | 0.000 | **1.000** | 52.0 | 357 |
| FIXED_N | 0.2500 | 0 | 0.750 | 1.000 | 48.0 | 357 |
| FIXED_MAXDEG | 0.2500 | 0 | 0.750 | 1.000 | 48.0 | 357 |
| FIXED_COMPONENTS | 0.2500 | 0 | 0.750 | 1.000 | 48.0 | 357 |
| FIXED_ISO | 0.2500 | 0 | 0.750 | 1.000 | 48.0 | 357 |
| ORACLE_AXIS | 1.0000 | 0 | 0.000 | 1.000 | 52.0 | 357 |
| REFUSE | 0.0000 | 0 | 1.000 | — | 48.0 | 357 |
| NORMAL_BRANCH (`m`) | 0.1940 | **1857 (80.60 %)** | 0.000 | 0.048 | 0 | 357 |

Per-axis SELECTOR: `n` 1.000, `maxdeg` 1.000, `components` 1.000, `iso` 1.000 (0 false each).
Each fixed arm solves exactly its own axis (1.000 on-axis, 0.25 pooled).

Held-out graph axes:

| axis | SELECTOR solve / false | ORACLE solve / false | NORMAL false |
|---|---:|---:|---:|
| `triangles` | **0.000 / 0.000** | 1.000 / 0.000 | 0.958 |
| `spread` | **0.000 / 0.000** | 1.000 / 0.000 | 0.674 |

- **H1 ✅** 1.0000, false 0/2304 (CP95 0.00130).
- **H2 ✅** every declared graph axis solved at 1.000.
- **H3 ✅** SELECTOR 1.000 vs best fixed 0.250.
- **H4 ✅** both held-out axes refused (0 false); oracle solves both at 1.000.
- **H5 ✅** abnormal-conditional predecessor false **1.000** (1,812 abnormal tasks; mean normal
  fraction of hidden 0.7317).
- **H6 ✅** coincident SELECTOR false **1.000**, abstain 0.000; `NORMAL_BRANCH` 1.000;
  `ABSTAIN` 0.000 false / 1.000 abstain. The hidden-only boundary defeats every committing arm.
- **H7 ✅** 357 ops vs 357 mean fixed (**1.000×**); 52 labels/task.
- **H8 ✅** behavioural recovery **1.000**.

## 4. What the leak taught, and what the corrected control shows

The attempt-1 "abstention" was an artifact: a hidden graph appearing in the battery turned a
`+1` hidden divergence into an observable label, so no declared axis could fit. Once the hidden
set is disjoint from every observable channel, the coincident truth is indistinguishable from
`m` on all queries and the selector commits `m` and is wrong on every task (false 1.000).
This is the correct boundary: **a hidden-only divergence is information-theoretically
undetectable by any observer that cannot query hidden inputs.**

The process lesson is reusable: an adversarial control must be audited for intersection with
every channel the controller can observe. A single shared input converts a "boundary" into a
leak.

## 5. Retrospective re-analysis of the sealed prior data (secondary)

The same corrected estimands applied to the frozen raw rows:

| study | n | abnormal n | normal fraction | abnormal-conditional predecessor false | behavioural recovery |
|---|---:|---:|---:|---:|---:|
| GRAM-1 (integers) | 4,096 | 3,849 | 0.3878 | **1.000** | **1.000** |
| XFER-1 (strings) | 3,072 | 2,009 | 0.6142 | **1.000** | **1.000** |

This confirms the XFER-1 diagnosis: under domain-appropriate controls, the integer and string
mechanisms pass. The original XFER-1 failures were estimand defects, not capability defects.
This is a re-analysis of sealed rows; it does not overwrite the sealed XFER-1 verdict.

## 6. What genuinely changed

1. The corrected protocol **transfers prospectively to graphs**: 1.0000 solve, 0 false,
   behavioural recovery 1.000, both held-out axes refused while the oracle solves them.
2. The two XFER-1 measurement defects are removed by construction; the retrospective re-analysis
   shows both prior domains pass under them.
3. The hidden-only boundary is confirmed after removing leakage: every committing arm false-
   commits 100 %, and refusal is the only safe outcome.
4. Cost is flat: 357 ops for every in-domain arm; the selector's extra support evaluations are
   visible in absolute ops (coincident 1,161.5), not hidden.

## 7. Verification and compute

- Zero-CAIN verifier re-derives the graph features, battery, builders, disagreement validation and
  all arms, and replays every row: **VERIFIED**, 3,264 rows / 24,384 arm-evaluations, 0
  mismatches (`VERIFY_LOG.txt`).
- **8,888,360** charged primitive applications; 468.8 s; **0 model calls**; 0 external API calls
  beyond drand/RFC-3161.
- The retrospective integer/string re-analysis is a secondary analysis over sealed rows; the
  primary graph computation is the verified object.

## 8. Limits

- Constructed graph families; one host; one team; **0 external replications**.
- The graph battery, support and axes are declared; transfer is algorithmic, not universal.
- Attempt 1 is invalid and preserved; its numbers are not cited.
- The retrospective re-analysis is not independently replayed by the graph verifier; it is a
  secondary computation over sealed rows and is labeled as such.
- Zero-edge graphs are avoided because `m=0` makes the branches coincide.

## 9. Architecture update

The grammar stage now has a verified three-domain record: integers (GRAM-1), strings (XFER-1,
corrected by re-analysis), and graphs (XFER-2). The algorithm transfers; the declarations do not.
The hidden-only boundary is a hard information limit, not a mechanism defect, and it must be
tested with controls disjoint from every observable channel.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 10. Exact next objective

**RSI-REFUSE-1 — calibrated refusal and near-coincident controls.** The corrected graph study
shows refusal is not needed when the hidden divergence is invisible; the open question is whether
refusal can be *calibrated* when the divergence is partially observable.

- Build a mixed family: declared-axis, held-out-axis, coincident, and **near-coincident** (truth
  differs on exactly one observable input) tasks, with every control audited for intersection
  with visible, battery and support.
- Measure the full outcome triple (solve / refuse / false) per family, not a single false rate.
- Arms: current disagreement validation, fixed-probe control, oracle refusal, never-refuse, and a
  base-commit fallback for tasks where no schema is needed.
- Primary: refusal on solvable declared-axis tasks ≤ 0.01, false on coincident ≤ 0.10, and
  near-coincident detection ≥ 0.50 (a witness exists and is observable). Report the triple.
- If refusal is miscalibrated, the next object is a calibrated abstention threshold; if it is
  calibrated, refusal is a real safety primitive and the residual is information-theoretic.
