# CAIN-42 EVOLUTION REPORT — RSI-HO-21

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `236acb1a1`
**Evidence package:** `CAIN42_RSI_HO21_ACTIVE_2026-12-12/`
**Frozen verdict:** `ACTIVE_PROBING_SUPPORTED`

---

## 1. The limitation targeted

HO-20 showed that discovery works when the data identify the primitive, but the
system was *given* a separable dev set. The next step is to **engineer**
identifiability: choose probes that separate candidate hypotheses. This is the
first experiment in the lineage where the system designs its own observations.

## 2. What was built

- Candidate set: 103 Gen-1 ∪ Gen-2 atoms; readout `sum(atom(x))`.
- 8 hidden Gen-2 atoms, calibrated as separable under the probe pool.
- 200 short probe inputs (length 3–4); cap 20 queries.
- Modes: `PASSIVE` (fixed random order), `RANDOM` (random probe each step),
  `ACTIVE` (maximum entropy of the candidate partition).
- 12 seeds × 8 hidden atoms; 915 queries; 94,245 candidate observations.
- `phase_rsi_ho21.py`, `verify_ho21.py`, `reproduce_ho21.py`.

## 3. Raw results

| mode | success@5 | success@10 | mean queries |
|---|---:|---:|---:|
| PASSIVE | 0.833 | 0.927 | 3.865 |
| RANDOM | 0.833 | 0.938 | 3.854 |
| **ACTIVE** | **1.000** | **1.000** | **1.812** |

| paired (12 seeds) | estimate | 95% CI |
|---|---:|---|
| ACTIVE − PASSIVE success@5 | **+0.1667** | [0.0962, 0.2372] |
| ACTIVE − PASSIVE queries | **−2.052** | [−2.871, −1.233] |

## 4. Gates

| gate | outcome |
|---|---|
| H1 ACTIVE success@5 ≥0.95 | PASS (1.000) |
| H2 ACTIVE queries ≤0.75× PASSIVE | PASS (1.812 ≤ 2.899) |
| H3 ACTIVE success@10 ≥ PASSIVE −0.05 | PASS (1.000 ≥ 0.877) |
| H4 ACTIVE queries ≤0.85× RANDOM | PASS (1.812 ≤ 3.276) |

**Primary verdict: `ACTIVE_PROBING_SUPPORTED`.**

## 5. Compute and false positives

- 288 runs (3 modes × 8 hidden × 12 seeds); **915 queries**; **94,245
  candidate observations** (honest per-observation accounting).
- No accepted false identifications: success is defined as the unique consistent
  candidate equalling the hidden atom.

## 6. What genuinely improved

1. **Active experiment design works on this substrate**: information-guided
   probes cut the query cost by **~53%** (1.81 vs 3.87) and raise success at a
   5-query budget from 0.833 to 1.000 (paired +0.167, CI excludes 0).
2. **Non-inferiority at 10 queries**: active reaches 1.000; passive 0.927.
3. **Beats adaptive random**: active uses fewer queries than random-at-each-step
   (1.81 vs 3.85), so the gain is from information, not from adaptivity alone.
4. **Complements HO-20**: identifiability can be *engineered*, not only given.

## 7. What remains unproven

- The hidden atoms are calibrated as separable, and the candidate catalog and
  query pool are constructed; the readout is a fixed `sum`.
- No observation noise, no per-query cost, no unknown readout.
- No open-ended science, no recursive improvement of the improvement process,
  no AGI, no external replication.

## 8. Exact next research objective

**Costly, noisy queries and an unknown readout.** Add observation noise and a
per-query cost, and compare active design against passive under equal *cost*
(not equal query count). Controls: passive, random, greedy information gain,
and a cost-aware policy. Falsifier: a cost-aware active policy does not improve
cost-to-identify over passive. That is the step from idealized query selection
to experimental design under uncertainty and scarcity.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This is a constructed-substrate active-experiment-design result. It is not
evidence of general intelligence, open-ended scientific discovery, or recursive
self-improvement.
