# RSI-HO-38B — THE PRECHECK IS VIABLE BUT NOT CHEAP: ~128 TRUTH-PROBES NEEDED

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-38B-PRECHECK-FN`
**Verdict:** **`PRECHECK_VIABLE`** (with a cost caveat: small prechecks are unreliable)
**Evidence:** `PRECHECK_FN_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho38b_precheck_fn`

## 1. Question

The deployable fix is a generator-side truth-fit **precheck**: is the true function
represented in the solver catalog? In practice it can only test a finite validation
set V, not the full ground set G. **How many truth-probes does V need to catch a
recall defect?** A defect is missed if some catalog atom matches the truth on V but
diverges later.

Efficient formulation: scan a fixed G order; record each atom's first-mismatch
index. A defect is detected once |V| exceeds the largest first-mismatch ⇒
`detection_len = max_atoms(first_mismatch)+1`.

Depth-4 calibrated family (forbid depth-3), production P4 catalog (2,411 atoms),
24 fresh seeds × 6 = 144 tasks, |G| = 256.

## 2. Result

- Defect rate: **29/144 = 20.1 %** (matches the ~17–20 % calibrated depth-4 rate).
- Detection length over the 29 defects: **median 5**, **p95 80**, **max 99**.

| validation set \|V\| | false negatives (missed defects) |
|---:|---:|
| 1 | 93.1 % |
| 2 | 75.9 % |
| 4 | 62.1 % |
| 8 | 24.1 % |
| 16 | 20.7 % |
| 32 | 10.3 % |
| 64 | 10.3 % |
| **128** | **0 %** |
| 256 | 0 % |

- **Minimal |V| for observed FN ≤ 5 %: 128 probes.**

**Verdict `PRECHECK_VIABLE`** — a large-probe precheck catches the defects.

## 3. What this corrects (honesty)

My earlier recommendation (HO-25c) called the precheck "~0 marginal cost." That is
**too optimistic**: a cheap 4–16-probe precheck **misses 20–93 %** of defects,
because a handful of hard cases have a look-alike that matches the truth for up to
~99 probes. **The precheck must use ≈128 truth-probes to be trustworthy.**

Also note the statistical limit: observing **0 misses in 29 defects** is consistent
with a true FN up to ~10 % (rule of three ≈ 3/29). So "≤5 %" is not yet
established; ~60+ defects would be needed to tighten the upper bound.

## 4. What this establishes

| Claim | Status |
|---|---|
| A small (≤16-probe) precheck is reliable | **NO** (FN 20–93 %) |
| A ≈128-probe precheck catches all observed defects | **YES** (0/29 misses) |
| The precheck is "free" | **NO** — it costs ~128 oracle evaluations per task |
| Precheck is preferable to P32 in cost | **NO** on probe cost; **YES** on zero ambiguity risk |
| P32 substitutes for the precheck | Partly — P32 lowers, not eliminates, defects |

## 5. Deployment guidance (updated)

- **If you author tasks:** precheck with **≥128 truth-probes** (or P32 dedupe, or
  both). A cheap precheck is a false confidence.
- **If you solve arbitrary tasks (no truth):** P32 dedupe (cheap, probabilistic),
  accepting residual defects; no guaranteed gate exists.
- **Cheapest guarantee:** generate the task with a known truth and a ≥128-probe
  fit check before shipping it.

## 6. Compute (honest)

Depth-4 catalog (2,411 atoms); 144 tasks × 2,411 atoms × early-exit first-mismatch
scan over ≤256 probes. Single core, seconds–minutes. All charged.

## 7. Honest limits

- 29 defects; FN curve coarse; |V|=128 zero-miss has a ~10 % upper CI.
- One DSL family, depth 4, P4 catalog; internal; **external replication = 0**.
- Detection length depends on the fixed G sampling; the p95 (80) is the robust
  planning number.

## 8. Exact next objective — HO-39

**Tighten the precheck FN estimate and test the guarantee.** Repeat with ≥240 tasks
(≥60 defects) to put a 95 % upper bound ≤5 % on FN at |V|=128, and test a
**curriculum precheck**: order V by discriminativeness (max-disagreement) so a
small V reaches the same detection length. Prediction: discriminative ordering cuts
the required |V| from ~128 to <32. Falsifier: ordering does not reduce |V| (the
tail defects are genuinely hard).
