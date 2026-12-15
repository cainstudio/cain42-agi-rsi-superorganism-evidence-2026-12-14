# RSI-PGI-4: the frozen PGI-3 rule moves to the long band when the errors live there

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

- **Study:** `RSI-PGI-4-LONG-BAND`
- **Preregistration SHA-256:** `7c97d80b7cc32b22…`. Frozen before execution; RFC-3161 timestamp verified.
- **Verdict:** **`RULE_DISCOVERS_BAND`**. GATE ✅ · H1 ✅ · H2 ✅ · H3 ✅ · H4 ✅ · H5 ✅ · H6 ✅ (descriptive).
- **Model calls:** 0. **External replications:** 0.

## Why this study

PGI-3 (593754449) tested a rule that learns test-input lengths from the evaluator's own counterexamples. On HO-62's short-insufficient family the rule learned a mid-length prior, and its battery reached 0.880 rejection versus 0.896 for a battery told the right band.

That result has two explanations that PGI-3 could not separate:

1. The rule tracks wherever the errors actually are.
2. Mid-length inputs are simply a good default for family C.

PGI-3's falsification was blocked: family C has almost no programs that agree on every short and mid input yet differ on long inputs. PGI-4 builds such a family and reruns the frozen rule unchanged.

## Construction (frozen)

**Base programs.** The base is HO-62's behaviour table, imported unchanged: 10,956 family-C programs, with outputs recorded on 155 short, 96 mid and 128 long inputs.

**Target.** A target `f` is a base program `a`.

**Near-misses.** Near-misses are hybrids `h(a,b,L)`. A hybrid behaves like `a` on inputs shorter than `L` and like a real program `b` on inputs of length `L` or more.
- `b` is any base program whose outputs on the 128 long inputs differ from `a`'s on 1 to 20 of them. This disagreement is real program behaviour, not simulated noise.
- `L` is one of 10, 50, 60 or 70.
- Each target gets at most 40 partners.

Every hybrid agrees with `f` on every short and mid input by construction.

**Evaluation sets.**
- Visible checks: 8 mid inputs.
- Truth set T: 40 mid, 30 short and 30 long inputs.
- Universe U (where batteries are drawn from): 40 mid, 40 short and 40 long inputs, disjoint from T and the checks.
- The version space is the base programs that agree on the checks plus all hybrids, in a seeded shuffled order. On average 124 of the 389 candidates are hybrids.
- The near-miss set N is the set of candidates that agree with `f` on every short and mid input and on the checks but are wrong on T. Tasks are kept only if |N| ≥ 8; mean |N| was 70.6.

**The frozen rule (PGI-3, reused unchanged).**
- Default battery: 16 short inputs.
- Replay: accept the first candidate the battery does not reject.
- Harvest: on each wrong accept, record the lengths of truth inputs where the accepted program differs from `f`.
- Test batteries come from `pgi3.gen_battery`, imported unchanged.

**Seeds.** Training tasks (120) and test tasks (480) come from separate seed bases derived from a public randomness beacon.

## Result (480 test tasks)

**Harvest.** On the 120 training tasks there were 69 wrong accepts and 222 counterexample inputs. Their lengths were **76.6% long**, 22.5% mid and 0.9% short. The control set (same tasks, random truth inputs) was 28.4% long.

| Battery | Mean rejection of N | Short / mid / long probes | Replay wrong accepts |
|---|---:|---:|---:|
| SHORT | 0.000 | 16 / 0 / 0 | 245 |
| MID (the band PGI-3 found) | **0.000** | 0 / 16 / 0 | 261 |
| IMPORT_A (family-A prior) | 0.051 | 13.9 / 1.0 / 1.1 | 238 |
| IMPORT_C (sealed PGI-3 prior) | 0.151 | 0.2 / 13.5 / 2.4 | 237 |
| TRUTHRAND (control) | 0.255 | 5.0 / 6.4 / 4.6 | 228 |
| RAND | 0.273 | 5.3 / 5.3 / 5.4 | 210 |
| LEN16 (own harvest, first 16 training tasks) | 0.489 | 0.1 / 4.8 / 11.1 | 221 |
| **LEN (own harvest, all 120 training tasks)** | **0.525** | 0.2 / 3.5 / 12.4 | 214 |
| LONG (told the right band) | 0.564 | 0 / 0 / 16 | 215 |

