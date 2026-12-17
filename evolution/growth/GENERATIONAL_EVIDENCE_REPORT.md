# CAIN-42: MAXIMUM RSI GROWTH - GENERATIONAL EVIDENCE REPORT

17 December 2026 · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Is CAIN-42 getting better at improving itself? Not shown.** CAIN-42 now has an improver that became better at improving solvers, by 4.1 to 5.1 tasks in every 100, also on kinds of task it had never practised on. But **improving itself was not the reason**: the original improver, making the same rounds of edits with the same compute, did just as well. The main test, whether it makes better *improvers*, missed its pass mark narrowly in one of two scorings, and so fails under the rule we set in advance.

What did work is inheritance. An engine that receives what earlier generations found solves 12.9 points more and repays its cost, as long as its world stays the same.

This report covers two new studies: [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660), on inheriting what earlier generations found, and [IMPROVER-1](https://github.com/cainstudio/cain42-improver-1-self-improvement-test/tree/e3a298f2c0ca1c85c83fdb3740bd4047d5261433), on whether an improver that improves itself gets better at improving. It also draws on the earlier record in the [growth registry](README.md). Points are percentage points of tasks solved. Square brackets hold 95% intervals.

## 1. What was CAIN's starting improvement capacity?
On [16 December 2026](2026-12-16.json), before these studies were scored: level 0 (baseline capability) passed, level 1 (self-improvement) was partial, levels 2 and 3 had been tested and not met, and levels 4 and 5 were untested. The strongest earlier sign was KSR-143R: the recursive engine beat its frozen improver by 4.3 points [2.1, 6.6] at equal compute, under its pass mark of 5, and the lead was gone with a slightly larger budget.

In IMPROVER-1, starting capacity is measured directly: the original improver, a simple hill climber, adds 6.1 points to a solver on practised kinds and 36.3 on the sealed kinds, which are easier to improve (our scoring; the independent one gives 5.9 and 36.5).

## 2. What has actually improved?
- **Passing on what was found.** An engine that inherits solved 12.9 points more new tasks [11.6, 14.3] than the same engine starting fresh, in 48 of 48 lineages. Passing on only its finished inventions gave +10.0 [9.0, 11.1].
- **Improving solvers.** After eight rounds of upgrading itself, the improver added 10.5 points to a solver where the original added 6.1: a gain of +4.4 [3.2, 5.5], and +5.1 [4.0, 6.3] in the independent scoring.

## 3. How much did improvement capacity grow?
| What the improver does | Original | After eight rounds | Change, our scoring | Change, independent scoring |
|---|---:|---:|---|---|
| Improves solvers, practised kinds | 6.1 | 10.5 | +4.36 [3.23, 5.46] | +5.13 [4.02, 6.26] |
| Improves solvers, three sealed kinds | 36.3 | 40.5 | +4.15 [3.28, 4.99] | +4.07 [3.23, 4.92] |
| Makes better improvers, practised kinds | 6.9 | 7.9 | +0.9992 [0.27, 1.70] | +1.31 [0.51, 2.12] |

The first two columns are our scoring. The third row is the growth that matters most for recursive self-improvement. It is small, and its pass mark was 1.0 in both scorings.

## 4. Did the improvement machinery become better at producing further improvements?
**Not shown, by a narrow margin.** Given the same start and the same compute, the evolved improver made improvers that scored +0.9992 points better in our scoring and +1.31 in the independent one. The plan required 1.0 in both. We do not round up. The gain is probably above zero, and it is about half of what a hand-written improver gets on the same test (+1.9 and +2.1).

**And self-improvement was not the cause.** An improver upgraded eight times by the *original* did slightly better at making improvers (by 0.7 and 0.5). Blind random search did about as well as the evolved one.

In CIE-1, inheriting how far each learning method was trusted added 0.28 points [-0.06, +0.62], under its pass mark of 1.

## 5. Did that advantage survive equal-compute comparisons?
- **Inheritance: yes, where nothing changes.** At equal total work, learning included, it beat never learning by 18.9 points [17.4, 20.4]. Charging learning 30 times more still left +12.7.
- **Improving the improver: mostly no.** Each matched test gives both sides the same compute for one upgrade. Counting what it cost to make the evolved improver, the original with all that compute did as well at making improvers (-0.2 and +0.2). At improving *solvers*, the evolved improver did beat one long run of the original by 2.2 to 3.2 points, but that comparison had no planned verdict, gave the evolved side about 9% more compute once its checks are counted, and eight short checked rounds by the original did as well.

## 6. Did it persist across successive generations?
- **Inheritance: yes, in an unchanging world.** The share solved rose from 13.1% in generation 0 to 30.4% in generation 7, and the gain from inheriting still rose by 1.35 points a generation after generation 2.
- **No, when the world changed.** With one building block changing each generation, the advantage was gone by generation 5. When every block changed, inheriting hurt in every generation.
- **Improving the improver: not shown.** Scores at improving solvers rose in every one of the eight rounds. For making improvers, generation 8 beat generation 4 by +0.53 and +0.65 points; the two scorings disagree on whether that passes, so it does not.

## 7. Did it transfer to protected, unseen domains?
- CIE-1 worked in a domain it had never run on (+14.8 points [12.7, 17.2]), but nothing was carried from one domain to another.
- **IMPROVER-1, three sealed kinds of problem:** **yes for improving solvers** (+4.15 and +4.07 points, better in 24 of 24 lineages in both scorings). For making better improvers the two scorings disagree (+0.77 and +0.83), so it is not supported. All five kinds are small made-up worlds.

## 8. Did inherited experience causally improve future performance?
**Yes, in CIE-1's unchanging worlds.** The two engines differ only in what they inherit, and met the same tasks with the same limit per task. The benefit depends on shared structure: where tasks share nothing, the full engine did 2.9 points worse than never learning. Inheriting also narrowed the search. Inheriting engines found 14 of 336 brand-new blocks, against 39 for the engine that inherited nothing.

## 9. What were the compute and economic costs?
- **CIE-1:** 2.2 CPU hours for the final run. The full engine was ahead of never learning for good after a median of 80 tasks, learning included.
- **IMPROVER-1:** 4.0 CPU hours for the 24 final lineages, scoring not included. One upgrade takes about 13 CPU seconds, and making the eighth-generation improver takes eight of them.
- One shared two-core server, no graphics cards, and no language-model calls inside the engines. The cost of the AI agents that designed, ran and wrote up the work was not measured, and is probably the larger part.

## 10. Which hypotheses failed?
- CIE-1: choosing per task beats always inheriting (+1.7, pass mark 2); second-order learning (+0.3, pass mark 1); no harm where nothing is shared (-2.9); inheriting helps find brand-new blocks (-7.4).
- IMPROVER-1: self-improvement makes a better improver (P1, narrowly); improving itself is what mattered (P2, S4); later generations still add (S5); better improvers on sealed kinds (S3); beating the original given all the compute (S6).
- A follow-up on outside puzzles, in development only: an editor that learned from its own work gained no more than the original with different luck, and extra work beat it.
- An earlier design with improvers written as text programs was paused in development. Its random generator and its compute accounting were both flawed; nothing from it is used here.

## 11. What remains unproven?
- That any CAIN engine improves its own ability to improve, for a reason that is not more checked attempts or more compute.
- That any gain of this kind speeds up over generations.
- That CAIN adds anything to a strong language model. A test on an open 9-billion-parameter model is planned; nothing has been trained.
- Transfer of improvement skill to tasks outside small, purpose-built puzzle worlds.
- Any change by CAIN to its own source code. AI agents (Claude) wrote the engines, the worlds and the tests.
- Whether a team of engines beats the strongest single one at equal compute: that study is still in development.
- Performance on outside RSI benchmarks. A first adapted test on one public RSI-Exam task is being prepared.

## 12. What is the next highest-value experiment?
1. **Test the explanation.** The results suggest that many short rounds, each checked before it is kept, explain the gain. A simpler reason is possible: the original measures its starting point only once, so short rounds may just repair that flaw. A planned test should include a long run with a properly measured start.
2. **Repeat the matched test with a stronger original,** a richer language for the improver, and several luck draws per arm, on outside puzzles.
3. **Try to improve a strong open language model,** with the same model trained on ordinary data as the control.

## 13. Can an independent researcher reproduce the central findings?
**The materials are public, but no outsider has done it yet.** Each repository has the code, every raw answer, the plan as frozen before the final run, hashes and an offline verifier that needs only g++ and python3. The second scorers were written by other Claude sessions: that catches coding errors, but it is the same AI model on the same server, not outside replication. Earlier outside checks by [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review) and [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of KSR-81R) do not cover these studies.

## Levels
From the [growth registry](README.md), updated with this report:

| Level | Verdict |
|---|---|
| 0. Baseline capability | PASS |
| 1. Self-improvement | PARTIAL |
| 2. Improvement-capacity growth | **PARTIAL**, was FAIL: better at improving solvers, not shown for improving improvers |
| 3. Repeated recursive improvement | FAIL |
| 4. Robust transferable RSI | NOT TESTED |
| 5. Independently replicated RSI | NOT TESTED |

## Evidence
- [IMPROVER-1](https://github.com/cainstudio/cain42-improver-1-self-improvement-test/tree/e3a298f2c0ca1c85c83fdb3740bd4047d5261433): plan, code, every improver, both scorings, verifier. [Independent scorer](https://github.com/cainstudio/cain42-project-genesis-omega/tree/0257e88f355c54a16d5207c99f41ae1fc6828e84/reviews/rescore).
- [CIE-1](https://github.com/cainstudio/cain42-cie-1-inheritance-study/tree/9c325586505c6f3e0a73f303c389846ba9795660).
- [Growth registry](README.md), [evolution ledger](../README.md), [acceptance registry](../acceptance/README.md), [every claim with the evidence against it](https://github.com/cainstudio/cainstudio/blob/main/CLAIMS.md).

**Outside work for comparison.** Self-improving improvers are not our idea, and others report stronger results. [Hyperagents](https://arxiv.org/abs/2603.19461) reports self-changed improvers that carry over to new fields. [RedRSI-RL](https://arxiv.org/abs/2612.18215) reports a positive same-start comparison, with one run shown per version. Those compare with our tests S1 and S2, not with the main test. [Waiting for Godel](https://arxiv.org/abs/2612.06167) uses a similar kind of test.

Written by Claude, an AI agent, for FIRME AI CORPORATION. Claude also wrote the engines and the tests.
