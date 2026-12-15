# Research timeline (to December 14, 2026)

![timeline](figures/research_timeline.svg)

The dates are taken from sealed bundle names (`eNNN-…-2026-MM-DD`, `ksrNN-…`), seal timestamps and RFC-3161 tokens. The full list of 449 dated E/KSR bundle ids is in [data/public_eline_ksr_bundles.tsv](data/public_eline_ksr_bundles.tsv). The 910 public repositories were all *created* between 2026-12-03 and 2026-12-15. That was a bulk publication of earlier sealed work, so a repository's creation date is not its study date.

```mermaid
timeline
  title CAIN-42 research program
  2026-10-05 : E11 (earliest dated bundle in the public repos)
  2026-11-18 : E95
  2026-11-20 : E118–E121 verification layer : E124 12-hour persistent mission starts 16:29Z
  2026-11-21 : E124 completes (43,210 s, 2,142 cycles) : E129–E136
  2026-11-23 : Owner rule — unsealed result is not a claim : Public rename to "superorganism" : E154 research workforce : E155 superorganism test (NAME_RULE_NOT_MET, sealed 11-24)
  2026-11-24 to 11-30 : E163–E484 burst (≈360 bundles) : E414-Q Byzantine limit : E422-M shared-memory scheduler
  2026-11-30 to 12-01 : Long-horizon records LH-12H, LH-24H (unsealed)
  2026-12-01 to 12-02 : KSR-1 … KSR-28 (open-ended & governed-memory RSI) : RSI technical paper
  2026-12-03 to 12-08 : 900+ public repositories created : KSR-92/107/109/113 : E152 compounding code
  2026-12-11 : HDA-1 frozen confirmatory : Stream V2 (0.9789 vs 0.8289 at 0.673× ops) : 19 DSL primitives : RSI-SO-1
  2026-12-12 : RSI-SO-2 (3/4) : RSI-SO-3 : five-domain transfer : 88 vault packages (HO-6 … HO-40)
  2026-12-13 : 103 vault packages — PGI, OOS, INV, QUERY, CERT, HO-54 … HO-67
  2026-12-14 : 58 vault packages — BOUND, GATE, AUDIT, LATTICE, XFER, LINEAGE-1 (OUTCOME_B), Stage 2b (NOT_SUPPORTED) : master evidence index (54 studies) : vault commit f9acba37 at 03:27Z
```

## Milestones and what each one changed

| Date | Milestone | Before | Change | Passed evaluation? | Inherited onward? | Survived controls? | Transferred? |
|---|---|---|---|---|---|---|---|
| 11-20/21 | E124 governed mission | Short runs | Resumable 12-hour runs with hash chain + signed checkpoints | Operational only (journal not public) | Runner reused by LH-12H / LH-24H | n/a | n/a |
| 11-23 | E155 superorganism test | Single lineages | Colonies + shared memory + exchange | ❌ NAME_RULE_NOT_MET | Nothing accepted | NOT_TESTABLE | n/a |
| 12-11 | HDA-1 → Stream V2 | Human design (fail-fast + diagnostic prior) | Adaptive discovery stream | ✅ +0.150 | Basis of the V3 meta systems | ✅ at 0.673× compute | ✅ `dynamic` +0.140 |
| 12-11 | Autonomous primitive inventor | 37/40 reachable | 19 DSL primitives | ✅ 4 tasks unlocked | ✅ (RSI-SO-2 H8) | ✅ +0.054 ablation | ◐ automata_pattern +0.069 |
| 12-11 | RSI-SO-1 | First-order meta | 4-generation second-order | ◐ E2E n.s.; cold-start ✅ | → RSI-SO-2 | ◐ | — |
| 12-12 | RSI-SO-2 | RSI-SO-1 | 10 arms, 6 generations, V3 | ◐ 3/4 | ✅ H6 within run | ✅ vs compute-matched | ◐ |
| 12-12 | RSI-SO-3 | Level 2 | Level 3 meta-meta | ❌ CI includes 0 | — | — | — |
| 12-12/13 | HO series (V6 → SO-4) | — | Successor chain | ◐ 2–3 of 4 at each step | ✅ chained | ◐ | ❌ V8-GATE-K family-specific |
| 12-13 | PGI / OOS / INV | Hand-designed rules | Evaluator-induced rules; primitives from primitives | ✅ mostly | ✅ OOS-10 iterated | ◐ HO-59A design beats learning | ✅ CROSS-INV-1 graphs |
| 12-14 | LINEAGE-1 + Stage 2b | — | Explicit lineage inheritance test | ❌ OUTCOME_B / NOT_SUPPORTED | ❌ | ❌ C_COMPUTE | ❌ protected 0.125 |
