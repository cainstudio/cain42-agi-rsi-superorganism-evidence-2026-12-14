# PLACEBO-LEVER CONTROL — THE DISCOVERED LEVERS ARE CAUSAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

`M2_AB600` beats the compute-matched control by +0.43. Is the gain caused by
the **specific levers the meta phase discovers**, or would any lever set of the
same size — or merely the extra meta computation — produce it?

## 2. Design

For each of 32 fresh seeds:

1. run the M2 meta phase (meta 5200, task 600) and record the adopted map;
2. count its active levers `k`;
3. build a **placebo map** with `k` uniformly random levers from the catalog;
4. evaluate the real map, the placebo map, and the CM control on the same
   protected 5-domain tasks.

The placebo is exactly count-matched, so any difference is attributable to
**which** levers were discovered, not how many.

## 3. Result

| Arm | Solve | Levers | Full ops | FP |
|---|---:|---:|---:|---:|
| **M2 (discovered)** | **0.7783** | 5.38 | 25,501 | 0 |
| PLACEBO (random, same k) | 0.4271 | 5.38 | 22,084 | 0 |
| COMPUTE_MATCHED | 0.3586 | 0 | 26,071 | 0 |

- **M2 − PLACEBO = +0.3512** (95% CI +0.2690 to +0.4334; **29/32 wins**).
- **PLACEBO − CM = +0.0685** (95% CI −0.0161 to +0.1530; **16/32 wins** — a coin flip).
- False positives: **0**.
- **Verdict: `DISCOVERED_LEVERS_CAUSAL`.**

## 4. Interpretation

| Claim | Status |
|---|---|
| The specific discovered lever set carries the capability | **YES** (+0.351 over matched placebo) |
| Any same-count random lever set carries it | **NO** (indistinguishable from CM) |
| The gain is explained by extra meta compute alone | **NO** (placebo spends nearly the same meta ops) |
| Levers are only redundant complexity | **NO** (they are load-bearing) |

This closes the main causal gap in the M2 result: the advantage is not a
compute artifact, a lever-count artifact, or a benchmark artifact of running
more search. The meta phase is selecting *useful* levers.

## 5. Boundary

- This is an internal control, not external replication.
- It establishes causality for the M2 architecture on this task family.
- It does not establish that M2's meta phase is *optimal*, only that its
  selections are causal.
- External replication remains **0**.

## 6. Evidence

- `RSI_HO7_PLACEBO_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_PLACEBO_RESULTS.json`
- `verify_ho7_placebo.py` → INTEGRITY PASS (15/15 checks)
- Code: `cain/meta_evo_v5/phase_rsi_ho7_placebo.py`
- External replication: **0**
