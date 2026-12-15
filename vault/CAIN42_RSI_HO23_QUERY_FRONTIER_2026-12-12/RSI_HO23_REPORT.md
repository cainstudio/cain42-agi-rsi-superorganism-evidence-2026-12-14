# RSI-HO-23 — QUERY FRONTIER: WITNESS SEARCH PLATEAUS AT 3 %, NOT 1 %

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-23-QUERY-FRONTIER`
**Preregistration SHA-256:** `d59ccd4ca432c3c2…`
**RFC-3161 timestamp:** verified
**Verdict:** **`WITNESS_NOT_EFFICIENT`**
**Integrity:** standalone verifier PASS (full curve replay, crossing, flags, verdict, residual-error counts, tamper)

---

## 1. What this cycle tested and why

HO-22's frozen gate (a 5 pp gap at *k*=8) was mis-specified because random
probing also improves with more labels. HO-23 replaced it with the correct
operationalisation: the full over-report versus oracle-query curve for witness
versus random probing on **48 fresh tasks**, with cluster-bootstrap CIs, and the
number of queries each needs to reach ≤1 %.

## 2. Result

| k | WITNESS over-report (95 % CI) | RANDOM over-report (95 % CI) |
|---:|---|---|
| 0 | 0.1586 (0.088–0.241) | 0.1586 (0.087–0.235) |
| 1 | **0.0696** (0.028–0.119) | 0.1463 (0.077–0.223) |
| 2 | **0.0348** (0.011–0.065) | 0.1462 (0.077–0.223) |
| 4 | **0.0301** (0.007–0.059) | 0.1314 (0.064–0.208) |
| 8 | **0.0299** (0.007–0.059) | 0.1226 (0.060–0.196) |
| 12 | **0.0299** (0.007–0.059) | 0.1107 (0.056–0.175) |

* WITNESS **AUC 0.0435** vs RANDOM **0.1292** — a 3.0× better curve.
* WITNESS cuts over-report **5.3×** (0.1586 → 0.0299) in five queries.
* But it **plateaus at 3.0 %** and never reaches 1 %.
* **E1 FAIL** (never ≤1 %), **E2 FAIL** (no crossing) → `WITNESS_NOT_EFFICIENT`.

## 3. Why it plateaus — the mechanism

Residual state at *k*=12:

| | WITNESS | RANDOM |
|---|---:|---:|
| tasks with a **wrong** survivor | **8 / 48** | 17 / 48 |
| mean residual wrong candidates | **0.69** | 6.50 |
| tasks with >1 survivor | 36 / 48 | 36 / 48 |
| tasks fully resolved to one correct program | 10 / 48 | 10 / 48 |

The plateau has two distinct causes, and they must not be conflated:

1. **Wrong candidates survive only where no probe in the pool separates them.**
   Eight tasks keep a wrong candidate that agrees with the truth on *all 48 pool
   inputs*. Witness *selection* cannot fix this — the discriminator is outside
   the pool.
2. **Large residual classes are mostly correct equivalents, not errors.**
   Mean residual class size is 45 but mean residual *wrong* candidates is 0.69.
   Many distinct atoms compute the same function; class size measures ambiguity,
   not error.

So the correct repair is **witness construction** (synthesise an input that
separates two specific functions), not witness selection from a fixed pool.

## 4. This falsifies HO-22's apparent size

HO-22 reported 1.29 % at *k*=8 on 24 tasks; HO-23 gets 2.99 % at *k*=12 on 48
tasks with a fresh pool. The difference is **pool coverage**, not noise: the
effect is bounded by how discriminating the probe pool happens to be. HO-22's
number was therefore not robust, and this study is the correct estimate.

## 5. Honest limits

* One DSL family; the 3 % floor is family- and pool-specific.
* Fixed 48-input probe pool by design (that is the object of study).
* 48 tasks; bootstrap CIs over tasks reported per k.
* External replication: **0**.

## 6. Exact next objective — HO-24

**Witness construction by differential input search.** For each surviving
candidate set, synthesise a distinguishing input directly: search short
sequences (length 1–8, small value range) for an input where two survivors
disagree, instead of selecting from a fixed pool. Because these are simple
compositional functions, a distinguishing input usually exists among very short
sequences.

Acceptance: over-report ≤ 1 % on 48 fresh tasks with ≤ 8 constructed witnesses,
and a compute-matched fixed-pool control that stays above 2 %. Falsifiable
prediction: construction drives the residual to near zero on the 8 tasks that
selection could not resolve; if it does not, the residual wrong candidates are
behaviourally identical to the target on *all* inputs of the tested domain and
the evaluator is at its information-theoretic limit.

## 7. Evidence index

* `RSI_HO23_PREREGISTRATION.json` / `.tsr`
* `RSI_HO23_RESULTS.json` — all 1,248 strategy × k × task rows
* `verify_ho23_offline.py`
* `cain/ho10_power/phase_ho23_query_frontier.py`
