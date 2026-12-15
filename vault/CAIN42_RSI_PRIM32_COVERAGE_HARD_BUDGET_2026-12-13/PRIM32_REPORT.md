# RSI-PRIM-32 — Default-Relative Coverage, Hard Budgets, Failure Probes, and Sub-Invention Inheritance

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-32-DEFAULT-RELATIVE-COVERAGE-AND-HARD-BUDGET`
**Attempt:** 1 (single frozen confirmatory run; no retry)
**Parent:** PRIM-31 (`7d4793009`)
**Prereg payload SHA-256:** `3f4d68660416ec6953784ceca24b31f3dd97dc2e822fe7e11d7e0383aeaf7a97`
**Prereg file SHA-256:** `5e24863c004d192e36d0571da5922bb68bfe11b36a2d794db4981459dc913d45`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**Confirmatory wall time:** `367.4 s` · **External replications:** `0` · **Model calls:** `0`

**Verdict:** **`COVERAGE_AND_INHERITANCE_NOT_SUPPORTED`**

The preregistered rule requires H1–H3, H5 and H6 for PARTIAL. H1, H2, H5 and H6 pass; **H3 (new S4 order) fails** and H4 (hard budget) fails. The negative result is preserved; no retry.

---

## 1. What PRIM-32 repaired

PRIM-31 failed because its coverage constraint was measured against 90% of the best fixed strategy per regime, a frontier the default itself could not meet. PRIM-32 changed the rule to **default-relative coverage**: a candidate may be no more than 0.05 below the *current default* on every development and probe regime, and may not disable a strategy that uniquely solves a probe task.

It also added:

1. **Known-failure probes.** The two PRIM-31 false positives were isolated exactly: both were `NOISE` tasks where `LINEAR` accepted a spurious 2-term program containing `(min//range)`. They are now permanent probe tasks.
2. **A hard budget.** Per-strategy upper-bound costs are estimated on the probe battery; a strategy is skipped if its bound exceeds the remaining budget. Realized ops therefore stay inside the budget.
3. **Sub-invention inheritance.** A program discovered by the trigger on a new factor pair is added to the lineage library and reused on a second task with the same pair.

---

## 2. Confirmatory result

Selected policy: `window=128`, `λ=2e-6`, relation and primitive enabled, `routing=score`, no fallback.

| H | Prediction | Result |
|---|---|---|
| **H1** preserve S1/S2 | solve ≥ S2 − 0.01; FA ≤ S2 − 0.05 or solve +0.02 | **PASS** — solve `0.858` vs `0.839`; FA `0.204` vs `0.432`; paired `13–1–10`, `p=0.00183` |
| **H2** independent S3 | same, solve ≥ S2 − 0.02 | **PASS** — solve `0.857` vs `0.866`; FA `0.277` vs `0.572`; FP `0` vs `0.167` |
| **H3** new S4 | same | **FAIL** — solve `0.782` vs `0.853`; ADD `0.43` vs `0.92`; FA `0.356` vs `0.536` |
| **H4** hard budget 2× | realized ops ≤2.1× and solve ≥ best frozen + 0.05 | **FAIL** — `0.389` vs best frozen `0.444` at `203` ops (cap `388`) |
| **H5** inheritance | solve ≥0.80; ops ≤0.50× flat | **PASS** — `48/48` at `24.0` ops vs `910.0` flat (`0.026×`); `48/48` direct library hits |
| **H6** failure probes | 0 false positives on the two known tasks | **PASS** — both solved by `BRQ`, 0 FP |

---

## 3. What the failure teaches

### 3.1 Default-relative coverage works — on the regimes it saw

The selector found an eligible policy, preserved solve on S1/S2 and S3, and cut false alarms by `0.228` and `0.295` respectively. The paired hold solve test is `13–1–10` (`p=0.00183`). This is a genuine reliability improvement over the PRIM-30/31 default, not a score-maximizing artifact.

### 3.2 A single global window trades reliability for adaptation

The selected `window=128` is slow to forget. On S4, the `ADD` block arrives after a long prior history; the policy keeps stale strategy weights and solves only `0.43` of ADD versus the default's `0.92`. The S4 order was not represented in development, and the default-relative constraint could not see the loss.

The lesson is not “use a smaller window”; it is that **one global window is not enough**. A change-point detector should shorten the window when a shift is detected and lengthen it in stationary stretches. That is the next experiment.

### 3.3 Hard budgets are enforceable but not yet useful

The upper-bound cost model worked: the 2× arm realized `203` ops against a `388` cap. But at that budget the adaptive portfolio cannot beat the best frozen controller (`0.389` vs `0.444`). The honest conclusion is that **compute-matched adaptation is not demonstrated**; the adaptive advantage lives at much higher operation counts.

### 3.4 The failure probes are fixed

Both known PRIM-31 false positives are now solved correctly by `BRQ`, not accepted by a spurious `LINEAR` program. The policy routes away from the overfitting linear solver on those tasks. This is a real correction of a named failure.

### 3.5 Inheritance is the strongest result

The trigger solves the first new-pair task at `981` ops; the inherited program then solves a second task with the same pair at **24 ops** (`48/48` direct library hits), versus `910` for flat search. The inherited program is reused, not rediscovered. This is a concrete, large efficiency gain from selective inheritance.

---

## 4. Exact next objective — RSI-PRIM-33

**Adaptive windowing with explicit change detection, tested on reordered regime schedules.**

1. **Change-point detector.** CUSUM or a likelihood-ratio test on per-strategy success; on detection, shorten the window (e.g., 128 → 8) for a recovery horizon, then lengthen it. Predict: retain the S1/S2/S3 false-alarm gain *and* recover S4 ADD.
2. **Reordered development probes.** Add S4-like orders (short ADD after long history) to the development probe battery. The current dev set did not expose the long-window adaptation failure.
3. **Hard budget with a two-stage classifier.** At 2× ops, first run a cheap task classifier (which regime is this?) and then one strategy; test whether a classifier can beat the frozen baseline where the generic portfolio cannot.
4. **Inheritance across lineages.** Test whether an inherited program can be transferred to a *different* lineage with the same factor pair, not just a fresh task in the same lineage.
5. **Named failure register.** Keep the two `NOISE/LINEAR` tasks and the S4 ADD loss as permanent adversarial cases.

A new preregistration and new held-out seeds are required. The PRIM-32 negative result must not be overwritten.

---

## 5. Evidence

| artifact | contents |
|---|---|
| `PRIM32_PREREGISTRATION.json` + `.tsq/.tsr` | frozen hypotheses, seeds, code hashes, RFC-3161 |
| `PRIM32_RESULTS.json` | selection trials, aggregates, paired tests, gates, verdict |
| `PRIM32_ROWS.json` | per-stream metrics, inheritance rows, failure-probe rows |
| `PRIM32_GATE_TABLE.json` | machine-readable gate decisions |
| `verify_prim32_offline.py` | independent aggregate, paired, inheritance and FP-probe replay |
| `PUBLIC_DISCLOSURE.md` | public status and negative result |

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
