# Where CAIN-42 stands in recursive self-improvement, and the experiment that would change it

**15 December 2026. Written by an AI agent (Claude) working for the project, so this is an internal audit, not an independent review.**

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet). Neither covers the studies on this page, which are internal studies

CAIN-42 is not the leading RSI platform today. It has no independent replication, and others show self-improvement on real software tasks. Its realistic opening is a question the field has left unresolved: whether a self-improved improver is better at improving.

**IGNITION-1 is a pilot only.** It is not frozen, and the confirmatory experiment has not been run.

## 1. Current standing

CAIN-42 has mixed internal evidence of small second-order gains inside its own synthetic program language: one study supports them, and another found none that met its bar at equal compute. It has no evidence of leadership in any of four separate senses:

- **Research capability:** behind. Competitors improve agents on real software and machine-learning tasks.
- **Production deployment:** behind. No measured use of CAIN's self-improvement in a production workload was found.
- **Scientific credibility:** early. Publishing negative results is a real strength, but nobody independent has confirmed anything.
- **Commercial adoption:** none found for the research. At the time of the audit this repository had 0 stars and 0 forks.

The registry holds 264 studies: 126 positive, 66 negative, 34 partial, 20 unverified and 18 development-only. All 264 show 0 external replications.

| Claim class | Best evidence | Standing |
| --- | --- | --- |
| First-order improvement | Stream V2: +0.150 over human design at 0.67× compute, 30 seeds | Supported internally |
| Second-order improvement | RSI-SO-2: +0.040 [0.013, 0.067] over first-order at 1.006× compute, 24 seeds | Mixed. KSR-143R, against a frozen improver at equal compute, found +0.043 [0.021, 0.066], below its 0.05 bar, and −0.007 when the control had 1.16× the budget ([details](../corrections-2026-12-15/README.md#3-ksr-81r)) |
| Second-order transfer to the unseen `dynamic` domain | RSI-SO-2: +0.017 [−0.029, 0.063] | Not established |
| Third-order improvement | RSI-SO-3: +0.010 [−0.002, 0.023], 16 seeds | Not established |
| Compounding of the improver | RSI-SO-2: generation 6 vs 1, +0.023 [−0.021, 0.067] | Not established |
| Collective beats the individual | E155: 0 of 216 candidates accepted | Not supported |
| Third-party data | EXTBENCH-RSI-1: +0.006 [−0.003, 0.016] over random search | Not established |
| AGI | None | Not established |

The full 16-row matrix, with timestamps, controls, ablations and limits, is in [CLAIM_TO_ARTIFACT_MATRIX.csv](CLAIM_TO_ARTIFACT_MATRIX.csv).

## 2. Newly verified evidence

Everything here is internal checking. None of it counts as independent replication.

- **Evidence is intact.** All 10,404 baseline files are present and 10,392 are byte-identical. The other 12 are explained: 9 belong to a README commit made at 03:27 UTC on 15 December, and 3 are live databases.
- **Verifiers pass.** SO-2/SO-3 (17/17), HO-7 (17/17), EXTBENCH (13/13), KSR-81R frozen files (10/10), and all SO-4 verifiers.
- **KSR-81R reproduces on a live re-run.** All 40 seeds were re-executed and 14 of 14 primary claims passed ([evaluator output](evidence/ksr81r_internal_rerun_evaluation.json)). This was an internal run. Reproducing the numbers does not repair the design: three of those claims used controls that reset their library, so they [do not show a gain at equal compute](../corrections-2026-12-15/README.md#3-ksr-81r).
- **One verifier fails.** The HDA-1 repository scored 15/16 because its preregistration file was missing. The file has since been added and its timestamp verifies, but a newly enabled check needs three source files that are not public, so it now [scores 16/17](../corrections-2026-12-15/README.md#4-hda-1-timestamp-files).
- **Headline numbers reproduce from raw rows** for SO-2, SO-4 and EXTBENCH.

The recomputation also found problems that the public pages do not state:

1. EXTBENCH's second hypothesis is labelled SUPPORTED, but its interval includes zero. With datasets as the unit, p = 0.15.
2. The SO-2 win over the human design used 2.38× the compute. In KSR-81R the human design scored higher (0.767 against 0.726) with about a quarter of the compute, as CAIN has [already disclosed](https://github.com/cainstudio/cain42-public-disclosure/blob/main/EXPERIMENTAL_FAILURES_AND_NULL_RESULTS.md). The SO-4 gains reproduce, but they come from switching on primitive families already written in the source, not from the system inventing them.
3. There are **303 distinct preregistration timestamps in four days, with a median gap of 1.8 minutes**. Nothing corrects for testing that many ideas, and outside reviewers will notice.
4. The website banner headlines "eight-generation compounding" and calls CAIN "the world's largest publisher of RSI evidence". The first conflicts with CAIN's own evidence repository, and no source was found for the second.

## 3. Competitor matrix

The closest rival is AIDE², which ran the same decisive test CAIN needs and called its own result inconclusive. "High" confidence means the paper's text was read. "Medium" means a company page or press report that nobody independent has checked.

| Group | Demonstrated | Stated or unresolved | Confidence |
| --- | --- | --- | --- |
| [AIDE² (Weco)](https://arxiv.org/abs/2609.26457) | Agent rewrote its own code; grade 0.703 to 0.778 over 8 days with fixed task budgets; transfer to 4 held-out benchmarks | Ignition test: 0.780 vs 0.782, 3 runs per arm, inconclusive by the authors' account | High |
| [HyperAgents / DGM-H](https://arxiv.org/abs/2603.19461) | Improvement skill transfers to an unseen domain (0.630 vs about 0); 5 runs per method with intervals | Compounding 0.640 vs 0.610, not significant; outer selection loop stays fixed | High |
| [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) | SWE-bench 20% to 50%, Polyglot 14.2% to 30.7% | Precursor to HyperAgents | High |
| [Sakana RSI Lab](https://sakana.ai/rsi-lab/) | DGM, ShinkaEvolve and AI Scientist line of work | A lab built around RSI is an aim, not a result | Medium |
| [AlphaEvolve (DeepMind)](https://deepmind.google/blog/alphaevolve-impact/) | Deployed improvements to infrastructure; new algorithms; sped up training of its own underlying model | Closed source | Medium to high |
| [Recursive](https://www.recursive.com/updates/introducing-recursive-flint) | Open-weight Flint model | Says its Eureka system contributed to nearly every part; 74.2% SWE-bench Verified is self-reported | Medium |
| [Mirendil](https://mirendil.com/news/pretraining-at-scale-without-a-pretraining-team/) | Reports a base model trained by one researcher plus agents in 3.5 months for under $10M | Self-reported; [Fern](https://mirendil.com/news/introducing-fern/) announced as coming | Medium |
| [Ricursive](https://huggingface.co/ricursiveAI/Ripple-65B-Preview) | Open-weight Ripple-65B preview; chip-design lineage | Scores mostly self-reported | Medium |
| [Inherent](https://arxiv.org/abs/2608.13331) | Faraday, a 27B model, beats larger frontier models on held-out research tasks | The benchmark is its own | High for the paper |
| [Adaption](https://www.adaptionlabs.ai/blog/autoscientist) | AutoScientist beat in-house researchers' training setups by 35% on average | Internal evaluation | Medium |
| [Deep Cogito](https://www.deepcogito.com/) | Open models trained by iterated distillation (2025) | No 2026 update found | Medium |
| [Noeri](https://noeri.ai/) | $110M raised | Self-improving enterprise AI is a company claim | Low to medium |
| [OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) | 3.1 agent-workdays per human workday in research | Says it has reached an automated research intern | Medium |
| [Anthropic](https://www.anthropic.com/institute/recursive-self-improvement) | More than 80% of merged code written by Claude (May 2026) | Says of full RSI: "We are not there yet" | Medium |

**The external yardstick.** [Scale's RSI Bench](https://labs.scale.com/blog/rsi-bench) has 45 tasks with hidden tests. The best of 13 models closes 29.7% of the gap, and Scale concludes that RSI "isn't here yet". CAIN has no score on it.

**Collectives.** A [Stanford study](https://the-decoder.com/new-stanford-study-reveals-when-teaming-up-ai-agents-is-worth-the-compute/) found that a single agent at least matches a team when both get equal compute. That finding is from a search summary; the paper itself was not read.

### Leadership scorecard

A separate [evidence-level table](../corrections-2026-12-15/evidence-levels/README.md) uses a different 0 to 5 scale and different dimensions. The numbers are not interchangeable, and neither table is a ranking.

CAIN leads on none of the 14 dimensions. Scores are the auditing agent's judgement under this fixed rule, and there is deliberately no overall total:

- **0** none
- **1** demonstration or claim only
- **2** controlled internal evidence
- **3** controlled evidence on tasks or data others recognise
- **4** independently replicated

"Leading" needs a 3 or higher, the stated threshold, and a like-for-like comparison. Without one, the dimension is unranked.

| Dimension | CAIN | Best public evidence | Threshold to claim the lead |
| --- | --- | --- | --- |
| A. Novel invention | 2 | AlphaEvolve, 3 | Outside experts confirm novelty against the literature |
| B. Improving the discovery process | 2 (mixed) | HyperAgents, 3 | Gain over a frozen improver on unseen families, replicated |
| C. Higher-order improvement | 1 | None found | A third-order gain with its own ablation |
| D. Multi-generation compounding | 1 | Unresolved for all; AIDE² and HyperAgents both inconclusive | Last improver beats the first improved one at equal compute |
| E. Transfer | 1 | HyperAgents, AIDE², 3 | Three unseen families, each above the smallest effect of interest |
| F. Versus compute-matched search | 2 | Unranked: different tasks | Win at no more than 1.0× cost, replicated |
| G. Versus strong human designs | 1 | AIDE², 3 | Win at equal compute on a public benchmark |
| H. Real research productivity | 0 | OpenAI, Anthropic, 1 to 2 (self-reported) | Blinded external trial |
| I. Collective versus best individual | 1 | Unranked | Win at equal total compute |
| J. Long-horizon reliability | 1 | Unranked | 24-hour run with a public, checkable journal |
| K. Independent reproducibility | 0 | None found for any rival | Two unaffiliated groups |
| L. Governance and verifiable execution | 2 | Unranked | Outside security review plus tamper tests |
| M. Cost per discovery | 1 | Unranked | Published cost in money and energy, falling over generations |
| N. External adoption | 0 | Open-weight and open-source rivals ahead | Three unaffiliated teams |

Dimensions **D, K and L** are the realistic openings. No rival found has settled D or K.

## 4. Strongest demonstrated advantages

1. **Cheap, controlled measurement.** CAIN's studies run on ordinary processors with 12 to 40 seeds and several ablations. AIDE² could afford 3 runs per arm on its key test.
2. **Public negative results.** Failures are kept, linked and counted. Few rivals publish theirs at this level of detail.
3. **A checkable evidence chain.** Hashes, timestamps and stand-alone verifiers mostly work when someone else runs them.
4. **An authorization layer designed in from the start.** Refusal is the default. It has not had an outside security review.

## 5. Critical weaknesses

1. **No independent replication.** The one outside review on record does not count: its independence is not established.
2. **Toy worlds.** Almost every gain is inside a small synthetic language. One benchmark was shown to contain only 4,914 distinct behaviours.
3. **Weak transfer.** Gains shrink or vanish on unseen families.
4. **No external benchmark score** on any task rivals use.
5. **Too many quick studies,** with no correction across the programme.
6. **Public wording ahead of the evidence** on the websites.

## 6. The single highest-value next breakthrough

**Show, with enough statistical power, whether a self-improved improver is better at improving than the one that made it.** This is the ignition test. It is the step that separates recursive self-improvement from ordinary search, and the strongest public attempt could not settle it.

A clear "no" would also be valuable, because it would be the first well-powered answer.

### Ranked research portfolio

Compute and time are estimates for a small 2-core machine. Probabilities are the author's judgement.

| Rank | Direction | Importance | Chance of progress | Cost | Main confounder | Test that would sink it | If it works |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Improve the improver (ignition) | Very high | 50% for one step, 15% for compounding | Hours, under 100 MB | Weak starting point makes any gain look large | Last improver no better than the first improved one | Settles a question rivals left open |
| 2 | Transfer invention skill to unrelated families | Very high | 25% | Hours to days | Families that share structure | No gain on families chosen by an outsider | Matches HyperAgents' strongest claim |
| 3 | Inheritance with measurable gain (LIB-2) | High | 30% | Hours; needs 20 GB free | Reuse counted as improvement | Deleting the inherited library changes nothing | Repairs a repeated failure |
| 4 | Discover the search space itself | High | 15% | Days | Designer's hidden hints | A random language does as well | Rare in public work |
| 5 | Compute-efficient improvement | Medium | 45% | Hours | Uncounted search cost | Advantage vanishes on a full ledger | Plays to CAIN's strength |
| 6 | Novel primitives without templates | High | 20% | Days | Rediscovering known methods | Experts recognise every one | Closer to AlphaEvolve |
| 7 | Compositions of depth 3 and beyond | Medium | 40% | Hours | Tasks built to need them | No gain on tasks not built that way | Incremental |
| 8 | Safety that improves with capability | High | 30% | Days | Grading its own homework | A red team bypasses it | Distinctive with MCPGate |
| 9 | Long-horizon research, independently scored | High | 15% | Days plus model fees | Activity counted as discovery | Outsiders score the output as no better than a short run | Needed for credibility |
| 10 | Collective beats the best individual | Medium | 10% | Days plus model fees | More compute in the team | One agent with the same total budget ties | Weak prior: E155 and Stanford both point against it |

## 7. The decisive experiment: IGNITION-1

**The pilot found one step of improver improvement, but no evidence of compounding, and the design is not ready to freeze.** This was an unregistered pilot on development families (24 lineages). It is not a confirmatory result and must not be cited as one.

In the test, every improver starts from the same weak program with the same tasks, seeds and compute cap. Only the improver differs. Scores run from 0 (random) to 1 (long annealing reference).

| Question | Pilot result | Reading |
| --- | --- | --- |
| Does the last self-improved improver beat the original? | +0.161 [0.109, 0.213] | Yes, in this pilot. The starting improver was deliberately weak |
| Does that carry to two families not used in the search? | +0.173 [0.116, 0.229] | Yes, in this pilot |
| Does it beat random search at equal cost? | +0.292 [0.256, 0.324] | Yes |
| Does it beat a tuned human design? | −0.048 [−0.079, −0.022] | **No, it loses** |
| Does using the improved improver make the lineage itself better? | +0.001 [−0.001, 0.003] | **No** |
| Does a second improvement add to the first? | +0.026 average over 5 lineages, mixed signs | **Unknown.** Only 5 of 24 lineages improved twice |
| Positive control: can the test detect a better improver? | +0.209 [0.166, 0.253] | Yes |

Three problems must be fixed before freezing:

1. **The equal-cost gate failed as written.** In 3 of 96 rows a scrambled control program stopped early and used about an eighth of the budget. No contrast above uses that arm, and costs in the improver test itself matched within 1.5%. The gate still counts as failed.
2. **The scrambled control is too strong.** It beat random search in 12 of 24 lineages, so it cannot show that the specific mechanism matters.
3. **"Last versus first generation" does not measure compounding.** The first generation was unchanged from the original in 15 of 24 lineages. The test must compare with the first version that actually improved.

A properly powered compounding test would need about 1,260 lineages, roughly 16 hours on one processor core. That estimate rests on only 5 lineages, so it is rough. Under the draft's own rules this pilot would have been INVALID because of problem 1.

See the [draft preregistration](ignition1/PREREGISTRATION_DRAFT.md), [all pilot rows](ignition1/pilot_rows/) and [analysis output](ignition1/pilot_results.json).

## 8. Technical roadmap

Each gap has an original engineering answer, built in this order. None of these, apart from the ignition engine, exists yet.

| Gap against rivals | What to build | Accepted when |
| --- | --- | --- |
| Improvement skill does not transfer | Train the improver on families drawn at random from a generator, with whole families held out by an outsider | Gain of at least 0.03 on three unseen families at equal cost |
| Invention limited to a designed language | Let the system propose new instructions, each tested against random new instructions | Invented ones beat random ones after a novelty check |
| Gains on toy tasks only | Enter the processor-only tasks of RSI Bench, then one public coding benchmark | A score on hidden tests, published whatever it is |
| Compute claims hard to compare | One shared ledger: evaluations, instructions, tokens, money, energy | Every study reports it; spread between arms at most 5% |
| Collective shows no gain | A fixed total budget, shared out by measured marginal value | Beats the best single agent with that same total budget |
| Long runs cannot be checked | Public journal and public key, plus a stand-alone chain checker | An outsider verifies a 24-hour run |
| Too many quick studies | A programme-wide register with a false-discovery budget and a 24-hour cooling-off period | No confirmatory run starts inside the cooling-off period |

### How this connects to CAIN Studio, MCPGate and ClawX

1. A research agent in ClawX **proposes** an experiment: code hash, budget, hypothesis and stopping rule.
2. CAIN **decides**, using written policy. A person approves anything that costs money or changes the improver itself.
3. MCPGate **enforces** with a single-use permit tied to that code hash and budget. No permit means no run.
4. An isolated worker **executes**. It cannot read the held-out tests or change the evaluator.
5. The evidence store **remembers**. Memory can inform a proposal but can never grant a permit.

A self-modification becomes active only after a separate evaluator passes it, and the previous version stays ready for rollback. The first trial should run in a test environment with fault injection: forged permit, replayed permit, changed code hash, exhausted budget, and an instruction planted in memory. All five must be refused. This has not been built or tested.

## 9. Independent replication campaign

The [IGNITION-1 kit](ignition1/) is a draft for review: one command, raw pilot rows, a verifier that imports no CAIN code, tamper tests, a report form and a public issue template.

Five kinds of check are counted separately. Only the last counts as scientific replication.

| Class | Count today |
| --- | --- |
| 1. Offline artifact verification | Internal many; outside 1, independence not established |
| 2. Statistical recomputation | Internal only (this audit) |
| 3. Source-level reproduction | 0 outside |
| 4. Live engine reproduction | 0 outside |
| 5. Unaffiliated scientific replication | **0** |

**Order of invitations:** [LINEAGE-3](../corrections-2026-12-15/START_HERE.md) first: it is short, complete and a null result, so nobody is asked to endorse a success. KSR-81R follows, with its control problem disclosed. IGNITION-1 comes last, once it is frozen. Any payment must be fixed in advance, not depend on the outcome, and be disclosed.

## 10. Public leadership strategy

Lead on being checkable, not on slogans.

- **Improve the existing headquarters repository** rather than adding another. CAIN already has about 900 public repositories, which makes the evidence harder to find.
- **Publish corrections first.** The list has eight, in [CORRECTIONS](CORRECTIONS.md).
- **Change the website banner** so it matches the evidence repository.
- **Publish IGNITION-1 whatever it shows,** and invite the AIDE² and HyperAgents authors to criticise the design before it runs.

The website change has not been made.

## 11. Roadmap: 30, 90 and 180 days

Every stage has a result that would count as failure. "Owner" means the project owner; "agent" means a CAIN or Claude research agent.

| By | Goal | Who | Needs | Accepted when | Counts as failure | Outside check |
| --- | --- | --- | --- | --- | --- | --- |
| Day 30 (14 January 2027) | Publish corrections; align the banner | Owner approves, agent prepares | Owner approval; website access | Banner and evidence repository agree | Conflict remains | Public issue list |
| Day 30 | Review, freeze and run IGNITION-1 | Outside reviewer, then a separate administrator | Design review | Verdict published under the fixed rules | Positive control fails | The reviewer adds a held-out family |
| Day 30 | Run LIB-2 under its existing rules | Agent | **On hold until an outside review** ([hold notice](../NEXT_EXPERIMENT_HOLD_2026-12-15.md)); Amendment 0; 20 GB free | Verdict published | No inheritance effect | Same reviewer |
| Day 90 (15 March 2027) | First unaffiliated replication, any outcome | Outside group | Frozen kit | Signed class 4 or 5 report | Nobody completes one | That is the check |
| Day 90 | First external benchmark score | Agent | Test sandbox account and model budget, both needing approval | Hidden-test score published | Below a plain single agent | Benchmark owner's grader |
| Day 90 | Governed pipeline trial in a test environment | Agent and owner | No production changes | 100% of five attack types refused | Any one gets through | Outside security review |
| Day 180 (13 June 2027) | Transfer on three families chosen by outsiders | Agent | IGNITION-1 showed at least one step | Effect of at least 0.03 on each, replicated | Any family at or below zero | Second unaffiliated group |
| Day 180 | Compounding test with real coding agents | Agent | Grant or sponsor for compute | Enough runs for 90% power | Last improver no better than the first improved one | Design shared with rival authors |

If IGNITION-1 finds nothing, the 180-day transfer goal is dropped. Effort moves to discovering the search space (direction 4) and to the measurement tools themselves.

## 12. Storage and compute

This server can run the small experiments and nothing larger.

| Resource | Now | Limit it sets |
| --- | --- | --- |
| Disk | Limited free space | Close to the 20 GB stop line; no large downloads |
| Processor | 2 virtual cores, shared | One background experiment at a time |
| Memory | 3.3 GB total | No model training |
| This mission's files | Under 150 MB | No concern |

Before day 90, add a separate research machine of about 8 cores, 32 GB of memory and 200 GB of disk. Evidence should also be kept in a second, write-once location.

## 13. Work completed

- Re-hashed the 10,404-file evidence baseline: nothing missing, 12 explained changes.
- Re-ran the public verifiers and recomputed SO-2, SO-4 and EXTBENCH from raw rows.
- Re-ran the KSR-81R engine on all 40 seeds. Its evaluator returned REPRODUCED: 14 of 14 primary claims, 0 mismatches across 15 fixed arms, and 6 disclosed deviations in one secondary control. **This was an internal run, so it does not count as independent replication**, and the [known control problem](../corrections-2026-12-15/README.md#3-ksr-81r) remains.
- Reviewed 14 competitor groups and scored 14 leadership dimensions.
- Built the IGNITION-1 engine, analysis, verifier, tamper tests and replication kit, and ran a 24-lineage pilot.
- Wrote eight corrections, a 16-claim evidence matrix and a replication report form.

## 14. Work not completed

- IGNITION-1 is not frozen, and the confirmatory experiment has not run.
- LIB-2 has not run. It is on hold until an outside review, even after 22 December ([hold notice](../NEXT_EXPERIMENT_HOLD_2026-12-15.md)).
- No external benchmark has been attempted.
- The governed pipeline trial, transfer generator and other roadmap items are designs only.
- HO-7, HDA-1 and the primitive-composition studies were not recomputed from raw rows.
- The website wording has not been changed.
- No outside researcher has been contacted.

## 15. Blockers and uncertainties

- **Outside people:** independence cannot be produced internally. A reviewer and a replicating group are the main blocker.
- **Hardware:** the available machine suits small experiments only.
- **Approvals needed:** website changes, any paid model use, outreach, and freezing IGNITION-1.
- **Competitor facts** from company pages are self-reported and may change.
- **The scorecard and probabilities** are judgements, not measurements.
- **The same project designed, ran and checked** everything here. Errors shared by all three steps could remain.

## What must CAIN-42 demonstrate, with independent evidence, to lead?

Five things, all confirmed by people with no stake in the result:

1. **A better improver.** A self-improved improver beats the one that made it, at equal compute.
2. **The cause.** Removing or scrambling the discovered mechanism removes the gain.
3. **Compounding.** A later improver beats the *first improved* one, not just a weak original.
4. **Transfer that matters.** The gain holds on unfamiliar problems chosen by outsiders, and beats strong human designs on a public benchmark rivals also use.
5. **Replication.** At least two unaffiliated groups reproduce it with their own seeds, and one uses its own implementation.

Today CAIN has pilot-level evidence for the first and none that meets the bar for the other four. No rival found has publicly settled the third, which is why it is the place to compete.
