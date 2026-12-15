# IGNITION-1: does a self-improved improver improve better than the improver that made it?

**Status: DRAFT, NOT FROZEN, NOT RUN.** Nothing here is a result.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0

Thresholds in sections 5 to 7 were written on 2026-12-15 after pilot replicate 200 had finished but before any v5 pilot contrast was computed. Earlier pilots (v0 to v4) had been looked at and drove the redesigns listed in section 10.

## 1. Question

Can a system find a better discovery mechanism, show that the mechanism causes the improvement, inherit it, and carry the improvement to unfamiliar tasks at equal compute?

## 2. Why this separates RSI from ordinary search

A *program* is 20 instructions of 13 bits, so it is a bit string. A program that searches bit strings can therefore search the space of programs, including its own. The same object is the product (it solves tasks) and the improver (it looks for better programs).

Ordinary search predicts that products get better. It does **not** predict that the latest product, used as the improver, beats the original improver when both begin from the same start, with the same task instances, seeds and compute. Only that second contrast counts here. If it is zero, the conclusion is "search, not RSI", however good the products are.

## 3. Arms

Same start, instances, random seeds and compute cap in every arm. Only the driver differs, except in NO_INHERIT.

| Arm | Driver at generation g | Start | Role |
|---|---|---|---|
| IGNITE | own latest product | own latest product | treatment |
| FROZEN_G0 | original improver, always | own latest product | second-order disabled |
| FROZEN_GEN1 | first self-improved improver, then frozen | own latest product | higher-order disabled |
| NO_INHERIT | own latest product | always the original | inheritance disabled |
| PLACEBO_SHUFFLED | own product, instruction order shuffled | own latest product | same parts, mechanism destroyed |
| RANDOM_SEARCH | random restarts | own latest product | compute-matched random search |
| HUMAN_HC, HUMAN_SA | human hill climber; human annealing tuned on dev | own latest product | strong human designs |
| G0 itself, never updated | none | none | first-order disabled (reference) |

**Ignition test.** After the lineages finish, every driver (GEN0 to GEN4, both human drivers, random search, shuffled GEN4) improves the *same original program* on three fresh sets of dev-family instances.

## 4. Tasks and leakage

- Design and dev families: MAX-3-SAT, NK landscapes, max-cut. Pilot transfer families: QUBO, low-autocorrelation sequences.
- **Held-out confirm families: 3-XOR-SAT, deceptive trap-5, vertex cover, 2-D spin glass.** Only the three fixed reference programs (random, hill climber, annealing) were ever scored on them, as an evaluator sanity check. No evolved program has been. Knapsack and number partition were replaced *before* any evolved program was scored, because random search beat the hill climber there.
- Disclosure: the design author chose the confirm families, so they are unseen by the system but not by the designer. A separate administrator should add at least one family of their own choice (section 9).
- Confirmatory instances derive from a public drand beacon value published after the freeze. The engine refuses the confirm split without it (exit code 3).

## 5. Hypotheses

Unit of analysis: one lineage replicate. Scale: 0 = random program output, 1 = long annealing reference.

| ID | Contrast | Outcome | Success rule |
|---|---|---|---|
| **P1 ignition** | GEN4 driver − GEN0 driver | validation gain | lower 95% bound > 0 and mean ≥ 0.03 |
| **P2 specificity** | GEN4 driver − shuffled GEN4 driver | validation gain | same |
| **P3 transfer** | GEN4 driver − GEN0 driver | product's score on held-out families | same |
| **P4 lineage** | IGNITE − FROZEN_G0 at generation 4 | product's score on held-out families | same |
| S1 compounding | GEN4 driver − GEN1 driver | validation gain | same |
| S2 higher-order | IGNITE − FROZEN_GEN1 | held-out score | same |
| S3 inheritance | IGNITE − NO_INHERIT | held-out score | same |
| S4 vs human | GEN4 − HUMAN_SA | validation gain | reported; non-inferiority margin 0.03 |
| S5 vs random | GEN4 − RANDOM_SEARCH | validation gain | same as P1 |

SESOI: 0.03 for every contrast. Tests: one-sided sign-flip permutation, Holm within the primary family and separately within the secondary family; two-sided 95% bootstrap intervals for all contrasts.

## 6. Gates checked before any hypothesis

1. **Equal compute:** cost = objective evaluations + VM instructions / 30, capped identically. Largest spread between arms at most 5%.
2. **Positive control:** HUMAN_SA driver beats the GEN0 driver with lower bound > 0. If not, the test cannot detect a better improver and the run is INVALID.
3. **Negative control:** shuffled driver minus random driver has a mean below 0.03 in absolute value. This is reported; failure downgrades P2 to uninterpretable.
4. Verifier passes, four tamper tests are caught, and one replicate re-executes byte-identically.

## 7. Verdicts (fixed)

