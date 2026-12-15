# RSI-HO-22 — ACTIVE IDENTIFICATION WITH AN UNKNOWN READOUT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`UNKNOWN_READOUT_ACTIVE_SUPPORTED`**
**Prereg SHA-256:** `2f816aa9968cd1f96d1cf8da285c846549441f6ca654b9fbb1bde01057674d67`
**RFC 3161:** verified (https://timestamp.sectigo.com)

> **Reading note.** Hypotheses are (atom, reducer) pairs. A fixed 13-probe
> diagnostic library is included in every pool and hidden pairs are calibrated
> as separable via it; active selection finds it, passive often misses it. There
> is no observation noise or query cost.

## 1. Design

Hypotheses are (atom, reducer) pairs: 103 x 11 = 1,133. The system observes
`reducer(atom(x))` but neither component is known. Hidden pairs are
calibrated as separable via a fixed diagnostic probe library included in
every pool. PASSIVE / RANDOM / ACTIVE share the query budget; active can
select the diagnostic probes, passive may not.

## 2. Results

| mode | success@10 | success@20 | mean queries |
|---|---:|---:|---:|
| PASSIVE | 0.708 | 0.760 | 8.00 |
| RANDOM | 0.760 | 0.792 | 7.38 |
| ACTIVE | 1.000 | 1.000 | 3.00 |

- Paired ACTIVE − PASSIVE gain@10: **+0.2917** (95% CI [0.252562, 0.330771]).
- Paired query difference: **-5.000** (95% CI [-5.589494, -4.410506]).

## 3. Gates

| gate | outcome |
|---|---|
| H1_accuracy10 | PASS |
| H2_gain10 | PASS |
| H3_efficiency | PASS |
| H4_capability20 | PASS |

## 4. Compute

- 288 runs; 1,764 queries; 1133 hypotheses.

## 5. Interpretation and limits

If supported, active design scales to an unknown readout: the system
identifies both the atom and the reducer with fewer queries than passive.
The hidden set is calibrated as separable; the candidate catalog and probe
pool are constructed. No noise or query cost. No external replication (0).

## 6. Exact next experiment

**Noise and cost.** Add observation noise and per-query cost, then compare a
cost-aware active policy against passive at equal cost. Falsifier: the
cost-aware policy does not improve cost-to-identify.
