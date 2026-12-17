<!-- Made by build.py from ledger.json. Edit the ledger, not this page. -->
# CAIN-42 capability ledger

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

What can CAIN-42 actually do, and how do we know? **7 of 20 general abilities are demonstrated, all in narrow settings. None is shown to be general, and none has been reproduced by outsiders.** Recorded 17 December 2026 from published studies; abilities with no test are listed too.

## What the statuses mean
| Status | Meaning | Abilities |
|---|---|---:|
| IMPLEMENTED | It exists and runs. How well it works as an ability is not measured. | 2 |
| DEMONSTRATED, NARROW | A controlled test supports it, only in the setting tested. | 7 |
| GENERALIZED | Demonstrated in materially different domains, including outside tasks. | 0 |
| REPRODUCED OUTSIDE | An outside person repeated the result with their own run. | 0 |
| OPEN | Not tested, or tested and not supported. | 11 |

## What the language model does, and what CAIN adds
Every full comparison we have, rechecked on 17 December 2026 from the published records.

| Test | Model alone | With CAIN | What CAIN added |
|---|---|---|---|
| HumanEval, Claude Opus 4.6 | 164 of 164 | 164 of 164 | Nothing |
| HumanEval, Claude Sonnet 4.6 | 162 of 164 | 163 of 164 | 1 task |

So the coding ability belongs to the model. In the Sonnet run a repair counted only if it passed the official tests, so that one extra task is not evidence of a general gain. In a partial ARC-AGI-1 run, Claude Sonnet 5.5 answered 29 of 150 tasks correctly where CAIN's own engine solved 4 of the same 150; 82 of the model's tasks never ran and 26 answers were cut off.