| Verdict | Rule |
|---|---|
| INVALID | gate 1, 2 or 4 fails |
| NOT SUPPORTED | P1 fails |
| IGNITION ONLY | P1 and P2 pass; P3 or P4 fails |
| BOUNDED SECOND-ORDER IMPROVEMENT WITH TRANSFER | P1 to P4 all pass |
| + COMPOUNDING | additionally S1 **and** S2 pass |

Even the top verdict means: one toy substrate, 260-bit programs, synthetic tasks. It does not change the AGI, RSI or Level E status. A GEN0 improver that is deliberately weak makes P1 easier to pass, so **P1 without S1 may be described only as "one step of improver improvement", never as compounding.**

## 8. Sample size, stopping, exclusions

- Sample size: see section 11 (filled from the pilot, before freezing). No interim looks; no extension.
- A replicate is excluded only if the process crashes; its index, seed and log are published, and more than 5% crashes makes the run INVALID.
- All replicates, arms and contrasts are published whatever the outcome.

## 9. Order of operations

1. Independent design review; reviewer may add a held-out family. 2. Amendments recorded. 3. Hash and RFC-3161 timestamp for this file, engine, analysis and verifier. 4. Publish the hashes. 5. Wait for a drand round at least one hour later. 6. Administrator (not the design author) runs. 7. Publish rows, then analysis. 8. Outside groups run it with a *different* drand round.

This run does not touch LIB-2, whose frozen preregistration and waiting period stand.

## 10. Pilot history (all dev-only, all kept)

| Pilot | What it showed | Change made |
|---|---|---|
| v0 | starting program already near the ceiling; IGNITE and FROZEN identical | weaker start, direct driver-versus-driver test |
| v1 | random-search start sits on a plateau; almost nothing promoted | start = weak but improvable hill climber (20-bit mutation) |
| v2 | product saturates after one generation | several paired trials per replicate |
| v3 | GEN1 to GEN5 drivers identical in the one replicate finished; better drivers used 1.23x the evaluations | tighter outer budget; cost cap on real work |
| v4 | stopped before one replicate finished | replaced by v5 |
| v5 | power pilot | section 11 |

## 11. Pilot v5 estimates and sample size

**Not ready to freeze. No sample size is set.** 24 lineages, unregistered, dev and pilot-transfer families only. "Held-out" below means the pilot-transfer families, never the confirm families.

| Contrast | Mean [95% interval] | Wins / ties of 24 |
|---|---|---|
| P1 GEN4 − GEN0 | +0.161 [0.109, 0.213] | 17 / 6 |
| P2 GEN4 − shuffled | +0.152 [0.083, 0.218] | 17 / 2 |
| P3 GEN4 − GEN0, held-out | +0.173 [0.116, 0.229] | 17 / 6 |
| P4 IGNITE − FROZEN_G0, held-out | +0.001 [−0.001, 0.003] | 3 / 18 |
| S1 GEN4 − GEN1 | +0.096 [0.042, 0.153] | 10 / 12 |
| S2 IGNITE − FROZEN_GEN1 | +0.000 [−0.001, 0.002] | 1 / 22 |
| S3 IGNITE − NO_INHERIT | +0.054 [0.006, 0.112] | 6 / 13 |
| S4 GEN4 − HUMAN_SA | −0.048 [−0.079, −0.022] | 3 / 4 |
| S5 GEN4 − RANDOM_SEARCH | +0.292 [0.256, 0.324] | 24 / 0 |
| Positive control HUMAN_SA − GEN0 | +0.209 [0.166, 0.253] | 23 / 0 |
| Negative control shuffled − random | +0.140 [0.079, 0.204] | 12 / 12 |

Gates: equal cost **FAILED** in the lineage table (3 of 96 PLACEBO_SHUFFLED rows stopped early at about 1/8 of the budget; the ignition test matched within 1.5%). Positive control passed. Negative control **FAILED**. Under section 7 this would be INVALID.

Changes required before freezing. The success thresholds in section 5 do not move:

1. **S1 measures the wrong thing.** GEN1 was still the original program in 15 of 24 lineages, so S1 mostly repeats P1. Replace its baseline with the first *promoted* version. In the 5 lineages with two or more promotions that contrast averages +0.026 (SD 0.126). At that SD, two-sided 1% error and 90% power for 0.03 needs about 262 such lineages, or about 1,260 in total (about 16 core-hours). Five lineages give a very rough SD.
2. **Control that stops early.** Make every driver spend its full budget, so the cost gate can pass by construction.
3. **Weak placebo.** Replace instruction shuffling with removal of the specific evolved instructions, matched by removal of random ones.
4. **P4 is likely to fail.** It stays primary. Dropping it because the pilot was flat would be choosing the question to fit the answer.
5. **Stronger start.** Repeat with the hill climber as GEN0, so success cannot come only from a weak starting point.

