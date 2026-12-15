# RSI-PGI-5: weighting each wrong accept equally moves the prior as predicted, but the primary test is underpowered

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

- **Study:** `RSI-PGI-5-WEIGHTED-HARVEST`
- **Preregistration SHA-256:** `20a0738332bd57ff…`. Frozen before execution; RFC-3161 timestamp verified.
- **Verdict:** **`NOT_SUPPORTED`**. GATE ✅ · **H1 ❌** · H2 ✅ · H3 ✅ · H4 ✅ · H5 ✅.
- **Model calls:** 0. **External replications:** 0.

## Question

PGI-3 and PGI-4 used one frozen rule: learn a length profile from the evaluator's own counterexamples and draw probes to match it. On both families the rule reached the told band only by the non-inferiority margin.

PGI-4's gap was traced, after the fact and on sealed data, to a few ordinary programs that were accepted wrongly. Each of them contributed many mid-length counterexamples: 10 such accepts gave 9.0 counterexamples each, while 59 wrong-accepted hybrids gave 2.2 each.

**Mechanism W.** Each wrong accept gets equal total weight. A probe's target length is drawn by picking a wrong accept uniformly, then one of its counterexample lengths uniformly. Everything else is the frozen PGI-3 rule.

**Comparison U.** The pooled, unweighted profile, which is the PGI-3/4 rule. U and W use the same harvest, the same labels and the same compute, so the comparison is clean.

**Families and seeds.** Both families were rerun on fresh seeds derived from a public randomness beacon:

| Family | Errors live on | Construction |
|---|---|---|
| SI (short-insufficient) | mid-length inputs | HO-62's, as in PGI-3 |
| LB (long-band) | long inputs | PGI-4's |

Each family had 120 training tasks and 480 test tasks.

## Result

Each cell shows mean rejection of N, the near-misses the target's checks cannot catch, with the long-probe fraction in parentheses.

| Arm | SI | LB |
|---|---:|---:|
| SHORT | 0.000 | 0.000 |
| RAND | 0.776 | 0.276 |
| MID | **0.899** | 0.000 |
| LONG | 0.264 | **0.583** |
| U (pooled, PGI-3/4 rule) | 0.884 (0.11) | 0.560 (0.84) |
| **W (per-accept weighted)** | **0.888** (0.14) | **0.586** (0.93) |
| U16 (first 16 training tasks) | 0.878 | 0.574 |
| W16 (first 16 training tasks) | 0.882 | 0.533 |

Mean |N| was 182.0 for SI and 70.8 for LB. The harvest produced 63 wrong accepts and 1,093 counterexamples on SI, and 62 wrong accepts and 249 counterexamples on LB.

**Gated hypotheses.** Win/loss counts are test tasks where the first battery rejected more or fewer near-misses than the second. p-values are exact sign tests, Holm-corrected over the three tests listed in H1 and H5.
- **H1 ❌.** On LB, W beat U on 207 tasks and lost on 179: Holm p = **0.085**. The mean gain of +2.6 points is in the predicted direction but not significant.
- **H2 ✅.** On LB, W scored 0.586 against LONG's 0.583. Head to head W vs LONG was 208 / 190, p = 0.20.
- **H3 ✅.** On SI, W scored 0.888 against U's 0.884, so weighting did no harm. Head to head 144 / 139.
- **H4 ✅.** On SI, W scored 0.888 against MID's 0.899, inside the 0.05 margin. MID still wins head to head, 163 / 112.
- **H5 ✅.** W beat RAND on both families: SI 305 / 37, LB 395 / 38. Both Holm p < 1e-50.

**Reported, not gated.**
- Replay wrong accepts: LB U 210 vs W 189, LONG 211. SI U 86 vs W 80, MID 75.
- The 16-task harvest: W16 is worse than U16 on LB (0.533 vs 0.574; 134 / 202). On SI it is about equal (154 / 130).

## What this shows

1. **The diagnosis was right about the mechanism.** Per-accept weighting raises LB's long-probe share from 0.84 to 0.93. The mean reaches the told band (0.586 vs 0.583). On SI, where no single wrong accept dominated, it changes nothing.
2. **The primary claim was not established.** The preregistered paired test is underpowered for an effect of about 2.6 points. With 207 / 179 discordant tasks (z = 1.43), reaching z = 1.96 needs about 907 tasks. Detecting this effect with 80% power needs about **1,465**. The verdict stays `NOT_SUPPORTED`; H1 is not relaxed after the fact.
3. **Weighting amplifies noise when the harvest is small.** With 16 training tasks, the LB harvest has only a handful of wrong accepts. Weighting each one equally lets a single mid-heavy accept dominate, so W16 drops below U16.
4. **The secondary replay endpoint moved for the first time.** On LB, wrong accepts fell from 210 to 189, the first separation on this endpoint in the PGI line. It is not gated, so it is not claimed.

## What this does not show

- That W is better than U. Its direction is right on LB and neutral on SI, and that is all.
- That W, or the PGI rule, equals a battery told the band. On SI, MID still wins head to head.
- Anything beyond two constructed families with one shared behaviour table. This is level-2 adaptation of a fixed rule, not recursive self-improvement.
- It depends on delayed truth labels from training tasks.
- One host, one team, 0 external replications.

## Pilot disclosure

A pilot on non-sealed seeds (60 training / 120 test tasks per family) passed all hypotheses. The LB W-vs-U result there was marginal: 55 / 38, Holm p ≈ 0.048. That record is published in `PGI5_PILOT_NOT_SEALED.json`.

Arms, thresholds and the decision rule were not changed after the pilot. The pilot's marginal p was a warning sign that the confirmatory run did not overcome.

## Compute

- Sealed run: 65.0 s wall for both families, on top of the shared behaviour table.
- Pilot: 19.0 s.
- Model calls: 0.

## Next objective

Two options:
1. A powered replication: at least 1,465 LB test tasks, fresh seeds, the same frozen W and U, one primary test.
2. A sharper estimator: weight each accept by its counterexamples' informativeness, i.e. how many near-misses each counterexample length would reject on *training* tasks. Test it against W and U at a powered sample size.

Option 1 is cheap (about 3 minutes) and should come first. A mechanism should not be stacked on an unconfirmed effect.

## Evidence

- `RSI_PGI5_PREREGISTRATION.json` / `.tsq` / `.tsr`
- `RSI_PGI5_RESULTS.json`: 7,680 rows, plus harvest records and priors for each family.
- `verify_pgi5_offline.py`: zero CAIN imports, **38/38 PASS**. It recomputes both families' means, long fractions, replay counts, sign tests, the Holm correction, every flag and the verdict. It re-derives U, U16, W and W16 from the harvest records.
- `PGI5_TAMPER.json`: 8/8 mutations rejected.
- `PGI5_PILOT_NOT_SEALED.json`
- Code: `cain/prior_induction/pgi5.py`, with `pgi3.py` and `pgi4.py` imported unchanged; hashes are bound in the preregistration.
