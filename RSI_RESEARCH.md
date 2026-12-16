# Improving the improver — CAIN-42 recursive self-improvement research

**The central question:** can CAIN-42 discover better ways to discover improvements, pass those on, and produce successors that keep getting more capable?

**The short answer, as of December 14, 2026:**
- It has **first-order** gains, backed by preregistered evidence.
- It has **invention** of new library primitives inside its own languages (DSLs).
- It has **partial** preregistered evidence that a system which updates its own search policy beats a first-order twin, a random-update control and a compute-matched search.
- It has **no established generational compounding**.
- Its inheritance results are **mixed**. A strong ablation effect in RSI-SO-2 sits alongside three failed lineage studies.

All of this happens on constructed, in-house benchmarks, with **0 independent scientific replications**. One frozen engine, KSR-81R, has a signed external reproduction by [Darla Brown](https://zenodo.org/records/25246277) (run output not public yet).

The per-stage verdicts are in the [causality matrix](RSI_CAUSALITY_MATRIX.md). Generation-to-generation data is in [GENERATIONAL_EVOLUTION.md](GENERATIONAL_EVOLUTION.md).

## The ladder

| Stage | Question | Strongest evidence | Strongest control | Verdict |
|---|---|---|---|---|
| 1. First-order improvement | Can CAIN find a mechanism that beats a frozen baseline? | **Stream V2**: 0.9789 vs 0.8289 (+0.150, 95% CI [+0.131, +0.169]), 30 untouched seeds, at 0.673× compute. **HDA-1**: +0.0756 / +0.0589 over 60 drand seeds (but at 1.87× compute). **RESID-7**: +0.0882 (+3 tasks), p = 3.05e-5, 1.057× ops, a generic beam control gained 0 | Human-designed search at equal or greater compute; frozen evaluator | **ESTABLISHED (internal, constructed domains)** |
| 2. Mechanism invention | Can it build primitives that were not in its library? | **Autonomous primitive inventor**: 19 primitives that pass the anti-wrapper and novelty gates, 4 previously unreachable tasks unlocked. **OOS-1** (construction outside the catalog, primitives invented by compression), **OOS-4** and **OOS-10** (primitives from primitives, iterated), **INV-2 template induction** ("the system proposes the primitive family"), **CROSS-INV-1** (the process transfers to graphs) | Exhaustive reachability audit of the existing library; withheld-task gates | **SUPPORTED within the DSL.** Novelty is relative to CAIN's own library; prior art was not assessed. See the [invention registry](INVENTION_REGISTRY.md) |
| 3. Causal attribution | Do ablations show the new mechanism caused the gain? | **RSI-SO-2 H8**: FULL vs NO_PRIMITIVE_INVENTION +0.0542 [+0.031, +0.077], Holm p = 3e-6. **HDA-1** 2⁴ factorial: fail-fast screening and the diagnostic prior carry the human design; `dedup_semantics` and `adv_screen_first` are inert | Factorial ablation; one-lever removals | **SUPPORTED for specific levers.** But LINEAGE-1's witness ablation (−0.174) was built identically to its treatment (see the forensics) |
| 4. Search improvement | Can it improve the process that finds mechanisms? | **PGI-2, PGI-3, PGI-4R**: the evaluator induces its own selection rule (length prior, band) from its harvest and *rediscovers the human design*. **HO-17**: a prior-free pairwise screen replaces the hand-authored bundle. **QUERY-2**: elimination-designed queries pin down an underdetermined program in one step | Hand-authored prior; length-blind selection | **SUPPORTED (bounded)**. Counter-evidence: **HO-59A** (a fixed design beats online learning), **HO-58** (length explains a claimed transfer), **PGI-1** (prior not induced) |
| 5. Meta-improvement (second order) | Does improving the improver beat a first-order twin? | **RSI-SO-2**, preregistered (RFC-3161 at 04:52:02Z), 24 drand seeds, 10 arms. E1 FULL vs FIRST_ORDER **+0.0403** [+0.011, +0.070], Holm p = 0.011, at **1.006× ops**. E2 cold-start policy transfer +0.0417 [+0.008, +0.075]. E4 vs compute-matched search **+0.1292** at **0.807× ops**. H10 vs random meta-updates +0.1167 | First-order twin at equal compute; random meta-updates; compute-matched non-recursive search | **PARTIALLY SUPPORTED (3/4 primary endpoints)**. Also RSI-SO-1: E2E +0.020, not significant |
| 6. Generational inheritance | Do discoveries carry into later generations and matter there? | **RSI-SO-2 H6**: FULL vs NO_INHERITANCE **+0.1597** [+0.131, +0.188] on final solve. **INH-1**: a stale inherited prior corrects itself | Same system with inheritance switched off | **MIXED.** Against: in RSI-SO-2 the NO_INHERITANCE arm ends with the *highest* pure-mechanism score (0.583 vs 0.556). **LINEAGE-1**: G1 and G2 never beat G0's successor. **Stage 2b**: protected 0.125 vs baseline 0.625. LINEAGE-2/3 (after cutoff) failed the same way |
| 7. Generational compounding | Are gains repeatable and growing across generations? | RSI-SO-2 E3: G6 − G1 pure-mechanism **+0.0231** (95% CI [−0.021, +0.067]), slope +0.0073 per generation | Per-generation paired comparison | **NOT ESTABLISHED** |
| 8. Generalization & transfer | Do gains survive unseen families and domains? | **Five-domain**: 0.9313 vs HUMAN 0.7638; unfamiliar `automata_pattern` 0.8688 vs 0.7500 at 0.618× ops. **XFER-2**: protocol transfers prospectively to graphs. **RGT-1**: residual probe selection transfers to a natural DSL family | Human baseline on held-out domains | **BOUNDED.** Against: **XFER-1** string transfer NOT_SUPPORTED, **V8-GATE-K** family-specific, **HOE-1** cross-type third-order NOT_SUPPORTED. Every domain is constructed in-house |
| 9. Improving the improver, open-ended | Does the system get *increasingly* better at finding, testing, selecting and inheriting improvements? | **RSI-SO-3** Q1 vs Q0 +0.0104 (CI [−0.002, +0.023]), **PRIM-30** "third-order RSI not generalized", **SO3R audit** `THIRD_ORDER_E2E_NOT_ESTABLISHED`, **HOE-2** epistatic third order PARTIAL (5/7) | — | **NOT ESTABLISHED** |

## Charts from the RSI-SO-2 raw results

![arms](figures/rsi_so2_arms.svg)

![generations](figures/rsi_so2_generations.svg)

Read the generation chart carefully:
- **Every** arm's development solve rate *falls* from G1 to G6. The full recursive arm falls least (0.9375 → 0.8785), compared with first-order 0.8264, no-inheritance 0.6354 and compute-matched 0.6667.
- So the measured second-order advantage is a **smaller decline**, not a rising curve. That is why E3, the generational progression endpoint, failed.

All ten preregistered tests, after Holm correction ([data/rsi_so2_hypotheses.json](data/rsi_so2_hypotheses.json)):

| Hypothesis | Mean diff | 95% CI | Holm p | Significant |
|---|---:|---|---:|:---:|
| H1 FULL vs FIRST_ORDER (end-to-end) | +0.0403 | [+0.0109, +0.0696] | 0.0113 | ✅ |
| H2 cold-start policy G6, FULL vs FIRST_ORDER | +0.0417 | [+0.0083, +0.0750] | 0.0195 | ✅ |
| H3 generational progression G6 vs G1 | +0.0231 | [−0.0206, +0.0669] | 0.2732 | ❌ |
| H4 FULL vs compute-matched search | +0.1292 | [+0.1042, +0.1542] | <1e-6 | ✅ |
| H5 FULL vs human-designed meta | +0.1125 | [+0.0838, +0.1412] | <1e-6 | ✅ |
| H6 FULL vs no inheritance | +0.1597 | [+0.1310, +0.1885] | <1e-6 | ✅ |
| H7 FULL vs no failure memory | −0.0097 | [−0.0218, +0.0024] | 0.9519 | ❌ |
| H8 FULL vs no primitive invention | +0.0542 | [+0.0311, +0.0772] | 3e-6 | ✅ |
| H9 FULL vs no meta-diagnosis | +0.0208 | [−0.0057, +0.0474] | 0.1561 | ❌ |
| H10 FULL vs random meta-updates | +0.1167 | [+0.0779, +0.1554] | <1e-6 | ✅ |

Verifier: `verify_meta_evo_offline.py`, audit re-run **PASS 17/17**. It recomputes the means from the 240 raw rows and checks the Merkle root, the Ed25519 signature and SHA256SUMS. [Bundle](https://github.com/cainstudio/cain42-meta-evolution-rsi-so2-so3).

## Disclosures that limit these results

- **Random search and compute.** LINEAGE-1 bench's verdict is `C_COMPUTE`: compute explains the gain. The post-LINEAGE-3 forensics (after the cutoff) found that a matched-compute local search beats random-48. Every claim above is paired with its compute ratio for this reason.
- **Inheritance is not shown to be causal across lineages.** RSI-SO-2's H6 compares a full system with one whose inheritance is switched off *within a single run*. The lineage studies, which test inheritance across independent generations on protected tasks, did not support it.
- **Where the gains are confined to their original benchmark,** the registry rows say so: V8-GATE-K `FAMILY_SPECIFIC`, XFER-1 `NOT_SUPPORTED`, HO-66 `REPLICATED_16_ONLY`.
- **Same team, same host, constructed domains.** No external reviewer has run any of these.
- **Preregistration timing.** RSI-SO-2's preregistration was timestamped 5 min 51 s before its results file. The timestamp proves the rule was fixed before the confirmation run. It does not prove what pilot work was done before the preregistration.
