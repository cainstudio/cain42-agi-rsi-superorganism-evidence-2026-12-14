# CAIN-42 evolution ledger

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

One place to see which study came from which, what each showed, and whether learning repaid its compute. The first version covers the studies from V12 on; older ones are in the [registry](../RESEARCH_REGISTRY.md). Full results and limits are in [ledger.json](ledger.json) and in each repository.

**Biggest open question: when does learning pay for itself?** It did in SEQREC-1, ONJOB-1 and, where nothing changes, CIE-1. It did not in V12, MERT-3, SCI-1, PROOFOPT-1 or the V13 audit. HEARTBEAT is being planned to find out why.

## Finished studies

| Study | Came from | Plan public first | Learning solved more | Improving the improver helped | Carried over | Learning repaid its cost |
|---|---|---|---|---|---|---|
| [V12](https://github.com/cainstudio/cain42-superorganism-v12-compounding-study/tree/76043cc1d42374fe90bf3925e10769ecaa94a9fb) | V11 | yes | yes | partly: +1.06 points from letting each version teach the next, then level after generation 3 | unclear | no |
| [V13](https://github.com/cainstudio/cain42-superorganism-v13-meta-eval-transfer/tree/eee366c47666021ece27d2cb41dc7fd4a20f13c2) | new line | plan and results published together | narrowed by audit | no | narrowed by audit | not tested |
| [V13-AUDIT](https://github.com/cainstudio/cain42-v13-fair-baseline-audit/tree/95d75af94bf165b31ccba802376c7f435ff6c865) | V13 | plan and results published together | grids only | not tested | no | no |
| [V14](https://github.com/cainstudio/cain42-superorganism-v14-answer-judgment/tree/7eedf33f617e23ba99cdad27ab6e7866afda8f6c) | V12 (engine) | yes | judging only | not tested | not tested | not tested |
| [MERT-2](https://github.com/cainstudio/cain42-mert2-targetpool-meta-rsi/tree/c05eb42c913139d547ba1d00f4b3af91d236cee2) | V13 | plan and results published together | narrowed by audit | not tested | narrowed by audit | not tested |
| [HIERCOMP-1](https://github.com/cainstudio/cain42-hiercomp-1-rsi-study/tree/6a0481f832084af1dd938244137eeb03c1c16698) | new line | plan and results published together | not confirmed by audit | no | no, worse | not tested |
| [MERT2-HC1-AUDIT](https://github.com/cainstudio/cain42-mert2-hiercomp-fair-baseline-audit/tree/f1c12b6d1867b57b057078e0c44f5d31841ebdc7) | MERT-2, HIERCOMP-1 | yes | one of eight tests | not tested | not tested | not tested |
| [HIERCOMP-2](https://github.com/cainstudio/cain42-hiercomp-2-inverse-rsi/tree/33013f09d90c8bfe539893e081b22204faf7045a) | HIERCOMP-1 | plan and results published together | circuits only | no | no, worse | not tested |
| [ONJOB-1](https://github.com/cainstudio/cain42-onjob-1-learning-study/tree/41aee07f6873789cd6ab8fbb39165c4961b9e423) | new line | yes | yes | no | yes, to number sequences | yes |
| [MERT-3](https://github.com/cainstudio/cain42-mert-3-feedback-study/tree/a659ba261b917ee8dd82a37e8a5b4b5b9c7fd144) | new line | yes | yes, with 4,000 practice tasks | small (+0.63) | not tested | no |
| [SEQREC-1](https://github.com/cainstudio/cain42-seqrec-1-self-training/tree/0e8417b7bbc600c47eed68a15fb863c5b93e0cb4) | new line | yes | yes | in question: update timing not tested | yes, small numbers | yes |
| [SCI-1](https://github.com/cainstudio/cain42-sci-1-physics-law-study/tree/949dad8b98542c99afe1664e61dc50cfddca70c8) | new line | yes | yes, choosing experiments | no | yes, textbook physics to other fields | no |
| [RSE-TARGETPOOL](https://github.com/cainstudio/cain42-target-pool-pilot/tree/f4d22799a0ba91753b5d3b88a15b54940373049e) | V13 | no | no | not tested | not tested | not tested |
| [RSE-2](https://github.com/cainstudio/cain42-rse-2-logiccirc-study/tree/620d498066c3f594b07ffbc507ec4b00eb54e3b5) | RSE-TARGETPOOL | no | no | not tested | no, worse | not tested |
| [RSE-3](https://github.com/cainstudio/cain42-rse-3-inverse-cv-study/tree/2985542a12c2ba4db7b94338df5a2a8884082d55) | RSE-2 | plan and results published together | below the bar | not tested | no | not tested |
| [RSE-4](https://github.com/cainstudio/cain42-rse-4-exact-state-dp-study/tree/4f0070a4d1dd961c7c4db1ac72b011af4747c31d) | RSE-3 | plan and results published together | no | not tested | no, worse | not tested |
| [CHOOSER-1](https://github.com/cainstudio/cain42-rse-2-logiccirc-study/tree/620d498066c3f594b07ffbc507ec4b00eb54e3b5) | RSE-2 | no | no | not tested | no | not tested |
| [PROOFOPT-1](https://github.com/cainstudio/cain42-proofopt-1-practice-study/tree/80a8d0fcb7c65c6f199d3836f27443dce2f0e651) | new line | yes | no, worse | no (+0.28) | no, worse | no |
| [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660) | HEART-1 (HEARTBEAT) | yes | yes where tasks share structure; worse where they share nothing | no (+0.28) | worked in an unseen domain; nothing carried between domains | yes where nothing changes; no where tasks share nothing |
| [IMPROVER-1](https://github.com/cainstudio/cain42-improver-1-self-improvement-test/tree/d2add6bc9e1f8d1dff807cd5f9636ad470f9cedc) | CIE-1 | yes | not the question | at improving solvers yes (+4.4, +5.1); at making improvers not shown; improving itself was not the cause | at improving solvers yes, to three sealed kinds | no |

"Plan and results published together" means outsiders cannot confirm that the plan came first. "Came from" is the engine or study it directly extends; "new line" means its own files name no direct parent.

The main results as numbers with intervals, for charts: [effects.json](effects.json).

## Under way
- **SEQREC-2** (in development): Is it repetition that helps, or the timing of a single update?
- **PROOF-1** (in development): Do facts the engine invents help prove more theorems?
- **HEARTBEAT** (planning): How many tasks must share the cost of learning before it pays?

**[Project Genesis Omega](https://github.com/cainstudio/cain42-project-genesis-omega/tree/3c226c5acbc753d568dc2397c7a887784dc265aa)**: mission, competitor report with primary sources, known weaknesses, and the independent scorer for IMPROVER-1.

## Scorecard, 17 December 2026

| Measure | Today |
|---|---|
| Learning helped | Supported by planned tests in V12, ONJOB-1, MERT-3, SEQREC-1, SCI-1 and CIE-1 |
| Learning repaid its compute | In SEQREC-1, ONJOB-1 and CIE-1's unchanging worlds. In ONJOB-1's shared-structure worlds it was ahead for good after 26 to 34 tasks in the median seed (worked out afterwards) |
| Improving the improver | Not established. V12 found a small gain that stopped after generation 3; ONJOB-1, HIERCOMP-1, HIERCOMP-2, SCI-1, PROOFOPT-1 and CIE-1 found none. IMPROVER-1: better at improving solvers, but not because it improved itself |
| Inventing useful parts | Mixed. Learned libraries helped in SEQREC-1 (1.18 times) and on HIERCOMP-2's circuits, and hurt on its other two fields |
| Got worse | CIE-1 where tasks share nothing (-2.9 points), PROOFOPT-1 on unfamiliar formulas (-5.1 points), ONJOB-1 on unrelated sequences (-5.0 points), RSE-4 on text (-18.6), SCI-1's own experiments (-3.6) |
| Checks by outsiders | [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger): signed paid offline review, 165 checks across 100 repositories. [Darla Brown](https://zenodo.org/records/25246277): signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet. Neither covers the studies in this ledger, which are internal |
| Not measured yet | Net value per discovery, reuse counts and memory use across studies |

There is no overall intelligence score, because these measures cannot be added up.

**[RSI growth registry](growth/README.md)**: ten abilities and six levels. Only level 0, baseline capability, is met; levels 1 and 2 are partial. **[Full report, 13 questions](growth/GENERATIONAL_EVIDENCE_REPORT.md)**.

**[Project Genesis acceptance registry](acceptance/README.md)**: 17 criteria. The newest dated file shows where each stands.

## Rules
- Finished entries are never edited. A correction is a new entry that names the old one.
- Failed studies are entered in the same way as successful ones.
- [snapshots/](snapshots/) records the commit of all 942 public repositories before this programme of work began, taken at 15:18 UTC on 16 December 2026. One of them is empty.
- AI agents, mainly Claude, design and run these studies. The ledger credits CAIN-42 only with what its engines found.
