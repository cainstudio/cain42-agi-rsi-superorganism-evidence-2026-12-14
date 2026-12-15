# RSI-HO-21 — ACTIVE PROBE DESIGN FOR PRIMITIVE IDENTIFICATION

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`ACTIVE_PROBING_SUPPORTED`**
**Prereg SHA-256:** `48d780e14f2d815fb2e89ca55151052407c5a476edb607c93346210384c608ca`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Hidden atoms are calibrated as separable; the candidate
> catalog, query pool and fixed `sum` readout are constructed. The gain is in
> query efficiency and low-budget accuracy, not open-ended science.

## 1. Design

Candidate set: Gen-1 ∪ Gen-2 (103 atoms). The system observes `sum(atom(x))`
for inputs it chooses. Hidden atoms are separable under the query pool.
Modes share the query budget; ACTIVE maximizes partition entropy.

## 2. Results

| mode | success@5 | success@10 | mean queries |
|---|---:|---:|---:|
| PASSIVE | 0.833 | 0.927 | 3.87 |
| RANDOM | 0.833 | 0.938 | 3.85 |
| ACTIVE | 1.000 | 1.000 | 1.81 |

- Paired ACTIVE − PASSIVE gain@5: **+0.1667** (95% CI [0.09617, 0.237163]).
- Paired query difference (ACTIVE − PASSIVE): **-2.052** (95% CI [-2.870802, -1.233364]).

## 3. Gates

| gate | outcome |
|---|---|
| H1_accuracy5 | PASS |
| H2_efficiency | PASS |
| H3_non_inferior10 | PASS |
| H4_vs_random | PASS |

## 4. Compute

- 288 runs; 915 queries; 94,245 candidate observations.

## 5. Interpretation and limits

If supported, the system improves identification by choosing informative
probes, not by receiving more examples. The hidden set is calibrated for
separability; the candidate catalog and query pool are constructed. This
is active experiment design on a constructed substrate, not open-ended
science. No external replication (0).

## 6. Exact next experiment

**Costly, noisy queries and a larger hypothesis space.** Add observation
noise and per-query cost, and compare active design against passive under
equal cost. Falsifier: active design does not improve cost-to-identify.
