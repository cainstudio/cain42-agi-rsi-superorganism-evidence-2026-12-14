# CAIN-42: The State of the AGI–RSI Research Program — December 14, 2026

**FIRME AI CORPORATION · Experimental AGI–RSI Research Superorganism**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine; run output not public yet)**

> Update, 16 December 2026: [Darla Brown](https://zenodo.org/records/25246277) published a signed report on 15 December 2026 of running the frozen KSR-81R engine on their own device and getting the same result (14 of 14 main checks). The run output is not public yet. It covers KSR-81R only.

Prepared on 2026-12-15 from artifacts that existed by the 2026-12-14 cutoff. Artifacts dated after the cutoff are named and excluded.

## Claims table

| Claim | Experiment | Result | Control | Verifier (audit run) | Status | Limitation | Public artifact |
|---|---|---|---|---|---|---|---|
| CAIN finds search mechanisms that beat a human design at less compute | Stream V2 | 0.9789 vs 0.8289, +0.150 [+0.131, +0.169], 30 seeds, 0.673× ops | HUMAN_M3 design | recomputed diff / CI / ops ratio: PASS (bundle 15/16) | POSITIVE RESULT | In-house benchmark | [repo](https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence) |
| CAIN invents primitives outside its library | Primitive inventor; OOS-1/4/10; INV-2 template induction | 19 primitives, 4 previously unreachable tasks unlocked; promotion iterates | Reachability audit; ablation +0.0967 at 1.003× | bundle 15/16; vault verifiers (see registry) | PREREGISTERED RESULT | New to CAIN's library; mostly textbook computations; literature novelty not assessed | [INVENTION_REGISTRY](INVENTION_REGISTRY.md) |
| Improving the improver beats a first-order twin | RSI-SO-2 E1 | +0.0403 [+0.011, +0.070], Holm p = 0.011, 1.006× ops | FIRST_ORDER_STATIC_V3 | PASS 17/17 | PARTIAL RESULT (3/4) | 24 seeds, constructed domain | [repo](https://github.com/cainstudio/cain42-meta-evolution-rsi-so2-so3) |
| The recursive system beats more compute | RSI-SO-2 H4 | +0.1292 [+0.104, +0.154] at 0.807× ops | Compute-matched search | PASS 17/17 | PREREGISTERED RESULT | — | same |
| Inheritance matters | RSI-SO-2 H6; LINEAGE-1; Stage 2b | +0.160 within a run; LINEAGE G1/G2 never beat G0's successor; protected 0.125 vs 0.625 | No-inheritance arm; baseline lineage | PASS (SO-2) | PARTIAL / NOT SUPPORTED | Within-run ablation ≠ cross-generation causation | [GENERATIONAL_EVOLUTION](GENERATIONAL_EVOLUTION.md) |
| Gains compound across generations | RSI-SO-2 E3 | G6 − G1 +0.023 [−0.021, +0.067] | Paired generations | PASS 17/17 | NOT SUPPORTED | Every arm declines | same |
| Gains transfer to unseen domains | Five-domain; XFER-2; RGT-1 vs XFER-1; V8-GATE-K | automata 0.869 vs 0.750; XFER-2 8/8 gates; XFER-1 and V8 fail | HUMAN on held-out domain | PASS 17/17 (five-domain) | PARTIAL RESULT | All domains in-house | [RSI_RESEARCH](RSI_RESEARCH.md) |
| Third-order / open-ended RSI | RSI-SO-3; PRIM-30; SO3R audit | +0.010 [−0.002, +0.023]; `THIRD_ORDER_E2E_NOT_ESTABLISHED` | Q0 | PASS 17/17 (SO-3) | NOT SUPPORTED | — | same |
| Colonies + shared memory beat single lineages ("superorganism") | E155 | NAME_RULE_NOT_MET; 0/216 accepted; 0 exchanges | Single lineages | PASS | NOT SUPPORTED | Contrasts NOT_TESTABLE | [FRONTIER](FRONTIER_2026-12-14.md) |
| Long-horizon governed operation | E124 | 12.003 h, 2,142 cycles over 312 task specs, 214 checkpoints, 0 failures | — | live `VERIFY.py` FAIL; journal not public | UNVERIFIED | Cycles ≠ discoveries | [LONG_HORIZON_RESEARCH](LONG_HORIZON_RESEARCH.md) |
| Self-written research code | E153 (dev); E155 (sealed) | E153: 216 candidates, 5/18 development acceptances (after cutoff); E155: 0/216 accepted | Parent at equal budget | E153 none; E155 PASS | DEVELOPMENT ONLY / NOT SUPPORTED | One model family | [FRONTIER](FRONTIER_2026-12-14.md) |
| Model-assisted research workforce | E154 | 20 sources verified; 0/6 directions PROCEED; 11/59 numbers flagged | — | PASS | VERIFIED INTEGRITY | No capability claim | same |
| Governance enforces NO AUTHORIZATION → NO EXECUTION | Code; RSI-SO-2 security report; E155 sandbox | Fail-closed guard; restriction-only gate; 0 self-authorizations; 49 E155 candidates stopped for repair | — | SO-2 PASS 17/17 | VERIFIED INTEGRITY (research path) | Production gateway not exercised by the audit | [ARCHITECTURE](ARCHITECTURE.md) |
| Independent replication | — | none | — | — | **0** | — | [INDEPENDENT_REPLICATION](INDEPENDENT_REPLICATION.md) |

## Ten questions

**1. What is CAIN-42 today?**
- A governed research system that runs preregistered, cryptographically sealed experiments on its own search and invention mechanisms at high cadence: 249 sealed packages in three days, and roughly 450 dated E/KSR bundles before that.
- A governance stack (CAIN decision, MCPGate enforcement, ClawX approvals) whose fail-closed doctrine is written in its code.
- It is an *experimental RSI research program*. It is not an AGI, and E155 did not earn it the "superorganism" name.

**2. What has it actually built?**
- An experiment factory: preregistration, RFC-3161 timestamps, Merkle and Ed25519 seals, and offline verifiers that recompute statistics from raw rows.
- Program-synthesis and invention engines over typed DSLs.
- Meta-evolution systems (V3, the HO line).
- A resumable governed mission runner.
- A model-assisted research workforce with an evidence auditor.
- MCP enforcement and approval infrastructure, in 24,446 Python files.

**3. What has it genuinely invented?**
- *Within its own DSLs:* 19 primitives found by search, the promotion of primitives from primitives, residual-driven template induction, and evaluator-induced selection rules.
- *As engineering, designed in the loop and then validated:* Stream V2, the V3 recursive meta-policy, elimination queries, version-space abstention, two-layer gates, ladder closure and budgeted depth-3.
- None has been shown to be new to the scientific literature. Several found primitives are textbook computations rediscovered by search. INV-1 is a hand template with fitted parameters.

**4. What capabilities has it demonstrated?**
- Preregistered first-order improvement at lower compute.
- Invention that unlocks previously unreachable tasks.
- Bounded transfer within in-house domains.
- 12 hours of continuous governed operation.
- A review process that rejects its own unsupported development wins (E155) and unsupported numbers (E154).

**5. What evidence supports "RSI: EXPERIMENTAL"?** RSI-SO-1 and RSI-SO-2 (3 of 4 preregistered endpoints): a system that updates its own discovery policy beats its first-order twin at equal compute (+0.040), and beats compute-matched search at lower compute (+0.129).

**6. Has it improved its own research process?** Partially:
- *For:* the evaluator induces rules that match the hand design (PGI-2/3/4R); a prior-free screen replaces the hand bundle (HO-17); the meta-policy transfers from a cold start (E2).
- *Against:* fixed designs beat learning in HO-59A, and length explains a claimed transfer in HO-58.

**7. Has it demonstrated generational inheritance?** Within a run, yes: removing inheritance costs 0.160. Across independent lineages on protected tasks, no: LINEAGE-1 and Stage 2b failed, and LINEAGE-2 and LINEAGE-3 (after the cutoff) also failed.

**8. Is there evidence of compounding improvement?** No. RSI-SO-2's preregistered progression endpoint failed: +0.023, with a CI that includes 0. Every arm's solve rate fell across generations.

**9. What remains unproven?**
- Generational compounding.
- Causal inheritance across generations.
- Transfer to protected or external families.
- Third-order RSI.
- The superorganism hypothesis.
- Any result on an external benchmark.
- Any independent replication.
- AGI and Level E.

**10. What is the most important next experiment?** **LIB-2** ([preregistration](NEXT_EXPERIMENT_PREREGISTRATION.md)). It tests whether an inherited library of system-invented, validated primitives yields a *rising* protected-family solve rate over 4 generations, against four controls: fresh, shuffled library, cumulative-compute-matched and human-designed. The substrate is open, the families are protected, and every way it could fail has a verdict fixed in advance.

## The single biggest barrier

**Showing that what one generation discovers is what makes the next generation better on problems it has never seen, at the same compute.** Every component needed for that test exists. The previous attempts were undone by closed substrates, compute confounds, development-only gains and designed priors. LIB-2 is built to rule out each of these.
