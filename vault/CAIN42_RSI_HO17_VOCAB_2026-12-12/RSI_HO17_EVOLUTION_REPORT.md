# CAIN-42 EVOLUTION REPORT — RSI-HO-17

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `ad2bbfcb7`
**Evidence package:** `CAIN42_RSI_HO17_VOCAB_2026-12-12/`
**Frozen verdict:** `GUIDED_CONSTRUCTION_SUPPORTED`

---

## 1. The limitation targeted

HO-16 showed that a deeper, smaller successor catalog compounds coverage, but
the construction operator was fixed and random search matched it. The open
question was whether the successor can improve **how it constructs**: can dev
evidence select a reusable primitive vocabulary that transfers to new tasks and
beats a random operator of equal size?

## 2. What was built

- A latent vocabulary of 8 Gen-2 atoms shared by dev and held tasks.
- Dev tasks use each latent atom with two reducers; held tasks use the **same
  atoms with different reducers** (transfer, not memorization).
- Dev tasks are calibrated against Gen-1; hidden evaluation is never consulted.
- `GUIDED` selects the top-8 Gen-2 atoms by number of dev tasks solved.
  `RANDOM` selects 8 uniform atoms; `FULL` keeps all 32; `GEN1` is the
  predecessor control.
- `phase_rsi_ho17.py`: preregistered 16-seed study.
- `verify_ho17.py`: standalone recomputation of means, contrasts, recovery and
  gates; 2/2 tamper mutations detected.

## 3. Raw results

| operator | held solve | ops/task |
|---|---:|---:|
| GEN1 (71 atoms) | 0.0000 | 9600 |
| **GUIDED (8 atoms)** | **1.0000** | **1049** |
| RANDOM (8 atoms) | 0.1719 | 1559 |
| FULL (32 atoms) | 0.9961 | 3318 |

| contrast (16 paired seeds) | mean | 95% CI | W/T/L |
|---|---:|---|---|
| GUIDED − RANDOM | **+0.8281** | [0.7744, 0.8818] | 16/0/0 |
| GUIDED − GEN1 | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |

- Latent-vocabulary recovery: **8.0/8** (GUIDED) vs **1.375/8** (random).
- GUIDED matches FULL's coverage with 8 atoms instead of 32, at one third of
  FULL's ops.

## 4. Gates

| gate | outcome |
|---|---|
| H1 predecessor ≤0.05 | PASS (0.0000) |
| H2 GUIDED − RANDOM ≥0.30 | PASS (+0.8281) |
| H3 GUIDED ≥0.75 | PASS (1.0000) |
| H4 GUIDED ≥0.80×FULL and K ≤ |GEN2|/2 | PASS (1.000 ≥ 0.797; 8 ≤ 16) |
| H5 recovery ≥6/8 | PASS (8.0) |

**Primary verdict: `GUIDED_CONSTRUCTION_SUPPORTED`.**

## 5. Compute and false positives

- 16 seeds; **303,803 actual ops**.
- 1 candidate was flagged by the independent evaluator and rejected. Accepted
  false solutions: **0**.
- Dev-selection compute is charged in the totals.

## 6. What genuinely improved

1. **Process, not just coverage**: at equal catalog size, dev-guided selection
   beats random by **+0.828** (16/16 seeds). This is the first result in this
   lineage where the successor improves *which primitives it constructs*, not
   merely how many.
2. **Transfer**: the selected vocabulary solves held tasks that use the same
   atoms with **new reducers**, so the gain is not reducible to memorizing dev
   programs.
3. **Efficiency**: GUIDED (1049 ops/task) is cheaper than RANDOM (1559),
   FULL (3318) and GEN1 (9600) while matching the best coverage.
4. **Recovery**: GUIDED identifies 8/8 latent primitives from dev evidence;
   random recovers 1.375/8 on average.

## 7. What did not improve / remains unproven

- The latent vocabulary and the Gen-2 candidate pool are **hand-constructed**.
  GUIDED selects among given candidates; it does not propose new atoms.
- Transfer is to new reducers, not to a new atom family.
- No evidence of open-ended invention, recursive improvement of the improvement
  process, or AGI. The standing status is unchanged.
- No external replication or independent review.

## 8. Exact next research objective

**Vocabulary discovery without a fixed latent set.** Let the system propose its
own candidate atoms (from the base DSL and residual evidence) and discover a
shared vocabulary from *unlabeled* dev tasks, with a random-vocabulary control
at equal size. Controls: random vocabulary, full closure, Gen-1. Falsifier:
discovered vocabulary does not beat random on held tasks. That would locate the
boundary between guided selection and genuine primitive invention.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate process-improvement result, not evidence of
general intelligence, open-ended invention, or recursive self-improvement.
