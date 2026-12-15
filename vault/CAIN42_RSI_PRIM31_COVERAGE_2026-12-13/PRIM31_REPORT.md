# RSI-PRIM-31 — Coverage-Constrained Third-Order Control

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-31-COVERAGE-CONSTRAINED-THIRD-ORDER`
**Attempt:** 1 (single frozen confirmatory run; no retry)
**Parent commit:** `e93fbcbb1` (PRIM-30)
**Prereg payload SHA-256:** `f5a8c525e5d3e3f548bdc5c1753ffe9944dbf418c3d365d15cb612c153e57ffe`
**Prereg file SHA-256:** `503655b1b9395a81702f78b66ba7970fd3c7f5a414ea150c5f9225834f48c9b3`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**Confirmatory wall time:** `246 s` · **External replications:** `0` · **Model calls:** `0`

**Verdict:** **`COVERAGE_THIRD_ORDER_NOT_SUPPORTED`**

The preregistered stopping rule forbids retrying until a passing result appears. The negative result is preserved.

---

## 1. Why this study existed

PRIM-30's third-order controller improved held-out S1/S2 but failed an independent S3 order: it selected `enable_primitive=False` because development contained no `STATEFUL` regime, then lost **10.3 solve points** when S3 contained one. PRIM-31 tested whether a controller that is explicitly constrained to **preserve capability coverage across every regime type the task grammar can generate** avoids that failure and generalizes to a new S4 order.

The mechanism added:

1. **Coverage probe**: 5 tasks per regime × 9 regimes (`EXACT, SCHEMA, BREAK, ADD, MIX, NOISE, UNSEEN, ADV, STATEFUL`), generated one regime at a time so the online relation tracker sees a pure corpus.
2. **Disable-protection**: a candidate may not disable `RELATION` or `PRIMITIVE` if doing so loses >0.05 probe solve on any regime.
3. **Per-regime dev constraint**: a candidate must stay within 90% of the best fixed strategy on every development regime and within 0.005 overall dev solve.
4. **Budgeted portfolio**: T3C at 1×/2×/5× the best frozen controller's ops/task.
5. **Sub-invention trigger**: anchor-prescreened inherited-library lookup, then bounded flat operator search on a miss.

---

## 2. Confirmatory result

**No candidate was eligible.** Of 50 candidate policies:

- **32** were rejected because dev solve fell more than 0.005 below the default;
- **18** were rejected by the coverage constraint (UNSEEN and MIX per-regime regressions relative to the best fixed strategy).

The selector therefore returned `DEFAULT_PHI` as a fallback (`fallback=True`, score `0.0`). T3C is therefore identical to the second-order default, and the preregistered improvement conditions cannot hold.

| H | Prediction | Result |
|---|---|---|
| **H1** preserve S1/S2 | T3C ≥ S2 − 0.01 and reliability gain | **FAIL** — T3C = S2 (`0.850`, FA `0.455`) |
| **H2** independent S3 | T3C ≥ S2 − 0.02 and reliability gain | **FAIL** — T3C = S2 (`0.865`, FA `0.590`) |
| **H3** new S4 | T3C ≥ S2 − 0.02 and reliability gain | **FAIL** — T3C = S2 (`0.855`, FA `0.586`) |
| **H4** 2× budget | budgeted T3C ≥ best frozen + 0.05 | **FAIL** — budget arms overshot the cap (`1,914–5,212` ops/task vs a `392`-op 2× target) |
| **H5** sub-invention | trigger ≥0.80, library-only ≤0.05, ≤1.20× flat ops | **PASS** — `48/48` vs `0/48`; `1,009.8` vs `910.0` ops (`1.11×`) |
| **H6** soundness | 0 T3C false positives | **FAIL** — the fallback default had `2/24` false positives on the hold streams |

**Verdict:** `COVERAGE_THIRD_ORDER_NOT_SUPPORTED`.

---

## 3. What the failure teaches

### 3.1 The coverage constraint was measured against an infeasible frontier

The constraint required every candidate to reach 90% of the **best fixed strategy per regime**. On the full six-seed dev set, no candidate could do this on `MIX` and `UNSEEN`: the best fixed strategies reached `0.75` and `0.50`, while the default portfolio reached about `0.62` and `0.21`. The default itself would fail the constraint. The selector therefore rejected every policy and fell back.

The right baseline is **default-relative coverage**: a candidate may not lose more than a small margin on any regime relative to the current second-order process, and separately may not disable a strategy that uniquely solves a probe task. Requiring the candidate to beat the best fixed strategy on every regime is not a feasible constraint for a single portfolio.

### 3.2 The allocation cap was not a hard budget

The budgeted arms were supposed to run at 1×/2×/5× the best frozen controller's ops/task. They did not: the portfolio checks the cap only before starting a strategy, so a single expensive strategy can overshoot it. Observed costs were `1,914`, `3,068`, and `5,212` ops/task against a `408`-op 2× target. H4 is therefore not a valid compute-matched test; the implementation, not the hypothesis, was at fault. A hard budget must skip a strategy whose *known or estimated* cost exceeds the remaining budget.

### 3.3 The default portfolio has a real false positive

On the new confirm seeds the default accepted two hidden-wrong programs across 24 hold streams (mean `0.083` per stream). This is the first PRIM-30/31 portfolio false positive observed outside the original seed set. It is small (`0.083` per stream) but it means the default is not sound on fresh data. The exact task should be isolated and added to the adversarial failure register in the next cycle.

### 3.4 PRIM-30's failure replicates on fresh seeds

The frozen PRIM-30 policy was run as a control on the new seeds:

| stream family | S2 default | PRIM-30 T3 | PRIM-30 T3 STATEFUL |
|---|---:|---:|---:|
| hold S1/S2 | 0.850 | **0.867** | — |
| independent S3 | 0.865 | **0.762** | **0.00** |
| new S4 | 0.855 | **0.770** | **0.00** |

The PRIM-30 policy still gains on S1/S2 and still loses ~10 points on independent orders because it disables the primitive strategy. The PRIM-30 diagnosis is robust to fresh seeds.

### 3.5 The sub-invention trigger works

This is the positive capability result of PRIM-31. The inherited library solved `0/48` new-factor-pair depth-4 tasks. Adding the anchor-prescreened trigger solved `48/48` at `1,009.8` ops/task versus `910.0` for flat search (`1.11×`). The trigger recovered cold-start composition at a small overhead instead of failing or paying a large library-scan cost.

---

## 4. Corrected next experiment — RSI-PRIM-32

Do not simply relax the threshold and rerun. The preregistered failure identifies three concrete implementation errors:

1. **Default-relative coverage.** Replace “90% of best fixed per regime” with “no more than 0.05 below the current default on any regime” plus the probe-based disable-protection. Predict: at least one candidate becomes eligible while the PRIM-30 S3/S4 loss is still prevented.
2. **Hard budget.** Skip a strategy if its estimated cost exceeds the remaining per-task budget; use a cheap first-pass estimate. Test at 1×/2×/5× with *realized* ops inside the budget. Predict: at 2× the best frozen cost, the adaptive portfolio solves more than the best frozen but less than the unconstrained portfolio.
3. **False-positive isolation.** Extract the `2/24` default false positives into a named failure case; add it to the adversarial probe battery and require future selectors to reject it.
4. **Sub-invention inheritance.** Test whether a triggered program can be added to the lineage library and reused on the next related task at lower cost, not just solved once.

The next confirmatory run needs a new preregistration, new held-out seeds, and a versioned attempt. The PRIM-31 result must not be overwritten.

---

## 5. Evidence

| artifact | contents |
|---|---|
| `PRIM31_PREREGISTRATION.json` + `.tsq/.tsr` | frozen hypotheses, seeds, code hashes, RFC-3161 |
| `PRIM31_RESULTS.json` | selection trials, aggregates, paired tests, gates, verdict |
| `PRIM31_ROWS.json` | per-stream controller metrics and sub-invention rows |
| `PRIM31_GATE_TABLE.json` | machine-readable gate decisions |
| `verify_prim31_offline.py` | independent aggregate + sub-invention replay |
| `PUBLIC_DISCLOSURE.md` | public status and negative result |

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
