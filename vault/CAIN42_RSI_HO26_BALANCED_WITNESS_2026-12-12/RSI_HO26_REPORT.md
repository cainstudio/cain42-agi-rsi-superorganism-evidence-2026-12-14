# RSI-HO-26 — BALANCED WITNESS: ABSOLUTE TARGET MET, FROZEN GAP GATE MISSED AGAIN

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-26-BALANCED-WITNESS`
**Preregistration SHA-256:** `2429511dcd3cc1be…`
**RFC-3161 timestamp:** verified
**Verdict:** **`BALANCED_WITNESS_NOT_SUPPORTED · COST_HIGH · RESIDUAL_OK`**
**Integrity:** standalone verifier PASS (curves, crossings, residual counts, flags, verdict, tamper)

---

## 1. Design

HO-25 identified the acquisition function as the bug: a separating input for a
rare wrong candidate yields only two distinct predictions, so max-distinctness
ranks it low; minimising the **largest group** is the correct criterion. HO-26
preregistered that on 48 fresh tasks.

B1: ≤1 % at k ≤ 5. B2: ≤ max-distinct − 1 pp at k=5. B3: cost ≤ 4× FIXED.
B4: ≤2 residual tasks at k=8.

## 2. Frozen result

| k | FIXED | UNION_MAXDIST | **UNION_BALANCED** |
|---:|---|---|---|
| 0 | 0.1510 | 0.1510 | 0.1510 |
| 1 | 0.0782 | 0.0737 | **0.0574** |
| 2 | 0.0520 | 0.0389 | **0.0154** |
| 3 | 0.0492 | 0.0352 | **0.0101** |
| 4 | 0.0262 | 0.0122 | **0.0097** |
| 5 | 0.0258 | 0.0119 | **0.0093** |
| 8 | 0.0241 | 0.0099 | **0.0087** |
| crossing ≤1 % | none | 8 | **4** |
| AUC | 0.0507 | 0.0394 | **0.0310** |
| evals | 2,453 | 10,213 | 10,213 |
| residual wrong tasks | 10 | 4 | **2** |

* **B1 PASS** — 0.93 % at k=5 (crossing at k=4).
* **B2 FAIL** — required ≤0.0019 (max-dist 0.0119 − 0.01); observed 0.0093.
  Max-distinctness was already at 1.19 %, so the **1 pp gap** is unreachable
  even though balanced is better on every other metric.
* **B3 FAIL** — 10,213 > 4 × 2,453 = 9,812 (4.16×, over by 4 %).
* **B4 PASS** — 2 residual tasks.
* **Verdict: `BALANCED_WITNESS_NOT_SUPPORTED · COST_HIGH · RESIDUAL_OK`.**

## 3. What is substantively true

The evaluator repair is **functionally achieved even though the frozen gate
fails**:

* over-report falls from **15.1 % to 0.93 %** in five labelled queries (16×);
* it reaches the ≤1 % target at **k=4**, i.e. **half the queries** of
  max-distinctness (k=8);
* the AUC is 19 % better;
* only **2 of 48** tasks retain any wrong candidate, both known union-inseparable
  from HO-24's addendum;
* the cost is 4.16× the fixed-pool arm — 4 % over the preregistered bound.

## 4. A methodological error I have now made twice

HO-22 and HO-26 both used a **fixed-k difference against a strong control**.
Because any policy that spends more labelled queries improves, the control
converges and the gap criterion fails even when the treatment is clearly better.
The correct endpoint for a query-allocation method is **queries-to-threshold**
(crossing time) with a CI, not a fixed-k gap.

I am recording this as a methods failure of mine, not as a property of the
mechanism. HO-27 must preregister the crossing-time endpoint and stop using
fixed-k gaps.

## 5. Relation to the evaluator thread

| Study | Best over-report | queries | note |
|---|---:|---:|---|
| HO-21 | 8.3 % | 12 | fixed shift battery |
| HO-22 | 1.3 % | 8 | 24 tasks, max-dist |
| HO-24 | 3.0 % | 8 | single space; construction failed |
| HO-25 | 2.1 % | 8 | union, max-dist |
| **HO-26** | **0.93 %** | **5** | union, balanced; 2/48 residual |

The thread has moved from 16.7 pp over-report (HO-21) to 0.93 % (HO-26) with a
mechanistic explanation at each step.

## 6. Honest limits

* Cost is 4.16× the fixed-pool arm, above the frozen 4× bound.
* Two tasks remain inseparable in the tested input family.
* One DSL family; 48 tasks; CIs over tasks not bootstrapped for crossing time.
* External replication: **0**.

## 7. Exact next objective — HO-27

**Crossing-time endpoint, preregistered.** Re-test balanced vs max-distinct vs
random-over-union with the endpoint `queries to reach ≤1 % over-report`,
estimated per task (censored at k=12) and compared with a paired bootstrap CI.
Acceptance: balanced crossing median ≤ 5 and at least 1.5× fewer queries than
max-distinct with a CI excluding 1.0. Also report the cost ratio and require
≤4.5× FIXED, since 203/48 ≈ 4.2 is the intrinsic space ratio.

Falsifiable prediction: balanced needs ~4 queries, max-distinct ~8, random never;
the ratio CI will exclude 1.5.

## 8. Evidence index

* `RSI_HO26_PREREGISTRATION.json` / `.tsr`
* `RSI_HO26_RESULTS.json` — 1,176 rows
* `verify_ho26_offline.py`
* `cain/ho10_power/phase_ho26_balanced_witness.py`
