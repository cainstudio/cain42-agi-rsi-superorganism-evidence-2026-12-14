# RSI-BUDGET-3 — identify in the query space, not in a probe sample

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BUDGET-3-QUERY-SPACE-CLOSURE` · **Prereg SHA-256:** `6c96977f5413f096…`
(RFC-3161 verified before the held seeds were drawn)
**Verdict:** **`QUERY_SPACE_CLOSURE_SUPPORTED`** — R1–R8 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

BUDGET-2 (`f80b6a06e`) closed the query-budget line with a headline: a calibrated rule cuts
planned queries 32 % and is universally safe, with post-identification error **0.000**. Its own
report flagged one untested link — `C0` is measured on a full 88-input check set, while a
deployment only gets a few probes.

A dev probe for this study found a **stronger** problem than the one flagged, and found it in
the previous cycle's *positive* result:

* at 8 probes the check criterion declared identification while the remaining candidates were
  still separable by an available query on 92 % of S2 tasks;
* BUDGET-2's error of 0.000 survived because the confirmation set had only 8 hidden examples —
  the test could not see the failure.

The defect is not the probe count. It is the **space in which equivalence is measured**. Two
candidates can be *probe-equivalent* (agree on the sampled inputs) while remaining
*query-distinguishable*. Certifying the former is unsound: the agent stops while it could still
learn, and it certifies a property of a sample rather than of the interface.

The principled alternative is already computable for free: elimination builds each candidate's
full prediction vector over the query pool. If all surviving candidates share one prediction
vector, **no available query separates them**. That is the strongest equivalence reachable
through the declared interface, and it needs no probe set at all.

## 2. Mechanisms

| object | definition |
|---|---|
| `cid(m)` | pool-relative behaviour class: candidate `m`'s prediction vector over all pool inputs |
| `kid(m)` | check-signature class on a probe sample (BUDGET-2) |
| **query-space closure** | identify iff all consistent candidates share one `cid` |
| hybrid budget | `ceil(log2 C0)+1` if `C0≤16` else `ceil(e_myopic)+1` (BUDGET-2) |
| **log budget** | `ceil(log2 C0)+1` — halving bound, guaranteed coverage |
| short pool | query pool truncated to lengths `< T` (impoverished-interface control) |

**Causal hypothesis.** Probe equivalence is strictly coarser than query-space equivalence.
Closing on the coarser relation can certify an equivalence the agent cannot verify, and the
error rate should rise as probe coverage falls. Closing on the query space removes the sample
from the decision entirely; its cost is one prediction scan that elimination already performs,
and its budget has a halving guarantee.

**Pre-registered falsifiable predictions.** Probe starvation produces refutable
identifications; closure produces none; closure is invariant to probe count; closure matches
the full-probe gold standard; closure is cheaper because the check scan disappears; and closure
**fails when the query space is impoverished** — the condition under which it is licensed.

## 3. Design and protection

* Spaces S1/S2/S3 = 28 / 444 / 1,412 programs (identical to BUDGET-2, so results are comparable).
* 6 held seeds derived from drand round `6725451`; 192 tasks per space per seed → **3,456 tasks**.
* 12 arms, fully paired on the same tasks (see table).
* **Primary endpoint: refutation rate.** After identification, the chosen hypothesis is
  searched for a counterexample over the agent's own accessible inputs (check set, query pool)
  and then 256 fresh inputs on the same grid. A refutation is a *witness*, not a statistic: it
  proves the identification was false. This removes the power problem that hid the BUDGET-2
  defect: it does not depend on a hidden sample size.
* Secondary: identification rate, exact correctness on 64 fresh hidden samples, planned
  budget, marginal and total charged ops.
* Statistics: exact McNemar on paired tasks; Holm across the five principal p-values; α = 0.05.
* Dev seeds (`31011`, `31012`) were used only to set thresholds and are reported in the prereg.
  No held task informed any threshold.

## 4. Result — 6 fresh seeds, 3,456 tasks

`refut` = fraction of identified tasks whose hypothesis has a counterexample. `prem` = identified
while still query-distinguishable (diagnostic; 0 for closure by construction).

### S1 — 28 programs, 5.3 candidates/task, C0(pool) 4.7
| arm | ident | refut | prem | queries | planned | marginal ops | total ops |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHECK_FULL_HYB (BUDGET-2) | 1.000 | 0.000 | 0.000 | 1.14 | 3.51 | 602 | 1,336 |
| CHECK_M2_LOG | 1.000 | 0.085 | 0.085 | 1.05 | 2.63 | 81 | 815 |
| CHECK_M8_LOG | 1.000 | 0.000 | 0.000 | 1.14 | 3.21 | 113 | 847 |
| **POOL_LOG** | **1.000** | **0.000** | **0.000** | 1.14 | 3.51 | **71** | **805** |
| BOTH_FULL_LOG | 1.000 | 0.000 | 0.000 | 1.14 | 3.51 | 602 | 1,336 |
| POOL_SHORT_LOG | 1.000 | **1.000** | 0.000 | 0.14 | 1.24 | 65 | 799 |

### S2 — 444 programs, 86.5 candidates/task, C0(pool) 64.5
| arm | ident | refut | prem | queries | planned | marginal ops | total ops |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHECK_FULL_HYB (BUDGET-2) | 0.996 | 0.000 | 0.000 | 3.19 | 4.94 | 8,996 | 20,940 |
| CHECK_M2_LOG | 0.998 | **0.462** | 0.495 | 2.06 | 4.71 | 331 | 12,274 |
| CHECK_M8_LOG | 1.000 | **0.116** | 0.145 | 2.92 | 5.92 | 865 | 12,808 |
| CHECK_M16_LOG | 1.000 | 0.014 | 0.025 | 3.16 | 6.55 | 1,559 | 13,503 |
| CHECK_M32_LOG | 1.000 | 0.000 | 0.000 | 3.20 | 7.09 | 2,944 | 14,887 |
| **POOL_HYB** | 0.996 | 0.000 | 0.000 | 3.19 | 4.94 | 175 | 12,119 |
| **POOL_LOG** | **1.000** | **0.000** | **0.000** | 3.20 | 7.44 | **176** | **12,119** |
| BOTH_FULL_LOG | 1.000 | 0.000 | 0.000 | 3.20 | 7.44 | 8,996 | 20,940 |
| POOL_SHORT_LOG | 1.000 | **1.000** | 0.000 | 1.00 | 4.92 | 152 | 12,095 |

### S3 — 1,412 programs, 282.2 candidates/task, C0(pool) 211.2
| arm | ident | refut | prem | queries | planned | marginal ops | total ops |
|---|---:|---:|---:|---:|---:|---:|---:|
| CHECK_FULL_HYB (BUDGET-2) | 0.999 | 0.000 | 0.000 | 3.19 | 5.97 | 29,450 | 68,183 |
| CHECK_M2_LOG | 0.995 | **0.140** | 0.153 | 2.78 | 4.90 | 931 | 39,664 |
| CHECK_M8_LOG | 1.000 | 0.007 | 0.008 | 3.17 | 7.27 | 2,654 | 41,388 |
| CHECK_M16_LOG | 1.000 | 0.000 | 0.001 | 3.19 | 8.07 | 4,912 | 43,646 |
| CHECK_M32_LOG | 1.000 | 0.000 | 0.000 | 3.19 | 8.74 | 9,427 | 48,161 |
| **POOL_HYB** | 0.999 | 0.000 | 0.000 | 3.19 | 5.97 | 397 | 39,130 |
| **POOL_LOG** | **1.000** | **0.000** | **0.000** | 3.19 | 8.79 | **397** | **39,130** |
| BOTH_FULL_LOG | 1.000 | 0.000 | 0.000 | 3.19 | 8.79 | 29,450 | 68,183 |
| POOL_SHORT_LOG | 1.000 | **1.000** | 0.000 | 1.00 | 4.96 | 348 | 39,081 |

*Refutation counts, S2:* `CHECK_M8` **134 / 1152**; `CHECK_FULL` **0 / 1152**; exact McNemar
**p ≈ 9×10⁻⁴¹**. `POOL_LOG` **0 / 3456 across all spaces**. `POOL_SHORT` **1152 / 1152**.

## 5. Hypotheses

| id | claim | result |
|---|---|---|
| R1 | probe starvation is unsound: `refut(CHECK_M8) ≥ 0.05` in S2 | ✅ **0.116** (134/1152) |
| R2 | closure is sound: `refut(POOL) ≤ 0.01` everywhere and ≥0.04 below `CHECK_M8` | ✅ **0.000** everywhere |
| R3 | the check set is redundant: `BOTH` matches `POOL` on refutation and identification | ✅ identical |
| R4 | coverage: `ident(POOL_LOG) ≥ 0.995` and `≥ ident(POOL_HYB)` | ✅ 1.000 vs 0.996/0.996/0.999 — **threshold**, paired p = 0.0625 (Holm 0.125), **not significant** |
| R5 | cost: total ≤0.90× and marginal ≤0.10× `CHECK_FULL` in S2,S3 | ✅ 0.579×/0.574× total; 0.0196×/0.0135× marginal |
| R6 | span is necessary: `refut(POOL_SHORT) ≥ 0.50` | ✅ **1.000** in S2 and S3 |
| R7 | closure matches the full-probe gold standard | ✅ 0.000 vs 0.000 |
| R8 | dose response: refutation non-increasing in probe count | ✅ 0.462 → 0.116 → 0.0139 → 0 → 0 |

**Verdict: `QUERY_SPACE_CLOSURE_SUPPORTED`.**

## 6. What the data establish

1. **Probe equivalence is an unsound identification criterion, and the dose response names the
   cause.** Refutation falls monotonically as probes rise (S2: 0.462 at 2, 0.116 at 8, 0.014 at
   16, 0 at 32 and at the full 88). The failure is *not* "too few probes"; it is that a sample
   certifies a property of the sample. **More probes reduce the error but do not create a
   guarantee** — at m = 8 the failure is still 11.6 %.
2. **The failure is non-monotone in problem size, which is why it hid.** At 1,412 programs,
   8 probes leave so many classes that closure is rarely accidental (0.7 %); at 444 programs it
   collapses often (11.6 %). Starvation is most dangerous in the mid-range where the probe
   partition coarsely matches the true one. A large-space benchmark would have missed it.
3. **Query-space closure is sound, probe-free, and cheaper.** 0/3,456 refutations, identical to
   the full-probe gold standard, at **42 % fewer total charged ops** and **51–74× fewer
   identification-layer ops** (S2: 8,996 → 176; S3: 29,450 → 397). The saving is exactly the
   redundant check scan; the prediction matrix was already being computed for elimination.
4. **The probe set adds nothing.** `BOTH_FULL_LOG` is bit-identical to `POOL_LOG` on every
   endpoint and costs 1.73× as much. In these spaces the pool already separates the behaviour
   classes; the check set re-derived the same partition.
5. **The halving bound is free.** `POOL_LOG` and `POOL_HYB` make the *same* mean number of
   queries (3.20 vs 3.19) because the loop exits on closure — the log rule is a ceiling, not a
   cost — while `POOL_LOG` identifies 5 more tasks. BUDGET-2 needed the tight myopic estimator
   only to compensate for a criterion that terminates unreliably. With a sound criterion the
   guaranteed bound is affordable.
6. **Closure is licensed only by span.** With the query pool truncated to lengths `< T`,
   `C0` collapses (S2: 64.5 → 10.3) and closure certifies a false equivalence on **100 %** of
   tasks. The same mechanism that makes probe closure unsound makes an impoverished query space
   unsound: soundness is a property of the equivalence relation's span, not of the evidence
   volume.

## 7. Honest limits and threats to validity

* **The check set is not perfectly redundant.** `cid` had fewer classes than `kid` on a minority
  of dev tasks (24/288). R3 is an equality of *outcomes*, not a proof that the two relations
  coincide.
* **No witness is not a proof.** Refutation searches the check set, the pool and 256 fresh
  inputs on the declared grid. A hypothesis that differs only outside that set would pass. The
  exploratory probe below extends the search off-support and still finds nothing, which
  strengthens but does not close this gap.
* **Synthetic, self-constructed families.** All spaces are length-threshold reducers built by
  the same team; there is no external benchmark, reviewer or replication. One host.
* **R4 is a threshold pass, not a demonstrated advantage.** The paired difference between
  `POOL_LOG` and `POOL_HYB` rests on 5 discordant tasks (p = 0.0625 raw, 0.125 Holm).
* **Seed heterogeneity.** The S2 starvation rate at m = 8 ranges 0.042–0.286 across the six
  held seeds. It is never zero, but its magnitude is seed-dependent.
* **`premature` is 0 for closure by construction** and is reported only as a manipulation check,
  never as evidence.
* **The pool is externally supplied.** The result says closure over a *separating* pool is
  sound and cheap; it does not say an agent can construct a separating pool. That is the next
  question, and `POOL_SHORT` shows what happens when it cannot.
* **Verifier history (disclosed).** The preregistration froze `verify_budget3_offline.py` by
  hash. v1 crashed on its aggregate cross-check (missing `programs` / `c0_short_mean`) and
  mis-keyed raw rows because the frozen runner does not store the seed on each row. v1 never
  produced a verdict and was never used to alter a result. `verify_budget3_offline_v2.py`
  corrects only those verifier defects, adds a verified block-structure check that recovers the
  seed of every row, and leaves v1 unmodified so its frozen hash still validates. This is a
  deviation from "freeze the checker" and is recorded rather than hidden.
* **Not third-order RSI.** This is a correctness-plus-efficiency result in the
  active-identification layer. It does not show that CAIN improves its own improvement process.

## 8. Verification and compute

`verify_budget3_offline_v2.py` — zero CAIN imports — re-implements the DSL, task generator,
criteria, budgets, elimination loop and refutation audit; checks the prereg hash, status line,
external count and code hashes; rebuilds a deterministic subsample and compares candidate
counts, `C0` and shared ops; **replays 336 arm-runs** against the recorded rows;
**re-derives 54 refutations** and re-evaluates **54 witnesses**; recomputes every aggregate from
the raw rows; and recomputes all flags and the verdict independently.

**Result: `BUDGET3 VERIFIED`.** Python 3.14.4.

Compute, fully charged: **229,122,059** agent primitive applications (fit, prediction matrix,
probe/check signatures, every query label, every hidden verification) plus **16,159,602**
refutation-audit applications reported separately as evaluation cost. 0 model calls. The
per-task cost of the recommended mechanism is *lower* than BUDGET-2's despite the larger study
(12 arms × 3,456 tasks).

## 9. Gates

| gate | status |
|---|---|
| D. Composition-preserving selection | unchanged |
| E. Superior selection | **PASS (bounded)** — closure matches the full-probe gold standard at 0.58× total cost, 0/3,456 refuted |
| G. Capability per compute | **PASS (bounded)** — 42 % fewer total ops, 51–74× fewer identification-layer ops, equal or better identification |
| I. Third-order RSI | **FAIL/PARTIAL — unchanged** |
| O. External replication | **FAIL (0)** |

No status promotion. AGI is not established.

## 10. Exploratory off-support probe (not confirmatory)

The confirmatory evaluation lives on the same length grid as the pool, so "zero refutation"
could be a support artifact. A post-hoc probe re-ran `POOL_LOG` and `CHECK_FULL_LOG` on 864
identifications (2 held seeds × 3 spaces × 144 tasks) and searched 512 inputs with lengths
`2T+7 … 4T` — outside the pool's span.

**Result: 0 refutations for both arms.** The identified program was the true function globally,
not a support-local proxy. The probe did not falsify closure; it removed the most obvious
explanation for the result and **redirected** the next question: the binding dependency is not
the evaluation support, it is that a *separating query pool was handed to the agent*.

## 11. Exact next objective — RSI-BUDGET-4: can the agent build its own query space?

`POOL_SHORT` shows closure is unsound when the interface is impoverished, and the exploratory
probe shows the agent needs no help when the interface is good. The open question is whether the
agent can **manufacture the interface** — synthesise discriminating inputs itself and certify
closure without a human-supplied pool.

Preregister a study that removes the given pool from the identification path:

1. **Self-generated queries.** The agent constructs inputs from the declared input type (integer
   lists), choosing them greedily to split the current version space, with no access to the
   handed pool. Charge every construction and every prediction.
2. **Three interface conditions.** (a) full pool, (b) short-only pool, (c) *no* pool — the agent
   must generate everything.
3. **Primary endpoint.** Refutation rate, as here. Prediction: self-generated closure matches
   the oracle-pool closure in (a), and **restores soundness from 1.000 to ≤0.02 refutation in
   (b) and (c)** at a measured scan cost.
4. **Falsifier.** If self-generated queries fail to recover soundness in (b)/(c), the conclusion
   is that closure soundness requires an externally certified separating set, which is a real
   ceiling on autonomous identification and must be stated as such.
5. External stays 0. Add this study to the reproduction kit.

## 12. Evidence

* `CAIN42_RSI_BUDGET3_QUERY_SPACE_2026-12-14/`
  * `BUDGET3_PREREGISTRATION.json` / `.tsq` / `.tsr` (RFC-3161 verified)
  * `BUDGET3_RESULTS.json` — 3,456 raw rows, 12 arms, witnesses, per-seed aggregates
  * `BUDGET3_DEV.json` — dev base rates frozen into the prereg
  * `run_budget3.py` — driver with `--resume` checkpointing
  * `verify_budget3_offline.py` (v1, frozen by hash) and `verify_budget3_offline_v2.py` (verifier of record)
  * `explore_offsupport.py` / `EXPLORATORY_OFFSUPPORT.json` — labelled exploratory
  * `RAW_RUN_LOG.txt`
* Code: `cain/meta_evo_v10/probe_starvation.py`
* Seal: RFC-6962 Merkle + internal Ed25519 (`package_evidence.py`). A valid seal proves
  integrity of the recorded evidence at sealing time; it does not prove scientific truth and is
  not an external CA signature.
