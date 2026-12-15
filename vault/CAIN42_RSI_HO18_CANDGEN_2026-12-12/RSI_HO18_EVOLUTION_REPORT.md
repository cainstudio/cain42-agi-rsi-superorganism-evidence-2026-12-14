# CAIN-42 EVOLUTION REPORT — RSI-HO-18

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `667a090d2`
**Evidence package:** `CAIN42_RSI_HO18_CANDGEN_2026-12-12/`
**Frozen verdict:** `CANDIDATE_GENERATION_SUPPORTED`

---

## 1. The limitation targeted

HO-17 showed that dev evidence can select a reusable vocabulary from a fixed
candidate pool. The next question: can the discovered primitives constrain the
**generation** of the next generation's candidates — not just selection from a
pool someone else built?

## 2. What was built

- Dev tasks reveal 8 latent atoms (HO-17 protocol).
- Held targets are **compositions of two latent atoms** with new reducers,
  `reducer(l_j(l_i(x)))` — depth-4 relative to the base DSL.
- Held tasks are calibrated so neither Gen-1 (71 atoms) nor Gen-2 (32 atoms)
  fits the visible splits; hidden evaluation is never consulted.
- Equal-size pools **K = 32**:
  - `PROPOSED`: 32 compositions sampled from the 64 pairs of discovered atoms.
  - `RANDOM`: 32 compositions sampled from the 1024 Gen-2 pairs.
  - `GEN1`/`G2`: predecessor controls.
- `phase_rsi_ho18.py`: preregistered 16-seed study.
- `verify_ho18.py`: standalone recomputation; 2/2 tamper mutations detected.

## 3. Raw results

| operator | held solve | ops/task |
|---|---:|---:|
| GEN1 (predecessor) | 0.0000 | 4800 |
| G2 (immediate predecessor) | 0.0000 | 3384 |
| **PROPOSED (discovered pairs)** | **0.5938** | **2492** |
| RANDOM (same size) | 0.0781 | 3330 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| PROPOSED − RANDOM | **+0.5156** | [0.4392, 0.5920] | 16/0/0 |
| PROPOSED − G2 | **+0.5938** | [0.5318, 0.6557] | 16/0/0 |

## 4. Gates

| gate | outcome |
|---|---|
| H1 GEN1 and G2 ≤0.10 | PASS (0.0000, 0.0000) |
| H2 PROPOSED − RANDOM ≥0.25 | PASS (+0.5156) |
| H3 PROPOSED ≥0.40 | PASS (0.5938) |
| H4 equal pool sizes (32) | PASS |

**Primary verdict: `CANDIDATE_GENERATION_SUPPORTED`.**

## 5. Compute and false positives

- 16 seeds; **224,093 actual ops**.
- 5 candidates were flagged by the independent evaluator and rejected. Accepted
  false solutions: **0**.
- PROPOSED is also the cheapest operator per task (2492 vs 3330/3384/4800),
  because constraining the composition space prunes wasted search.

## 6. What genuinely improved

1. **Candidate generation, not selection**: at equal pool size, compositions of
   dev-discovered atoms solve **0.594** of depth-4 held tasks versus **0.078**
   for random compositions (16/16 seeds).
2. **Predecessors floor**: neither Gen-1 nor Gen-2 can fit the held visible
   splits, so the gain is genuinely a new generation of composition.
3. **Efficiency**: PROPOSED is the cheapest operator per task; the discovered
   structure prunes search.
4. **Repeatable**: 16/16 paired wins, CI excludes 0.

## 7. What did not improve / remains unproven

- The latent set and the composition operator are hand-constructed; held targets
  are compositions of dev-discovered atoms by design. The comparison is a
  candidate-space containment test, not open-ended invention.
- No new atoms are invented; the system composes given primitives.
- No recursive improvement of the improvement process, no AGI, no external
  replication.

## 8. Exact next research objective

**Unlabeled vocabulary discovery.** Remove the dev task labels: give the system
only unlabeled residuals, require it to propose and cluster candidate atoms, and
compare against a random-clustering control of equal size on held tasks.
Controls: random clustering, full closure, Gen-1. Falsifier: discovered clusters
do not beat random on held tasks — which would locate the boundary between
guided selection and genuine unsupervised primitive discovery.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate candidate-generation result, not evidence of
general intelligence, open-ended invention, or recursive self-improvement.
