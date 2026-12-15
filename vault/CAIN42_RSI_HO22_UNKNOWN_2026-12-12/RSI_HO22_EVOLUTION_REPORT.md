# CAIN-42 EVOLUTION REPORT — RSI-HO-22

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `6b5ed7e3c`
**Evidence package:** `CAIN42_RSI_HO22_UNKNOWN_2026-12-12/`
**Frozen verdict:** `UNKNOWN_READOUT_ACTIVE_SUPPORTED`

---

## 1. The limitation targeted

HO-21 showed active probe design can identify a primitive when the readout
(`sum`) is known. HO-22 removes that help: the system must infer **both** the
atom and the reducer from scalar observations, a 1,133-hypothesis space.

## 2. What was built

- Hypotheses: 103 atoms × 11 reducers = **1,133**.
- Observation: `reducer(atom(x))`; neither component known.
- 8 hidden pairs, separable via a fixed **13-probe diagnostic library** included
  in every 600-probe pool.
- Modes: `PASSIVE` (fixed random order), `RANDOM` (adaptive random), `ACTIVE`
  (max entropy of the hypothesis partition).
- 12 seeds × 8 hidden pairs; 1,764 queries; `phase_rsi_ho22.py`,
  `verify_ho22.py`, `reproduce_ho22.py`.

## 3. Raw results

| mode | success@10 | success@20 | mean queries |
|---|---:|---:|---:|
| PASSIVE | 0.708 | 0.760 | 8.000 |
| RANDOM | 0.760 | 0.792 | 7.375 |
| **ACTIVE** | **1.000** | **1.000** | **3.000** |

| paired (12 seeds) | estimate | 95% CI |
|---|---:|---|
| ACTIVE − PASSIVE success@10 | **+0.2917** | [0.2526, 0.3308] |
| ACTIVE − PASSIVE queries | **−5.000** | [−5.589, −4.411] |

## 4. Gates

| gate | outcome |
|---|---|
| H1 ACTIVE success@10 ≥0.90 | PASS (1.000) |
| H2 ACTIVE − PASSIVE ≥0.20 | PASS (+0.2917) |
| H3 ACTIVE queries ≤0.75× PASSIVE | PASS (3.000 ≤ 6.000) |
| H4 ACTIVE success@20 ≥0.95 | PASS (1.000) |

**Primary verdict: `UNKNOWN_READOUT_ACTIVE_SUPPORTED`.**

## 5. Compute and false positives

- 288 runs; **1,764 queries**; 1,133 hypotheses.
- No accepted false identifications: success is the unique consistent
  hypothesis equalling the hidden pair.

## 6. What genuinely improved

1. **Active design scales to an unknown readout**: both the atom and the reducer
   are identified, in **3.0 queries** vs 8.0 passive and 7.4 adaptive random.
2. **Low-budget accuracy**: success@10 rises from 0.708 (passive) to 1.000
   (active); paired gain +0.292, CI excludes 0.
3. **Information, not adaptivity**: active beats random-at-each-step by ~4.4
   queries, so the gain is from partition entropy, not from being adaptive.
4. **Extends HO-21** from a known readout (103 candidates) to an unknown readout
   (1,133 hypotheses) without loss of identification at the same cap.

## 7. What remains unproven

- The 13-probe diagnostic library is constructed and included in every pool;
  hidden pairs are calibrated as separable via it.
- No observation noise, no per-query cost, no unknown input domain.
- No open-ended science, no recursive improvement of the improvement process,
  no AGI, no external replication.

## 8. Exact next research objective

**Noise and cost.** Add observation noise and a per-query cost, then compare a
cost-aware active policy (information gain per unit cost) against passive and
cost-blind active at equal **cost** (not equal query count). Controls: passive,
random, cost-blind active, cost-aware active. Falsifier: the cost-aware policy
does not improve cost-to-identify over the alternatives. That is the step from
idealized query selection to experimental design under uncertainty and scarcity.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate active-experiment-design result. It is not
evidence of general intelligence, open-ended scientific discovery, or recursive
self-improvement.
