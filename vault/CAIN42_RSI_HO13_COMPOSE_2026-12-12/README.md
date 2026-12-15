# RSI-HO-13 — Compositional Synthesis Breaks the Representation Ceiling

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Frozen verdict:** `COMPOSITIONAL_SYNTHESIS_NOT_SUPPORTED`
**Post-hoc decomposition:** `RSI_HO13_POSTHOC_ADDENDUM.md`

## What was run

- Fresh drand beacon, Sectigo RFC 3161 timestamp; prereg bytes unchanged after stamping.
- Targets: two-stage compositions `reducer(atom(x))` from the engine's own catalogs.
- 150-op per-task budget. 2^4 factorial of `{beam, two_stage, three_stage, cegis}`
  with `fail_fast+dedup` fixed on, 24 dev seeds × 24 tasks.
- 32-bundle pool (16 combos × two efficiency configs), selected on 24 dev pairs
  and tested on four disjoint 12-pair families × 12 seeds.
- 2,304 runs; **1,438,512 actual ops**; 191 rejected hidden-eval candidates,
  **0 accepted false solutions**.

## Verify offline (no CAIN imports)

```bash
python3 -I verify_ho13.py .
```

Recomputes every cell mean, main effect, conditional effect, floor, Spearman,
pick, top-tier hits, regret, the 10,000-shuffle permutation p, and the
false-positive total. Tamper tests are in `TAMPER_TEST_RESULTS.json` (2/2 detected).

## Result in one paragraph

The engine floors on two-stage compositions without the composition lever
(0.000). The pair `{beam, two_stage}` is jointly necessary: `two_stage|beam`
= **+0.615** [0.566, 0.663], 24/24 seeds; `beam|two_stage` = **+0.573**
[0.524, 0.622], 24/24. The preregistered *main-effect* gate for `two_stage`
failed (0.280 < 0.40) because the beam×two_stage interaction (0.573) diluted it;
the conditional estimand is the correct causal statement. `three_stage` adds
nothing beyond beam+two_stage (−0.002), and `cegis` is null (+0.007). The
representation ceiling is broken; the pre-registered binary verdict remains
negative because the gate was mis-specified.

Selection across four disjoint families **failed even with a multi-family
board**: single-family dev selection hit the top tier in 1/4 families (regret
0.078); leave-one-family-out selection also hit 1/4 (regret 0.064). The causal
core is identifiable; the fine-grained efficiency configuration is
family-dependent and not transferable at this resolution.

## Limits

Tasks are constructed from the engine's own primitive catalogs. This is a
representation test, not open compositional generalization. The four families
are disjoint but share primitive families. No external replication (0). Nothing
here establishes AGI, RSI or Level E.
