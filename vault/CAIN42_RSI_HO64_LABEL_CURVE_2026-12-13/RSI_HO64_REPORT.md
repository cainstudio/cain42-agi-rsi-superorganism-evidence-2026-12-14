# RSI-HO-64 — the label-budget curve: sequential pruning does not save labels; HO-62's failure was a scoring bug

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-64-LABEL-CURVE` · **Prereg SHA-256:** `31eb7b7fa33c9e03…` (RFC-3161 verified, frozen before execution)
**Main verdict:** **`SEQUENTIAL_LABEL_SAVING_NOT_SUPPORTED`** (C2 ❌ C3 ❌ A1 ❌ A2 ❌)
**Audit verdict:** **`HO62_SCORING_ARTIFACT_CONFIRMED`** (G1 ✅ C1 ✅)
**External replications: 0**

## Why this study
HO-63 (1effa4bb0) showed that disagreement selection saves **oracle labels, not compute**. The right object is therefore a curve over label budgets. This study asks two questions:

1. Does a new mechanism, **sequential pruning** (label the input the surviving candidates disagree on most, discard the candidates it contradicts, repeat), save labels over one-shot selection and over designed batteries?
2. Is HO-62's headline real? HO-62 (dfdd8507d) reported that length-blind selection "fails" on a short-insufficient family C, spending 15.8 of 16 probes on short inputs.

**Audit finding (made before this study, measured on 31 tasks).** HO-62's `rank_universe` scores every SHORT input as `|fits|` distinct outputs (`outs.add(("s", pid))`), not the programs' real outputs. The coded short score was about 32 per input; the real distinct-output count was 2.7 on short inputs and 3.1 on mid inputs. HO-62's sealed files are not edited. This study reproduces the artifact as arm `DSBBUG_16` and re-tests with correct scoring on fresh seeds.

## Design
* **Family C** (HO-62's construction and index draws, fresh drand-derived seeds):
  * 480 headroom tasks, with at least 8 near-miss programs each (2,178 scanned; mean 166.6 near-misses per task).
  * Endpoint: the fraction of the near-miss set N that the battery rejects, compared with exact paired sign tests over tasks.
* **Family A** (the HO-61/HO-63 search harness, with truth disjoint from every battery):
  * 40 streams × 12 tasks = 480 tasks.
  * Endpoint: wrong accepts, compared with exact sign tests on the tasks where the two arms differ.
* **Arms at budgets B = 4/8/16/32:**
  * `SHORT`: designed short inputs.
  * `MID`: designed mid-length inputs; family C only. This is a length hint.
  * `RAND`: random inputs from the universe.
  * `DSB`: one-shot top-B by disagreement, with correct scoring.
  * `SEQ`: sequential pruning; stops when the surviving candidates agree everywhere.
  * `SEQF`: SEQ, with unused labels spent at random.
* **Smoke run:** non-sealed, on separate seeds, correctness and run time only (`HO64_SMOKE_NOT_SEALED.json`, hash in the preregistration). Thresholds were set from HO-62/HO-63 and were not changed after it.

## Results
**Family C: mean rejection of the near-miss set (higher is better)**

| B | SHORT | MID (hint) | RAND | DSB | SEQ | SEQF |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.000 | **0.704** | 0.388 | 0.633 | 0.658 | 0.678 |
| 8 | 0.000 | **0.820** | 0.601 | 0.767 | 0.762 | 0.800 |
| 16 | 0.000 | **0.908** | 0.790 | 0.883 | 0.783 | 0.881 |
| 32 | 0.000 | **0.968** | 0.884 | 0.947 | 0.787 | 0.934 |

`DSBBUG_16` (HO-62's scoring) rejected **0.021** with **15.8** short probes, which reproduces HO-62's 0.0185. SEQ used only **3.2–6.0 labels** at any budget.

**Family A: wrong accepts out of 480 (lower is better)**

| B | SHORT | RAND | DSB | SEQ | SEQF |
|---:|---:|---:|---:|---:|---:|
| 0 (BASE) | 109 | | | | |
| 4 | 81 | 82 | 49 | 51 | **42** |
| 8 | 52 | 67 | 41 | 47 | **37** |
| 16 | 36 | 57 | 27 | 49 | **26** |
| 32 | 23 | 28 | **17** | 47 | 20 |

SEQ used only **0.9–1.1 labels** per task; mean total ops were 1.7–2.0k for SHORT, 6.3k for DSB and 8.6–10.3k for SEQ/SEQF.

### Preregistered tests
* **G1 ✅** DSBBUG_16: 15.8 short probes, rejection 0.021.
* **C1 ✅** Corrected DSB_16 vs DSBBUG_16: **470/2, p = 9.2e-138**. DSB_16 reaches 0.883 against MID_16's 0.908, inside the preregistered 0.05 margin.
* **C2 ❌** SEQF_8 vs DSB_8 on C: 177/179, p = 0.56 (no difference).
* **C3 ❌** SEQF_8 at 0.800 vs MID_16 at 0.908: eight sequential labels do not match sixteen band-hinted ones.
* **A1 ❌** SEQF_8 vs DSB_8 on A: 14/10, p = 0.27.
* **A2 ❌** SEQF_8 had 37 wrong accepts against SHORT_16's 36 (missed by one).

## What this establishes
1. **HO-62's central claim is an implementation artifact.** With correct scoring, length-blind disagreement selection on family C rejects 88 % of the near-miss programs at 16 labels, not 2 %. It picks a majority of mid probes (9.5 mid, 5.9 short), within 2.6 points of a battery told to use mid inputs. The band-hinted battery is still significantly better (202/77), so a length hint still helps. But "disagreement selection fails on a short-insufficient family" is **withdrawn as a finding**. HO-62's sealed bundle is unchanged, and this report is the correction of record.
2. **Sequential pruning does not save labels here.** The surviving candidates stop disagreeing on the universe after 1–6 labels. In family C, those candidates are mostly not the near-miss programs that are scored. In family A, most of them behave identically to the truth on the universe. Pruning therefore stops early. Its extra labels, when forced (SEQF), behave like random ones. It costs 5× the short battery in compute.
3. **The label crossover in family A is near 32 labels.** One-shot selection beats the designed short battery at B = 4 (40/8, p = 1.7e-6), 8 (20/9, p = 0.031) and 16 (16/7, p = 0.047), but not at 32 (9/3, p = 0.073). Selection is worth most when labels are scarcest.
4. **Not preregistered, reported only:** sequential arms reach the most true solves in A (257–262 vs 247–260 for DSB), even at about one label. This is a hint that one well-chosen label helps true acceptance more than it reduces wrong acceptance. It is untested.

## Limits
Constructed DSL families; family C is HO-62's precomputed behaviour table, and its endpoint is mechanistic (rejection of N), not search-level. One host, one team. Label cost is modelled. Selectors see a fit sample of at most 48 candidates. The stopping rule for SEQ is fixed (stop at full agreement); other stopping rules are untested. **External replications: 0.** Status unchanged.

## Evidence
`RSI_HO64_PREREGISTRATION.json/.tsq/.tsr` · `RSI_HO64_RESULTS.json` (12,000 family-C rows + 10,080 family-A rows) · `HO64_SMOKE_NOT_SEALED.json` · `verify_ho64_offline.py` (zero CAIN imports; recomputes every mean, count, paired test, flag and both verdicts, checks label budgets and disjointness; `VERIFY_LOG.txt` PASS; 4/4 tamper mutations rejected) · code `cain/ho10_power/phase_ho64_label_curve.py` (hash in the preregistration) · wall 473.6 s.

## Next objective
The version-space candidates used for selection are not the population of programs that actually cause errors: the near-misses lie beyond the search's budgeted prefix. The next test is **error-population sampling**: draw selection candidates from programs that agree with everything labelled so far, sampled across the whole catalog rather than the search-order prefix. Then test whether that recovers the band-hinted MID battery's advantage on C without a length hint, at equal labels and with compute reported.