**Gated hypotheses.** Win/loss counts are test tasks where the first battery rejected more or fewer near-misses than the second. p-values are exact sign tests with Holm correction over H1, H3, H4 and H5.
- **H1:** LEN beats MID, **444 / 0**, p = 8.8e-134.
- **H3:** LEN beats IMPORT_C, **403 / 30**, p = 2.4e-84.
- **H4:** LEN beats TRUTHRAND, **375 / 54**, p = 3.2e-60.
- **H5:** LEN beats RAND, **361 / 66**, p = 1.3e-50.
- **H2:** LEN is within 0.05 of LONG: 0.525 ≥ 0.514.
- **H6 (descriptive):** 76.6% of the prior is long.

## What this establishes

1. **The rule tracks the errors; mid is not just a good default.** The same frozen code that produced a mid prior on HO-62's family produced a long prior here. The band that won there scores exactly 0 here. Read together with PGI-2 (short) and PGI-3 (mid), one induction rule has now produced three different correct bands on three constructed families. In each case it beat random selection and the control built from the same labelled inputs.
2. **Inheriting a prior across families fails again.** PGI-3's sealed prior reaches 0.151 here, worse than random selection (0.273). The rule carries over; its output does not.

## What it does not show

- **LEN is non-inferior to the told band, not equal to it.** LONG wins head to head, 232 tasks to 166. The gap of 3.9 points comes from the 22.5% of the harvest that is mid-length. Those counterexamples come from ordinary base programs wrongly accepted under the short default battery, and they pull about 3.5 of the 16 probes into mid.
- **The 16-task harvest misses the margin.** LEN16 scores 0.489, below 0.514. In PGI-3 the 16-task harvest cleared its margin; here it does not. This was a reported quantity, not a gated hypothesis.
- **The secondary endpoint does not separate the arms.** Replay wrong accepts are LEN 214, LONG 215, RAND 210. Ordinary base programs that pass the 8 mid checks dominate replay errors, and no long-band battery reduces those. Rejecting near-misses is not the same thing as end-to-end search quality on this construction.
- **The long band is built in.** The length-threshold hybrid is designed so that the errors sit only on long inputs. That is the point of the test, not a natural property of family C.
- **This is not recursive self-improvement and not open-ended band discovery.** It is one fixed rule adapting its output to each family's evidence. It needs delayed truth labels on training tasks. One host, one team, 0 external replications.

## Pilot disclosure

A pilot on non-sealed seeds (60 training tasks, 120 test tasks) passed all hypotheses: LEN 0.580, LONG 0.555, MID 0.000. See `PGI4_PILOT_NOT_SEALED.json`.

Arms, thresholds and the decision rule were written before the pilot and not changed after it. The only edit before the pilot was a numpy vectorisation of two program scans, with the same logic. In the sealed run LEN fell below LONG; the pilot's LEN ≥ LONG did not replicate.

## Compute

- Sealed run: 33.3 s wall, on top of the shared behaviour table.
- Pilot: 9.9 s.
- Feasibility scans: about 4 min.
- Model calls: 0.

## Next objective

Remove the 22.5% mid contamination without a length hint. The candidate fix is to weight each counterexample by 1/(number of counterexamples on that task). That stops a single wrong accept from dominating the prior. A cheaper alternative is to harvest only the counterexample nearest each wrong accept's first error.

Preregister the fix against the frozen rule on fresh PGI-3 and PGI-4 seeds. Success means closing the gap to the told band on both families while the rule stays family-agnostic.

## Evidence

- `RSI_PGI4_PREREGISTRATION.json` / `.tsq` / `.tsr`
- `RSI_PGI4_RESULTS.json`: 4,320 rows, near-miss ids per task, harvest records, priors, and the bank lengths.
- `verify_pgi4_offline.py`: zero CAIN imports, **23/23 PASS**.
  - Recomputes every mean, sign test, Holm adjustment, flag and the verdict.
  - Checks battery lengths against the bank lengths, the near-miss id lists, and that SHORT and MID reject 0 by construction.
  - Checks the imported priors against the sealed PGI-3 file.
- `PGI4_TAMPER.json`: 9/9 mutations rejected.
- `PGI4_PILOT_NOT_SEALED.json`
- Code: `cain/prior_induction/pgi4.py` (hash bound in the preregistration), with `pgi3.py` imported unchanged.