## Outside tests run with no language model
| Test | Solved | Evidence |
|---|---|---|
| ARC-AGI-1, public evaluation | 10 of 400 (2.5%) | [ARC-AGI-1 ledger](https://github.com/cainstudio/cain-42-arc-results-ledger/tree/dbed845e5f64d592238b78aaff95569f3c2a78d3) |
| ARC-AGI-2, public evaluation | 0 of 120 | [ARC2-1](https://github.com/cainstudio/cain-42-frontier-arc2-1/tree/4124eded159d1b99b73b2c70b05f546298091f3f) |
| ARC-AGI-2, training set | 47 of 1,000 (4.7%) | [ARC2-1](https://github.com/cainstudio/cain-42-frontier-arc2-1/tree/4124eded159d1b99b73b2c70b05f546298091f3f) |

## The twenty abilities
| # | Ability | Status | Best evidence | Main limit |
|---:|---|---|---|---|
| 1 | [General reasoning](#1-general-reasoning) | OPEN | ARC-AGI-1: 10 of 400. ARC-AGI-2 public evaluation: 0 of 120 | CAIN's own search solves almost none of the outside puzzles. No test of a complete CAIN system with a current model exists. |
| 2 | [Mathematical reasoning](#2-mathematical-reasoning) | DEMONSTRATED, NARROW | Seven self-training updates scored 43% higher than one [37%, 49%] | One kind of mathematics. The best version solved only 2.8% of the sequences. |
| 3 | [Scientific reasoning](#3-scientific-reasoning) | DEMONSTRATED, NARROW | Learned order of experiments: +8.8 points [+3.8, +14.3] | Simulated systems built by us. Practice did not repay its own cost. |
| 4 | [Algorithmic discovery](#4-algorithmic-discovery) | DEMONSTRATED, NARROW | Inventing operations added 5.4 points in CIE-1 | The operations are joined steps, a known method. None is shown to be new to science. |
| 5 | [Software engineering](#5-software-engineering) | OPEN | Opus 4.6: 164 with or without CAIN. Sonnet 4.6: 162 alone, 163 with CAIN | The coding scores belong to the language model. CAIN added 0 and 1 solved tasks in two complete runs. |
| 6 | [Planning and decision-making](#6-planning-and-decision-making) | OPEN | None | No controlled test on an outside planning benchmark is recorded here. |
| 7 | [Long-term memory](#7-long-term-memory) | DEMONSTRATED, NARROW | 31 more tasks of 40 than isolated agents; level with one agent of equal experience | Constructed tasks with scripted agents. One agent with the same total experience did as well. |
| 8 | [Continual learning](#8-continual-learning) | DEMONSTRATED, NARROW | +12.9 points [+11.6, +14.3] over starting fresh; +18.9 over never learning | Helps only while tasks share structure. One changed block per generation removed the advantage by generation 5. |
| 9 | [Knowledge integration](#9-knowledge-integration) | OPEN | None | Not measured on outside knowledge tasks. |
| 10 | [Cross-domain transfer](#10-cross-domain-transfer) | OPEN | No positive matched test | Methods have worked in several domains, but each time they learned from scratch. Carrying knowledge across has no positive test here. |
| 11 | [Abstraction and conceptual reasoning](#11-abstraction-and-conceptual-reasoning) | OPEN | 0 of 120 | The closest outside test is ARC, where CAIN's own engine scored 0 of 120 on the newer set. |
| 12 | [Hypothesis generation](#12-hypothesis-generation) | OPEN | None | Experiments the engine built for itself did not find more laws than the ones it was given (SCI-1). |
| 13 | [Experimental design](#13-experimental-design) | DEMONSTRATED, NARROW | +8.8 points [+3.8, +14.3]; 3.8 points behind once practice was charged [-9.5, +1.0] | Chooses among supplied experiments. With practice charged, random order did as well or better. |
| 14 | [Autonomous research](#14-autonomous-research) | IMPLEMENTED | Studies run from plan to public evidence, with people directing | AI agents (Claude) design the studies, write the code and judge results. This is not an ability of CAIN's own engines. |
| 15 | [Meta-learning](#15-meta-learning) | OPEN | +0.28 points [-0.06, +0.62]: not supported | Inheriting trust in learning methods added 0.28 points, under its pass mark of 1. |
| 16 | [Recursive improvement](#16-recursive-improvement) | OPEN | Making better improvers: +0.9992 and +1.31 points in two scorings, pass mark 1.0 in both: not supported | The evolved improver was better at improving solvers (+4.4 and +5.1 points), but an improver upgraded by the original did as well. Small made-up worlds. |
| 17 | [Self-evaluation and error correction](#17-self-evaluation-and-error-correction) | DEMONSTRATED, NARROW | 0.721 against 0.660 for program cost alone: +0.062 [+0.039, +0.086] | Small effect, and voting did not pick better answers. People and AI agents still find the causes of failure. |
| 18 | [Tool use and environmental interaction](#18-tool-use-and-environmental-interaction) | IMPLEMENTED | MCPGate blocked 12 of 12 attacks | The control layer is tested. How well agents complete tool tasks is not. |
| 19 | [Multimodal capabilities](#19-multimodal-capabilities) | OPEN | None | Nothing measured. CAIN's own engines work on text, numbers and grids. |
| 20 | [Uncertainty and calibrated reasoning](#20-uncertainty-and-calibrated-reasoning) | OPEN | None | Ranking answers is measured (see ability 17). Calibration is not. |

## Full records

### 1. General reasoning
**OPEN.** Solves unfamiliar puzzles of many kinds from a few examples.

- **Evaluation:** ARC-AGI-1 and ARC-AGI-2 public sets, exact match
- **Baseline:** None matched
- **Result:** ARC-AGI-1: 10 of 400. ARC-AGI-2 public evaluation: 0 of 120
- **Failure rate:** 97.5% and 100%
- **Limitations:** CAIN's own search solves almost none of the outside puzzles. No test of a complete CAIN system with a current model exists.
- **Evidence:** [ARC-AGI-1 ledger](https://github.com/cainstudio/cain-42-arc-results-ledger/tree/dbed845e5f64d592238b78aaff95569f3c2a78d3), [ARC2-1](https://github.com/cainstudio/cain-42-frontier-arc2-1/tree/4124eded159d1b99b73b2c70b05f546298091f3f)

### 2. Mathematical reasoning
**DEMONSTRATED, NARROW.** Finds a program that continues a whole-number sequence from its first terms.

- **Evaluation:** Sealed sequences from the public OEIS database, equal compute steps
- **Baseline:** The same engine with one self-training update
- **Test distribution:** OEIS sequences held out from training
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** Seven self-training updates scored 43% higher than one [37%, 49%]
- **Failure rate:** 97.2% of sequences unsolved by the best version
- **Transfer:** Not tested outside sequences
- **Reproducibility:** Public code and verifier. Not reproduced by outsiders
- **Limitations:** One kind of mathematics. The best version solved only 2.8% of the sequences.
- **Evidence:** [SEQREC-1](https://github.com/cainstudio/cain42-seqrec-1-self-training/tree/1610a2938784d1e492ee2d72e8475b00c9b56eb4)

### 3. Scientific reasoning
**DEMONSTRATED, NARROW.** Finds the law behind simulated physical systems from measurements.

- **Evaluation:** Laws found within 400 measurements
- **Baseline:** Experiments tried in random order
- **Test distribution:** Simulated physics systems, fresh test set
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** Learned order of experiments: +8.8 points [+3.8, +14.3]
- **Failure rate:** See the study; with practice charged, the learned order was 3.8 points behind
- **Transfer:** Not shown outside the simulator
- **Reproducibility:** Public code and verifier. Not reproduced by outsiders
- **Limitations:** Simulated systems built by us. Practice did not repay its own cost.
- **Evidence:** [SCI-1](https://github.com/cainstudio/cain42-sci-1-physics-law-study/tree/949dad8b98542c99afe1664e61dc50cfddca70c8)

### 4. Algorithmic discovery
**DEMONSTRATED, NARROW.** Finds reusable operations it was not given, and uses them to solve more tasks.

- **Evaluation:** New tasks solved in small puzzle worlds
- **Baseline:** The same engine without invention
- **Test distribution:** Puzzle worlds built from repeated blocks, which favours the method
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** Inventing operations added 5.4 points in CIE-1
- **Failure rate:** Where tasks share nothing the engine did 2.9 points worse than never learning
- **Transfer:** Worked in one kind of world it had not run on, learning from scratch there
- **Reproducibility:** Public code, raw answers and verifier. Not reproduced by outsiders
- **Limitations:** The operations are joined steps, a known method. None is shown to be new to science.
- **Evidence:** [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660)

### 5. Software engineering
**OPEN.** Writes and repairs real programs.

- **Evaluation:** HumanEval, 164 tasks
- **Baseline:** The same model without CAIN
- **Result:** Opus 4.6: 164 with or without CAIN. Sonnet 4.6: 162 alone, 163 with CAIN
- **Limitations:** The coding scores belong to the language model. CAIN added 0 and 1 solved tasks in two complete runs.
- **Evidence:** [HumanEval, Opus 4.6](https://github.com/cainstudio/cain-42-humaneval-opus-4-6/tree/e50c755de4717a81e8a970f271a616e27972031b), [HumanEval, Sonnet 4.6](https://github.com/cainstudio/cain-42-humaneval-sonnet-4-6/tree/745f04cf0b12765122551ac46f5429ce9958ac24)

### 6. Planning and decision-making
**OPEN.** Chooses a sequence of actions that reaches a distant goal.

- **Limitations:** No controlled test on an outside planning benchmark is recorded here.
- **Evidence:** -

### 7. Long-term memory
**DEMONSTRATED, NARROW.** Keeps verified records across sessions and agents, and uses them in later tasks.

- **Evaluation:** Tasks solved, of 40
- **Baseline:** Isolated agents; one agent with equal experience
- **Test distribution:** Constructed tasks
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** 31 more tasks of 40 than isolated agents; level with one agent of equal experience
- **Failure rate:** 0 and 2 of 40 tasks left unsolved in the two comparisons
- **Transfer:** Not tested on outside tasks
- **Reproducibility:** Public records and verifier; the engine source is withheld
- **Limitations:** Constructed tasks with scripted agents. One agent with the same total experience did as well.
- **Evidence:** [Governed memory](https://github.com/cainstudio/cain-42-claim-governed-memory/tree/ed8c34c5c015743681515e77f95867675c1d4593)

### 8. Continual learning
**DEMONSTRATED, NARROW.** Gets better from its own finished work, learning cost included.

- **Evaluation:** New tasks solved over eight generations
- **Baseline:** The same engine starting fresh; an engine that never learns, at equal total work
- **Test distribution:** Puzzle worlds that stay the same, drift or switch
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** +12.9 points [+11.6, +14.3] over starting fresh; +18.9 over never learning
- **Failure rate:** In changing worlds inheriting did not help, and after a full change it hurt
- **Transfer:** Nothing was carried from one domain to another
- **Reproducibility:** Public code, raw answers and verifier; a fresh copy passed. Not reproduced by outsiders
- **Limitations:** Helps only while tasks share structure. One changed block per generation removed the advantage by generation 5.
- **Evidence:** [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660), [ONJOB-1](https://github.com/cainstudio/cain42-onjob-1-learning-study/tree/41aee07f6873789cd6ab8fbb39165c4961b9e423)

### 9. Knowledge integration
**OPEN.** Combines facts from different sources into an answer none of them holds.

- **Limitations:** Not measured on outside knowledge tasks.
- **Evidence:** -

### 10. Cross-domain transfer
**OPEN.** Uses something learned in one domain to do better in a different one.

- **Evaluation:** See continual learning
- **Result:** No positive matched test
- **Limitations:** Methods have worked in several domains, but each time they learned from scratch. Carrying knowledge across has no positive test here.
- **Evidence:** [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660)

### 11. Abstraction and conceptual reasoning
**OPEN.** Forms a general concept from examples and applies it to new cases.

- **Evaluation:** ARC-AGI-2 public evaluation, exact match
- **Result:** 0 of 120
- **Failure rate:** 100%
- **Limitations:** The closest outside test is ARC, where CAIN's own engine scored 0 of 120 on the newer set.
- **Evidence:** [ARC2-1](https://github.com/cainstudio/cain-42-frontier-arc2-1/tree/4124eded159d1b99b73b2c70b05f546298091f3f)

### 12. Hypothesis generation
**OPEN.** Proposes explanations that turn out right more often than a simple rule would.

- **Limitations:** Experiments the engine built for itself did not find more laws than the ones it was given (SCI-1).
- **Evidence:** [SCI-1](https://github.com/cainstudio/cain42-sci-1-physics-law-study/tree/949dad8b98542c99afe1664e61dc50cfddca70c8)

### 13. Experimental design
**DEMONSTRATED, NARROW.** Chooses which experiment to run next better than chance.

- **Evaluation:** Laws found within 400 measurements
- **Baseline:** Random order
- **Test distribution:** Simulated physics systems
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** +8.8 points [+3.8, +14.3]; 3.8 points behind once practice was charged [-9.5, +1.0]
- **Failure rate:** Lead fell to 2.2 points with 3,000 measurements
- **Transfer:** Not shown outside the simulator
- **Reproducibility:** Public code and verifier. Not reproduced by outsiders
- **Limitations:** Chooses among supplied experiments. With practice charged, random order did as well or better.
- **Evidence:** [SCI-1](https://github.com/cainstudio/cain42-sci-1-physics-law-study/tree/949dad8b98542c99afe1664e61dc50cfddca70c8)

### 14. Autonomous research
**IMPLEMENTED.** Plans, runs and reports studies within authorised limits.

- **Evaluation:** None
- **Baseline:** None
- **Test distribution:** None
- **Evaluator:** None
- **Result:** Studies run from plan to public evidence, with people directing
- **Failure rate:** Not measured
- **Transfer:** Not measured
- **Reproducibility:** Each study has its own verifier
- **Limitations:** AI agents (Claude) design the studies, write the code and judge results. This is not an ability of CAIN's own engines.
- **Evidence:** [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660)

### 15. Meta-learning
**OPEN.** Gets better at learning itself.

- **Evaluation:** CIE-1, test T9
- **Baseline:** The same engine starting its trust afresh
- **Result:** +0.28 points [-0.06, +0.62]: not supported
- **Limitations:** Inheriting trust in learning methods added 0.28 points, under its pass mark of 1.
- **Evidence:** [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660)

### 16. Recursive improvement
**OPEN.** An improver that improves itself becomes a better improver, at equal compute.

- **Evaluation:** IMPROVER-1, 24 lineages, plan public before the runs, two scorings
- **Baseline:** The original improver with the same start and compute
- **Result:** Making better improvers: +0.9992 and +1.31 points in two scorings, pass mark 1.0 in both: not supported
- **Limitations:** The evolved improver was better at improving solvers (+4.4 and +5.1 points), but an improver upgraded by the original did as well. Small made-up worlds.
- **Evidence:** [IMPROVER-1](https://github.com/cainstudio/cain42-improver-1-self-improvement-test/tree/e3a298f2c0ca1c85c83fdb3740bd4047d5261433)

### 17. Self-evaluation and error correction
**DEMONSTRATED, NARROW.** Tells its right answers from its wrong ones.

- **Evaluation:** Chance of ranking a right answer above a wrong one, where 0.5 is guessing
- **Baseline:** Program cost alone
- **Test distribution:** Small constructed program tasks
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** 0.721 against 0.660 for program cost alone: +0.062 [+0.039, +0.086]
- **Failure rate:** About 28% of right and wrong pairs ranked the wrong way
- **Transfer:** Three later attempts on logic puzzles failed
- **Reproducibility:** Public code and verifier. Not reproduced by outsiders
- **Limitations:** Small effect, and voting did not pick better answers. People and AI agents still find the causes of failure.
- **Evidence:** [V14](https://github.com/cainstudio/cain42-superorganism-v14-answer-judgment/tree/faf571eca2d2f74e21138c6cf149da66007ca9fb)

### 18. Tool use and environmental interaction
**IMPLEMENTED.** Uses outside tools to complete tasks, and is stopped when not authorised.

- **Evaluation:** Attacks on the control layer
- **Baseline:** None
- **Test distribution:** 12 attacks chosen by us
- **Evaluator:** Internal. Code and tests were written by AI agents (Claude); a second scorer, where there is one, is the same AI model.
- **Result:** MCPGate blocked 12 of 12 attacks
- **Failure rate:** 0 of 12 in that test
- **Transfer:** Not tested on outside attack sets here
- **Reproducibility:** Public records. No outside security review
- **Limitations:** The control layer is tested. How well agents complete tool tasks is not.
- **Evidence:** [MCPGate](https://github.com/cainstudio/cain-42-mcpgate/tree/21e91b8cec4ba55513f9ff7a1ee65ad42057318d)

### 19. Multimodal capabilities
**OPEN.** Works with images, sound or video as well as text.

- **Limitations:** Nothing measured. CAIN's own engines work on text, numbers and grids.
- **Evidence:** -

### 20. Uncertainty and calibrated reasoning
**OPEN.** Gives confidence levels that match how often it is right.

- **Limitations:** Ranking answers is measured (see ability 17). Calibration is not.
- **Evidence:** -
