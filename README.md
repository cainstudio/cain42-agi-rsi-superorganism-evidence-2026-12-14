# CAIN-42 — Public Research Headquarters

### Experimental AGI–RSI Research Superorganism · FIRME AI CORPORATION · evidence cutoff **December 14, 2026**

| AGI | RSI | LEVEL E | External reproductions (signed) | Independent scientific replications |
|:---:|:---:|:---:|:---:|:---:|
| **NOT ESTABLISHED** | **EXPERIMENTAL** | **NOT ESTABLISHED** | **1** (Darla Brown, frozen KSR-81R, [Zenodo 25246277](https://zenodo.org/records/25246277); run output not public yet) | **0** |

**AGENT PROPOSES → CAIN DECIDES → MCPGATE ENFORCES → SYSTEM EXECUTES → EVIDENCE REMEMBERS.**
**NO AUTHORIZATION → NO EXECUTION. NO EVIDENCE → NO CLAIM.**

"AGI–RSI superorganism" is the name of this research program and the goal it is working towards. It is **not** a classification that has been scientifically established. CAIN-42's own preregistered superorganism test (E155) did **not** meet its naming rule. That result is shown on this page, not hidden.

<!-- PINNED-EVIDENCE:BEGIN -->
## 📌 Pinned: newest CAIN-42 AGI–RSI superorganism evidence (16 December 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet)**

| Study | What it found | Commit |
|---|---|---|
| **[HIERCOMP-2: inverse-guided bidirectional discovery & causal library ablation](https://github.com/cainstudio/cain42-hiercomp-2-inverse-rsi)** | **3 of 10 planned tests supported** on 20 fresh seeds (`201..220`, 74,880 evals; 45,682 programs clean-room re-executed, 0 mismatches). On `BOOL4`, `G4_INV_HIER` beat unconfounded OE-ON `OE_EQ_LEDGER` by **+23.91pp** (52.6% vs 28.6%, 20/20 seeds, Holm p=0.00001) at **0.846× ops and 0.927× CPU**, beat `G1_INV_EQ_LEDGER` (inverse search without library) by **+23.39pp** at **0.985× ops and 0.999× CPU**, beat `RANDOM_LIB` (+25.47pp) and `HAND_BASELINE` (+4.79pp). Autonomous G1 unary-inverse expansion (`G1_INV`) beat `G0_OE` on **19/20 `REG8` seeds** (+4.69pp, 0.835× ops) and **20/20 `SEQ1D` seeds** (+4.11pp, 0.909× ops, 0.927× CPU; below +5pp bar), recovering `G6` by +9.3pp (`REG8`) and +4.4pp (`SEQ1D`) vs HIERCOMP-1, with transferred `w*` beating negated `w*` on unseen `REG8` (+1.35pp, 15+/2-, p=0.0012). **Honest failures:** 14-op library discovery still trailed `G1_INV_EQ_LEDGER` (`SEQ1D` -5.89pp) and Round-2 compounding remained flat (-0.21pp). **Separate check:** scores reproduce and 16,855 Boolean programs reran with 0 mismatches, but counting task families instead of seeds (stricter, unplanned), none of the ten tests passes after correction. Transfer did not beat the fair baseline, and a second round added nothing. | [`33013f0`](https://github.com/cainstudio/cain42-hiercomp-2-inverse-rsi/tree/33013f09d90c8bfe539893e081b22204faf7045a) |
| **[External reproduction by Darla Brown](https://github.com/cainstudio/cain-43-independent-reproduction/tree/main/external_reproductions/2026-12-15-darla-brown)** | **An outside person ran a CAIN engine and reports the same result.** On 15 December 2026 Darla Brown published a signed statement that they ran the frozen KSR-81R engine on their own Android device: 14 of 14 main checks reproduced, with 6 secondary differences disclosed. The signature is valid. The run logs and raw output are not public yet, so others cannot check the run itself. It covers KSR-81R only, not V6-V14, AGI or RSI. | [Zenodo 25246277](https://zenodo.org/records/25246277) |
| **[External review by Amanda](https://github.com/cainstudio/cain-42-external-review-ledger)** | **An outside reviewer ran the public checks and signed a PASS.** On 8 December 2026 Amanda (`1amanda-ctrl`) reported 165 offline checks passing across 100 public CAIN-42 repositories. The signature is valid. This was a paid review ($500), and independence is not established. It covers file integrity and published statistics, not whether the scientific claims are true. | [Signed report](https://github.com/cainstudio/cain-42-external-review-ledger/blob/main/ATTESTATION_1AMANDA_2026-12-08.json) |
| **[ONJOB-1: learning on the job works; the recursive loop does not add to it](https://github.com/cainstudio/cain42-onjob-1-learning-study)** | **3 of 4 planned tests supported; recursion reversed.** On 20 fresh seeds, learning from its own finished work which operations to try first solved more tasks with fewer operations: text +13.8 points, grids +12.7, number sequences (a new domain) +8.8. **The recursive loop gave no benefit:** -1.3 points [-2.4, -0.2] against the same learner taught by a solver that never improves. Learning can hurt when tasks share nothing (-5.0 on sequences). Synthetic tasks; first-order learning, not evidence of RSI. The plan was published first; all 270,000 results replayed with 0 mismatches. | [`41aee07`](https://github.com/cainstudio/cain42-onjob-1-learning-study/tree/41aee07f6873789cd6ab8fbb39165c4961b9e423) |
| **[Audit of MERT-2 and HIERCOMP-1: fair baselines](https://github.com/cainstudio/cain42-mert2-hiercomp-fair-baseline-audit)** | **1 of 8 planned tests supported.** On 20 fresh seeds, MERT-2 beat a fair baseline on logic circuits (19.4% vs 0.0%). Text showed no gain. Six other gains of 10 to 23 points missed the strict test, which counts task families. In MERT-2 the discovered algebra did the work: without the learned library it scored about the same, and better on arithmetic (67.5% vs 56.7%). Internal audit; the plan was published first. | [`f1c12b6`](https://github.com/cainstudio/cain42-mert2-hiercomp-fair-baseline-audit/tree/f1c12b6d1867b57b057078e0c44f5d31841ebdc7) |
| **[MERT-3: feedback needs plenty of practice](https://github.com/cainstudio/cain42-mert-3-feedback-study)** | **All 5 planned tests supported, but learning was not worth its cost.** On 100 new artificial worlds, learning from its own finds each round did not help with 80 practice tasks and did with 4,000 (+2.0 points), even at equal total practice work. Spending the practice work directly on the test beat it at every size, by 12 to 41 points. **Limits:** the gain over learning once was small (+0.63) and reversed in one of four search settings; the learner uses the same kind of table that generates the worlds. 130,665 saved answers were rerun blind by a second Claude session: 0 mismatches. | [`a659ba2`](https://github.com/cainstudio/cain42-mert-3-feedback-study/tree/a659ba261b917ee8dd82a37e8a5b4b5b9c7fd144) |
| **[MERT-3: two dropped ideas (development log)](https://github.com/cainstudio/cain42-mert3-dropped-ideas-devlog)** | **Neither recursive loop showed a clear gain, so both were dropped.** Building on its own finds did not clearly help CAIN-42 find more ways to undo operations (for example 179 without and 175 with feedback, and 162 and 164, over 40 worlds each), and it used more computing. Reusing discovered laws made finding laws cheaper but barely helped solve tasks. Unplanned development screens, not a confirmed result. | [`5a2a4a2`](https://github.com/cainstudio/cain42-mert3-dropped-ideas-devlog/tree/5a2a4a28e494dae243e027406c82e6c90b4cc9a8) |
| **[RSE-2: why better search does not solve LogicCirc](https://github.com/cainstudio/cain42-rse-2-logiccirc-study)** | **Negative result.** On ten seeds, a new bit-packed search solved no more logic puzzles than the baseline (9.1% against 9.3%) at twice the operations, and a new evaluator did not choose better. A simple rule carried over to grid puzzles made them worse (-3.2 points). **Follow-up:** each puzzle shows 8 of 16 truth-table rows, so 256 circuits fit. With ten times the search budget the right one is among the candidates in 62% of puzzles, but simple rules pick it in only 9% to 16%. (Corrected 16 December: an earlier version blamed missing information alone and gave 12.1% as the limit.) **Limits:** exploratory, because the plan was not published beforehand, and 24 puzzles repeat in every seed. All 3,080 rows were rerun with 0 differences. | [`bf65179`](https://github.com/cainstudio/cain42-rse-2-logiccirc-study/tree/bf65179b48d4c3b026db62f8864e1bd8afb9b75e) |
| **[MERT-2: working backwards through two-input operations](https://github.com/cainstudio/cain42-mert2-targetpool-meta-rsi)** | Reports 7 of 10 planned tests supported. Its new step beat V13 on logic circuits (+12.8 points) and on a new arithmetic domain (+9.3), with fewer operations. **Caution:** the text and grid gains over "equal-ledger" search (+37.0, +15.0) use a baseline with duplicate removal switched off, the weakness found in the V13 audit. Reported by its own authors. **Fresh-seed audit:** only the logic gain over a fair baseline passed; its leads over V13 (+13.5 on logic, +13.5 on arithmetic) did not pass. | [`c05eb42`](https://github.com/cainstudio/cain42-mert2-targetpool-meta-rsi/tree/c05eb42c913139d547ba1d00f4b3af91d236cee2) |
| **[HIERCOMP-1: layered composition](https://github.com/cainstudio/cain42-hiercomp-1-rsi-study)** | Reports 2 of 10 planned tests supported: +22.0 points on Boolean circuits over a baseline that does remove duplicates. **Extra improvement rounds added nothing**, and transfer to two other domains got worse (-9.0, -4.4). Reported by its own authors. First audit checks: two of its seeds reran exactly, and one round of learning gave the same gain as the full system (51.9% vs 52.0%). **Fresh-seed audit:** the gain repeated in size (+22.1; one round alone +22.8) but missed the stricter planned test (corrected p 0.074). | [`6a0481f`](https://github.com/cainstudio/cain42-hiercomp-1-rsi-study/tree/6a0481f832084af1dd938244137eeb03c1c16698) |
| **[Learning on the job (development log)](https://github.com/cainstudio/cain42-learning-on-the-job-devlog)** | **Development only, not confirmed.** Learning which operations to try first, from its own finished work, beat never learning in all 8 final pilot worlds with shared structure (51.8% vs 35.7%). Fixes meant to make the recursive loop pay off did not help. Evolving the learning rule itself (META-1) showed no useful room above the human-set rule. | [`08f0b87`](https://github.com/cainstudio/cain42-learning-on-the-job-devlog/tree/08f0b87b51d1fa4317eb1e9935fef6e548a98afa) |
| **[V14: can it judge its own answers?](https://github.com/cainstudio/cain42-superorganism-v14-answer-judgment)** | **1 of 2 planned tests supported.** Combining program cost with agreement among its own programs tells right from wrong answers better than cost alone (0.721 vs 0.660, where 0.5 is guessing; 2,390 fresh answers). Answering only its most confident 80% raised accuracy from 83.5% to 88.2%. Agreement alone was no better than cost, and voting did not pick better answers. It solves no extra tasks and is not evidence of RSI. Small development test; the plan was published first. | [`7eedf33`](https://github.com/cainstudio/cain42-superorganism-v14-answer-judgment/tree/7eedf33f617e23ba99cdad27ab6e7866afda8f6c) |
| **[V13: discovery and transfer](https://github.com/cainstudio/cain42-superorganism-v13-meta-eval-transfer)** | 6 of 10 planned tests supported, including transfer to a new grid domain (+12.5 points over its equal-budget baseline). **Caution:** on text tasks, the starting engine with only duplicate removal switched on scored 71.3%, level with the "improved discovery" version (71.1%). A second round of improvement added nothing (-0.4 points). | [`eee366c`](https://github.com/cainstudio/cain42-superorganism-v13-meta-eval-transfer/tree/eee366c47666021ece27d2cb41dc7fd4a20f13c2) |
| **[V13 audit: fair baselines](https://github.com/cainstudio/cain42-v13-fair-baseline-audit)** | Rerun on fresh seeds against a baseline that also removes duplicates. **Text gains not supported.** The grid gain held under V13's budget rule (+8.8 points) but **not at equal total operations** (-6.9, interval -14.8 to +1.0; exploratory). Learning did make each search cheaper, but did not repay its own cost on these tests. Internal check, not an external replication. | [`95d75af`](https://github.com/cainstudio/cain42-v13-fair-baseline-audit/tree/95d75af94bf165b31ccba802376c7f435ff6c865) |
| **[V12: recursion helps, then levels off](https://github.com/cainstudio/cain42-superorganism-v12-compounding-study)** | **2 of 3 planned tests supported.** On 15,000 sealed list tasks, letting each new version teach the next beat improving once by 1.06 tasks per 100 (10 of 10 lineages). Going on past generation 3 added nothing measurable (+0.07, not supported). **Limits:** the starting engine, given the same practice compute directly, solved more (43.3% against 41.8%) with about twice as many wrong answers, and a handwritten library also did better. All 124,470 answers were rerun by a second Claude session: 0 mismatches. | [`76043cc`](https://github.com/cainstudio/cain42-superorganism-v12-compounding-study/tree/76043cc1d42374fe90bf3925e10769ecaa94a9fb) |
| **[SEQREC-1: repeated self-training beat training once](https://github.com/cainstudio/cain42-seqrec-1-self-training)** | **Main claim supported; 8 of 9 planned tests.** On 73,324 sealed OEIS number sequences, seven self-training updates scored 43% higher than one at equal steps, and 28% higher than one given 1.4 times the steps (10 of 10 seeds in both). Seven against three was only +6.8%: not supported. **Limits:** the single update came early, and a better-timed one was not tested. This is repeated self-training with a fixed learning rule, not an improver improving itself. The best version still solved only 2.8% of the sequences. All 240,609 answers were rerun blind by a second Claude session: 0 mismatches. | [`0e8417b`](https://github.com/cainstudio/cain42-seqrec-1-self-training/tree/0e8417b7bbc600c47eed68a15fb863c5b93e0cb4) |
| **[V11 unseen test and CAIN-42 MAX](https://github.com/cainstudio/cain42-superorganism-v11-unseen-test)** | Solved 195 of 217 outsider-written tasks; the previous engine solved 188. **Gain not supported** (0 of 3 planned tests), at about 1/34 of the CPU time. | [`060fc78`](https://github.com/cainstudio/cain42-superorganism-v11-unseen-test/tree/060fc78ea425c68473a560d32f2604beb3844036) |
| **[ASCENT-1: does discovery compound?](https://github.com/cainstudio/cain42-ascent-1-frozen-study)** | **No meaningful gain** from extra feedback rounds. What the guide learned did help (+3.8 points at the larger budget). | [`3b09b10`](https://github.com/cainstudio/cain42-ascent-1-frozen-study/tree/3b09b1064665883a15033edda5622bf4aedb9437) |
| **[V10: equal-time test](https://github.com/cainstudio/cain42-superorganism-v10-equal-time-study)** | Search clues made the engine **worse** once their time was counted. | [`b37c0b7`](https://github.com/cainstudio/cain42-superorganism-v10-equal-time-study/tree/b37c0b73eda359b5b8b89ee6157f4aadc26c00f7) |
| **[V9: clue selection](https://github.com/cainstudio/cain42-superorganism-v9-clue-invention-evolution)** | Beat its predecessor by 9.0 points, but the [control study](https://github.com/cainstudio/cain42-v9-control-study) showed **random clues did about as well**. | [`4eed6bf`](https://github.com/cainstudio/cain42-superorganism-v9-clue-invention-evolution/tree/4eed6bf6c15febcd7add775a7b6d315e548e7d00) |
| **[V8: self-taught search guide](https://github.com/cainstudio/cain42-superorganism-v8-autonomous-scientific-evolution)** | +4.2 points on our own synthetic tasks. **No transfer** to outsider tasks, and improving the improver did not help. | [`8b45913`](https://github.com/cainstudio/cain42-superorganism-v8-autonomous-scientific-evolution/tree/8b45913edc0bbac47f8aa931ae94c5808173cc4a) |

All of these are internal studies. Compounding self-improvement has not been established. Repeated self-training beat a single early update in SEQREC-1, but ONJOB-1, HIERCOMP-1 and HIERCOMP-2 found no benefit from feedback or extra rounds. V12 found a small gain that levelled off after generation 3. In MERT-3 feedback helped only with plenty of practice tasks, and lost to spending the same work directly on the test.
<!-- PINNED-EVIDENCE:END -->

---

> ## Central evidence hub
> **Start with [AGI_RSI_EVIDENCE_HUB.md](https://github.com/cainstudio/cain42-agi-rsi-evidence-2026-12-14/blob/main/AGI_RSI_EVIDENCE_HUB.md)** for a single GitHub entry point to the public research HQ, audit snapshot, decisive study families, negative results, reproduction kits, and verifiers.
>
> **[CAIN-42 MERT-2 — Binary-Inverse Meet-in-the-Middle & 4-Domain Transfer (16 Dec 2026)](https://github.com/cainstudio/cain42-mert2-targetpool-meta-rsi)** (commit `c05eb42`, advancing from V13 `eee366c`): Frozen 20-seed 4-domain study (`30,600` evals, seeds `201..220`). **7/10 preregistered primary hypotheses SUPPORTED**: `StrEditDSL` `+36.97pp` vs equal-ledger plain (`0.984×` ops, `1.002×` CPU, `20+/0-`) and `+11.33pp` vs `HAND`; autonomous binary cancellative inverses (`XOR↔XOR`, `add↔sub`) beat frozen V13 by **`+12.84pp`** on `LogicCircDSL` (`0.473×` ops, `0.515×` CPU; `+14.77pp` vs `HAND` at `0.433×` ops) and **`+9.32pp`** on blind `ModArithDSL` (`0.853×` ops, `0.697×` CPU; `+17.50pp` vs `HAND` at `0.985×` ops); blind `Grid2DDSL` `+15.01pp` vs equal-ledger. **3/10 NOT SUPPORTED**: H5 Meta-Evaluator transfer null (`−0.23pp`), H6 G5 meta-scheduler null on `LogicCircDSL` (`+0.34pp`; regressed on `StrEditDSL`/`ModArithDSL`), H8 `Grid2DDSL` vs V13 null (`−0.11pp`). `8/8` offline verify, `28/28` adversarial, `8/8` tamper. Internal study.
>
> **[Superorganism V13 — Algebraic Discovery, Improved Search & Zero-Shot Transfer (16 Dec 2026, latest)](https://github.com/cainstudio/cain42-superorganism-v13-meta-eval-transfer)** (commit `eee366c`): Frozen 20-seed 3-domain G0→G6 study (`27,004` evals across `StrEditDSL`, unseen `Grid2DDSL`, and unseen `LogicCircDSL`). **6/10 preregistered primary hypotheses SUPPORTED**: improved discovery beat naive flat libraries (`+15.77pp`, Holm `p=0.00008`, `0.893×` ops, `0.879×` CPU), frozen human baseline (`+9.65pp`, `p=0.00031`), and equal-ledger plain search (`+19.77pp`, `20+/0-`); zero-shot transfer to 2D spatial grids rediscovered Dihedral D4 inverses and beat equal-ledger plain (`+12.50pp`, `20+/0-`) & random (`+15.00pp`, `20+/0-`). **4/10 NOT SUPPORTED**: H1 missed `1.05×` CPU cap (`1.080×` at `0.998×` ops), H6 Round-2 compounding null (`−0.37pp`), H9 `LogicCircDSL` below 5pp bar (`+3.75pp`, `p=0.00146`), H10 Meta-Evaluator transfer null (`+0.00pp`). `8/8` offline verify, `26/26` adversarial, `8/8` tamper. Internal study.
>
> **[V11 unseen test and CAIN-42 MAX (15 Dec 2026)](https://github.com/cainstudio/cain42-superorganism-v11-unseen-test)**: New engine solved 195 of 217 outsider-written tasks it was not built on; the previous engine solved 188. The planned gain was **not supported** (+3.2 points, interval -1.4 to +9.8), though V11 used about 1/34 of the CPU time. Designed by an AI agent, not evolved by CAIN-42. Includes CAIN-42 MAX: 148 of 250 practice tasks at full compute, and more feedback rounds did not help. Internal.
>
> **[Superorganism V10 (15 Dec 2026)](https://github.com/cainstudio/cain42-superorganism-v10-equal-time-study)**: With clue scoring counted as time, **search clues made the engine worse**: at about 60 ms per task, best-first search with no clues solved 83.1% and V9's selected clues 74.0% (fresh synthetic tasks). More search beats clues here. Internal development evidence.
>
> **[Superorganism V9 (15 Dec 2026)](https://github.com/cainstudio/cain42-superorganism-v9-clue-invention-evolution)**: V9 beat G3, the engine it builds on, by 9.0 points (14,080 evaluations, 4 small synthetic languages), and the gain replicated on fresh seeds. **Clue selection does not explain it**: random clues did about as well, and G3 with 2.5x the budget solved far more (69.1% against 54.8%). The two-stage gate did not help. Builds on the [V8 best-first branch](https://github.com/cainstudio/cain42-superorganism-v8-rep-bestfirst-evolution). Internal development evidence.
>
> **[V9 control study (15 Dec 2026)](https://github.com/cainstudio/cain42-v9-control-study)**: Frozen controls for V9 on 20 fresh seed batches: random clues, no clues, V8's human clues and a larger budget. Internal, not an external replication.
>
> **[Superorganism V8, release 2 (15 Dec 2026)](https://github.com/cainstudio/cain42-superorganism-v8-autonomous-scientific-evolution)**: A search that teaches itself where to look beat the strongest handwritten baseline by +0.042 [0.030, 0.055] at an equal operation budget (3 synthetic domains, 34,560 evaluations, 4 of 4 preregistered tests). One long self-improvement run gave no significant gain (+0.009). Final results: improving the improver did not help (−0.002), and the gain did not carry over to tasks written outside the project. Internal development evidence.
>
> **[Audit of V6 and V7 (15 Dec 2026)](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15)**: **Correction: V7 passed 4 of 18 primary tests, not 9, and 1 of 6 in bit vectors, not 5 of 6** ([notice](https://github.com/cainstudio/cain42-superorganism-v7-recursive-evolution/blob/main/CORRECTION_2026-12-15.md)). V6 results reproduce. Includes a census of 911 public repositories.
>
> **[ASCENT-1 frozen study (15 Dec 2026)](https://github.com/cainstudio/cain42-ascent-1-frozen-study)**: Frozen plan, code and outside timestamp, published before the results. Does discovery gain from its own discoveries when compute is fixed? Result: further feedback rounds gave no meaningful gain; invented operators and a learned guide beat plain search.
>
> **Tools**: [Fast synthesis engine](https://github.com/cainstudio/cain42-fast-synthesis-engine) · [Governance attack suite](https://github.com/cainstudio/cain42-governance-attack-suite) · [Exact statistics](https://github.com/cainstudio/cain42-exact-statistics)
>
> **Superorganism V7 — Maximum Recursive Evolution (NEWEST, 15 December 2026, additive post-cutoff release):** [cain42-superorganism-v7-recursive-evolution](https://github.com/cainstudio/cain42-superorganism-v7-recursive-evolution) — independent V6 reproduction (`15540aab`, `24/26` bit-exact, `PYTHONHASHSEED` fixed), 9-role governed organism, 12-seed 14-arm 3-domain G0→G5 study (**18,144 held-out dev evals** across `StringCipherDSL`, `BitvectorAlgebraDSL`, and unseen `GraphStateDSL`; 36/36 SHA-256 checkpoints intact; fixes V6 bitvector regression with `5/6` primary PASS (**corrected to `1/6`**, [notice](https://github.com/cainstudio/cain42-superorganism-v7-recursive-evolution/blob/main/CORRECTION_2026-12-15.md)), `G2 +0.0463` at `0.949×` ops, `G3 > V6 +0.0231` at `0.901×` ops; transfers cold-start to `GraphStateDSL` with `G3 +0.0486` & `G4 +0.0509` Holm `p=0.044` over `HAND`; honest G4/G5 plateau, null planner, and `H4` ops-cap misses preserved), 20/20 adversarial suite, 8/8 offline verifier & 7/7 tamper suite. Zero protected datasets accessed; LIB-2 on hold.
>
> **Superorganism V6 — Maximum Bounded Evolution (15 December 2026, additive post-cutoff release):** [cain42-superorganism-v6-maximum-evolution-2026-12-15](https://github.com/cainstudio/cain42-superorganism-v6-maximum-evolution-2026-12-15) — complete 911-repo GitHub census, Darla Brown forensic scope (`10.5281/zenodo.25246277`), fail-closed resource governor, 7-role governed organism, 16-seed 13-arm 2-domain G0→G3 study (9,984 held-out dev evals; G1 `+0.31/+0.36` at `0.75×/0.85×` ops; G2 algebraic laws & `17/17` R2 recursion; G3 bitvector regression `-0.0521` honestly preserved & caught `11/16` by rollback gate), DISCOP-2 bridge (`+0.0417` vs `B_HAND`, `0/8` losses), 17/17 adversarial suite, 8/8 offline verifier & 7/7 tamper suite. Zero protected datasets accessed; LIB-2 on hold.
>
> **External KSR-81R Live Reproduction Attestation (15 December 2026, Class D — post-cutoff additive update):** Independent researcher **Darla Brown** published a signed Ed25519 live-engine reproduction of the frozen KSR-81R kit ([Zenodo `10.5281/zenodo.25246277`](https://zenodo.org/records/25246277) · [verification record](https://github.com/cainstudio/cain-43-independent-reproduction/tree/main/external_reproductions/2026-12-15-darla-brown)): **`REPRODUCED`** (`14/14` primary, `2/2` structural, `0` determinism mismatches over 40 seeds, `6` disclosed secondary null-control deviations; Android/Termux `aarch64`, `775.1 s`; `attestation/verify_attestation.py` **11/11 PASS** and digest cross-checks match; raw seed bundle, `EVALUATION.json`, logs, and `termux_patch.diff` are pending upload to Zenodo `25246277`). Together with an earlier unsigned reported Termux re-run ([2026-12-11](https://github.com/cainstudio/cain-43-independent-reproduction/tree/main/reported_runs/2026-12-11)) and Amanda's scoped offline review ([2026-12-07](https://github.com/cainstudio/cain-43-independent-reproduction/blob/main/STATUS.json)), this updates Class D frozen-engine reproduction evidence (and preserving the 15 Dec 2026 KSR-143R equal-compute correction). See [INDEPENDENT_REPLICATION.md](INDEPENDENT_REPLICATION.md).
>
> **NEWEST (15 December 2026) — [DISCOP-2 Successor Qualification Record](https://github.com/cainstudio/cain42-discop2-successor-qualification):** Forensic DISCOP-1 numerical reconciliation, autonomous injectivity-probed & exactness-screened inverse synthesis, genuine recursive Round-2 synthesis (`8.00` vs `6.08` `K_NO_REGS` $p_1=0.0002$ and `6.58` `M_NONREC` $p_1=0.0010$ across 12/12 frozen Phase-II validation seeds; `24/26` R2 inverses directly used R1 regressions), actual full-ledger spent-ops parity (`0.923×` vs `A_PLAIN`, `0.997×` vs `B_HAND`), pre-launch Sectigo RFC-3161 TSA (`14:51:16 GMT < exec start`), 7/7 tamper suite pass, and Phase-III preregistration draft (`Gates A/C: PASSED`, `B/D/F/H: PARTIAL`, `E/G: NOT STARTED`). Protected Phase-III execution STOPPED pending authorization.
>
> **Historical DISCOP-1 (15 December 2026) — [DISCOP-1 Autonomous Discovery Qualification Record](https://github.com/cainstudio/cain42-discop1-qualification):** Frozen 24-seed development pilot (28,080 evals), 20-arm causal ablation matrix, 4-seed standard-library learning failure diagnosis, 500-sample operator provenance & exactness audit, offline verifier (`verify_offline.py`), and Gate A–H ledger (`A/B/C/H: PARTIAL`, `D/F: FAILED`, `E/G: NOT STARTED`). LIB-2 remains strictly on hold.
>
> Current **RSI leadership qualification: NOT ACHIEVED** ([eight-gate matrix](https://github.com/cainstudio/cain42-agi-rsi-evidence-2026-12-14/blob/main/qualification-2026-12-15/README.md)). Negative and null results stay beside positive results.

This repository is the first single place where the whole CAIN-42 research record, up to the December 14, 2026 cutoff, can be read, checked and challenged. It is built from the original artifacts:

- **249 sealed RSI study packages** from the private research monorepo, 3,704 files in total. 195 of them were never listed in the public master index, and only 27 had been published anywhere before (20 on Hugging Face, 7 through GitHub repositories). **222 are published here for the first time.**
- The public **E-line** studies (E124 to E155).
- The HDA-1, Stream V2 and RSI-SO missions.
- An audit of **910 public repositories**.

Every number on this page links to the package that produced it.

> **Corrections, 15 December 2026.** KSR-81R shows no second-order gain at equal compute, EXTBENCH-RSI-1 H2 is inconclusive, and the 22 unpassed bundle checks are explained. In RSI-SO-2 to RSI-HO-10, a fixed engine with every supplied option on matches or beats the recursive system at lower cost ([ninth correction](corrections-2026-12-15/all-options-on/README.md)). [Read them](corrections-2026-12-15/README.md). Want to test us? [Start here](corrections-2026-12-15/START_HERE.md).

## Navigate

| | Section | What you will find |
|---|---|---|
| 🧬 | [**Inside the superorganism**](ARCHITECTURE.md) | Architecture, components (with source-code references) and how CAIN, MCPGate and ClawX divide the work. See also [SYSTEM_COMPONENTS](SYSTEM_COMPONENTS.md) |
| 🔁 | [**RSI laboratory: improving the improver**](RSI_RESEARCH.md) | First-order to second-order to inheritance to compounding, each stage with its strongest control. See also the [causality matrix](RSI_CAUSALITY_MATRIX.md) and [generational evolution](GENERATIONAL_EVOLUTION.md) |
| 💡 | [**Invention registry**](INVENTION_REGISTRY.md) | Primitives and mechanisms graded by how they were found, not by how they were described |
| 🔭 | [**Research observatory**](RESEARCH_REGISTRY.md) | All 264 registry rows as [CSV](EXPERIMENT_REGISTRY.csv) and [JSON](EXPERIMENT_REGISTRY.json); [timeline](RESEARCH_TIMELINE.md); an interactive [dashboard](docs/index.html) |
| 🛰️ | [**Frontier: December 14, 2026**](FRONTIER_2026-12-14.md) | The 12-hour mission, E153, E154 and E155, each checked against its own records |
| ⚙️ | [**Autonomous operations**](SUPERORGANISM_OPERATIONS.md) | A real proposal → review → evaluation → decision trace; also [autonomous research](AUTONOMOUS_RESEARCH.md) and [long-horizon runs](LONG_HORIZON_RESEARCH.md) |
| 🗄️ | [**Evidence vault**](vault/) | The 249 original packages, with [MANIFEST.sha256](MANIFEST.sha256), [the verifier](verifier/) and the [reproduction guide](REPRODUCTION_GUIDE.md) |
| 🧪 | [**Leadership audit, 15 December 2026**](leadership-2026-12-15/README.md) | Where CAIN-42 stands against other groups (not leading), eight [corrections](leadership-2026-12-15/CORRECTIONS.md), and the draft [IGNITION-1](leadership-2026-12-15/ignition1/) experiment |
| ❌ | [**Negative results**](NEGATIVE_RESULTS.md) | 64 not-supported or null results, kept and linked. Development-only results are in [DEVELOPMENT_RESULTS](DEVELOPMENT_RESULTS.md) |
| 🧭 | [**Scientific roadmap**](FINAL_REPORT.md) | The final scientific report, [limitations](SCIENTIFIC_LIMITATIONS.md) and the [preregistered next experiment](NEXT_EXPERIMENT_PREREGISTRATION.md), [on hold until an outside review](NEXT_EXPERIMENT_HOLD_2026-12-15.md) |

## What has actually been built

- **A research engine that runs experiments, tests them and records them.** There are 249 sealed study packages in 3 days (Dec 12–14):
  - 192 include a preregistration file.
  - 188 carry RFC-3161 timestamps from a public time-stamping authority.
  - 198 ship their own offline verifier.

  ![cadence](figures/vault_cadence.svg)

- **A governance layer that is in the code, not just in the slogan.** `clawx/__init__.py` states the doctrine word for word:
  - ClawX "never implements its own allow/deny logic".
  - Every action goes through `clawx.cain_boundary.propose_action` into `cain.guard`.
  - The MCPGate guard stack is "restriction-only": a later stage can never allow what an earlier stage refused.

  See [ARCHITECTURE.md](ARCHITECTURE.md).

- **Measured first-order gains on constructed benchmarks.** These are internal results:
  - Stream V2 solves **0.9789 vs 0.8289** for the human-designed search (**+0.150**, 95% CI [+0.131, +0.169]). It used **0.673×** the human design's compute, over 30 untouched seeds.

  ![stream v2](figures/stream_v2.svg)

- **Partially supported second-order RSI:**
  - In RSI-SO-2, 3 of 4 preregistered endpoints passed.
  - The full recursive system beat its first-order twin by **+0.040** (95% CI [+0.011, +0.070]) at **1.006×** compute.
  - It beat a compute-matched search by **+0.129** while using **0.81×** the compute.
  - **Generational compounding was not established:** G6 − G1 = +0.023, and the CI crosses 0.

  ![rsi-so-2](figures/rsi_so2_arms.svg)

## What every result looks like, failures included

![outcomes](figures/registry_outcomes_by_category.svg)

Of the 261 registry rows dated on or before the cutoff:

| Supported / positive | Partial | Not supported / null | Development only | No verdict extracted |
|---:|---:|---:|---:|---:|
| 126 | 34 | 64 | 17 | 20 |

The "no verdict extracted" packages are mostly reproduction kits, audits and protocol documents. Each row keeps the package's original verdict string next to the status the audit assigned ([method](RESEARCH_REGISTRY.md#how-statuses-were-assigned)).

## The December 14 frontier, in one table

| Claim on the public evidence page | What the original records show | Status |
|---|---|---|
| 12-hour mission: 2,142 cycles, 2,136 useful, 214 signed checkpoints, 327 memory facts | The run is **E124, 2026-11-20 16:29Z → 11-21 04:30Z**. The "measured 2026-12-15" date on the page is when the page was generated. The 2,142 cycles draw on **312 distinct task specs**. A cycle counts as "useful" if any of its 5 sealed examples is right. The journal itself is not published, and the live bundle's own `VERIFY.py` **fails** (a missing key file and 2 changed hashes). | UNVERIFIED |
| E153: 216 model-written code candidates | A live development feed timestamped 2026-12-15T02:10Z, which is after the cutoff. The candidate rows are not published, and the sealed confirmation is pending. | DEVELOPMENT ONLY |
| E154: model-assisted research workforce | 23 Claude requests and 20 literature sources verified by search **and** fetch. All 6 directions were sent back for **REVISE**. The auditor flagged 11 of 59 cited numbers as unsupported. | VERIFIED INTEGRITY (the audit re-ran the verifier: PASS) |
| E155: superorganism criterion | **NAME_RULE_NOT_MET.** Every decisive contrast was NOT_TESTABLE because the selected colony system was the same researcher as the single lineage. 216 candidates, **0 accepted**, **0 mechanism exchanges**. | NOT SUPPORTED (verifier PASS) |

Details: [FRONTIER_2026-12-14.md](FRONTIER_2026-12-14.md).

## Verify it yourself

```bash
git clone https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14
cd cain42-agi-rsi-superorganism-evidence-2026-12-14
python3 verifier/verify_showcase.py                 # every file hash, registry consistency, status-line checks (stdlib only)
python3 verifier/tamper_test.py                     # shows the verifier catches modified, deleted and added files
# full raw rows (115 files, ~18 MB compressed) are a release asset:
python3 verifier/verify_showcase.py --large cain42-vault-large-raw-rows-2026-12-14.tar.gz
```

**The audit also re-ran every package's own verifier on a clean copy:** 90 PASS, 93 not standalone (they need private CAIN source that isn't in the package), 10 FAIL, 5 timed out, and 51 packages have no verifier. Per-package results are in the [registry](RESEARCH_REGISTRY.md#summary-at-the-cutoff).

**A passing hash check shows the files have not changed since publication. It does not show that any scientific claim is true.** An OMEGA seal shows that CAIN-42 re-ran its own verifier, not that the hypothesis holds. Verification here is internal, apart from [Darla Brown](https://zenodo.org/records/25246277)'s signed run of the frozen KSR-81R engine (run output not public yet). Amanda's signed paid review reports 165 offline checks passed across 100 repositories. To run a replication, see [INDEPENDENT_REPLICATION.md](INDEPENDENT_REPLICATION.md).

## Where everything lives

See the [public evidence index](PUBLIC_EVIDENCE_INDEX.md), which covers 910 GitHub repositories, the Hugging Face datasets and Spaces, and cainstudio.online, mcpgate.online and clawx.click. The evidence preserved for this release is described in the [preservation report](PRESERVATION_REPORT.md).

The [final scientific report](FINAL_REPORT.md) is *CAIN-42: The State of the AGI–RSI Research Program — December 14, 2026*.

---
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet) · Apache-2.0 · [CITATION.cff](CITATION.cff) · [CHANGELOG](CHANGELOG.md)
