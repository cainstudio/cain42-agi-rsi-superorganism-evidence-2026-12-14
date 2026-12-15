# RSI-HO-7 — SELECTOR FORENSICS AND COMPLEXITY-PENALIZED SELECTION

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**`HO7_COMPLEXITY_SELECTOR_NOT_SUPPORTED`** — the selector fixes the capability
failure but **fails the preregistered compute gate**.

## 1. HO6 forensic finding

Read-only reanalysis of the frozen HO6 24-seed rows (`HO6_FORENSIC_SELECTOR_ANALYSIS.json`):

- HO6 selected `L4_V4_SPECIALIST_QSTAR` on the new validation family.
- On the 5 untouched domains, static `L3_Q1_COUPLED` was better by **+0.1190**
  (95% CI −0.024 to +0.262; 17/24 wins).
- Validation solve, validation efficiency and lever-count all selected the
  specialist. A **complexity penalty** of about **0.021 per lever** flips the
  choice to Q1.
- This is a **selection-objective failure**, not a task-solving failure.

## 2. New selector preregistered and tested

Selector rule, frozen before new seeds:

```
score(arch) = validation_solve - 0.03 * mean_levers
```

48 fresh drand seeds; 5 untouched domains; same candidate pool; all compute
charged; zero false positives required; SESOI +0.03; compute ratio ≤1.10;
Holm correction.

## 3. Results

| Arm | Unseen 5-domain mean | Full ops | FP |
|---|---:|---:|---:|
| COMPLEXITY_SELECTED | **0.4901** | 25,479 | 0 |
| HO6_SELECTED | 0.3398 | 21,871 | 0 |
| Q1_STATIC (direct) | 0.4266 | 23,958 | 0 |
| SPECIALIST_STATIC | 0.2788 | 21,609 | 0 |
| LEVEL2_STATIC_Q0 | 0.4563 | 27,898 | 0 |
| COMPUTE_MATCHED_UNIVERSAL_NONREC | 0.3849 | 25,554 | 0 |

**Primary:** COMPLEXITY_SELECTED − HO6_SELECTED = **+0.1503**
(95% CI +0.0751 to +0.2255; Holm p = 0.000118; 31/48 wins).

**Compute:** 1.165× the HO6 selector. The gate was **≤1.10×**.

## 4. Exact boundary

- The selection failure is **causally explained and partially fixed**:
  the complexity-penalized selector chooses Q1, and the selected arm is
  +0.1503 better than the HO6 choice with a positive confidence interval.
- The fix is **not compute-matched**: it costs 16.5% more than the HO6
  selector, above the preregistered 10% gate.
- A cheaper direct Q1 selector gives +0.0868 (95% CI −0.010 to +0.184),
  which is **not statistically significant**.
- Therefore no tested selector passes **both** the capability and compute
  gates. The verdict remains **NOT_SUPPORTED**; the threshold is not lowered.

## 5. What this means for HO7

The next experiment should not simply raise the compute gate. It should test a
selector that achieves the Q1-level capability **within** the 1.10× budget, for
example by:
- instantiating Q1 directly rather than wrapping it in the Q* meta loop;
- pruning the specialist's extra levers before evaluation;
- allocating the selector's validation budget adaptively;
- adding a cold-start discovery term that predicts transfer without extra
  evaluation cost.

That is a new preregistration, not a post-hoc threshold change.

## 6. Evidence

- `RSI_HO7_SELECTOR_PREREGISTRATION.json` + RFC-3161 `.tsr`
- `RSI_HO7_SELECTOR_RESULTS.json` (48 seeds × 6 arms raw rows)
- `../CAIN42_RSI_HO6_2026-12-12/HO6_FORENSIC_SELECTOR_ANALYSIS.json`
- `../CAIN42_RSI_HO6_2026-12-12/verify_ho6_offline.py` (8/8 PASS)
- External replication: **0**
