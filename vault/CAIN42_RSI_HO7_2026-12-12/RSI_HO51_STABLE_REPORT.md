# SELECTOR STABILIZATION ATTEMPT — NEGATIVE; HO-50 REMAINS BEST

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Hypothesis

Ranking candidates by holdout agreement plus correlation, with tighter |c| ≤ 2,
should stabilize the two intermittent graph tasks and reach ≥0.90.

## 2. Results (both disclosed)

| Run | Design | Solve | Ops/task |
|---|---|---:|---:|
| v1 | agreement over all candidates | **0.000** | 24,190 |
| v2 | top-200 correlation shortlist, then agreement | **0.729** | 11,222 |

- **v1 failed by budget exhaustion**: the agreement loop over ~2,300 candidates
  consumed the 20k cap before any fit.
- **v2 improved compute but reduced coverage** vs HO-50 (0.792 → 0.729):
  `tree_flag` fell 1.00 → 0.75 and `deg_var_num` 0.25 → 0.00, because the top-200
  shortlist excludes their needed terms.

## 3. Conclusion

The stabilization attempt is **not supported**. The simpler HO-50 selector
(top-60 by |corr|, |c| ≤ 3) remains the best measured configuration:
**0.792 at ~10k ops/task**.

This is another instance of the same pattern: selectivity tuning trades one task
family for another under small visible samples. No threshold was changed.

## 4. Status

| Claim | Status |
|---|---|
| Holdout-agreement ranking stabilizes selector | **NO (0.729)** |
| Tighter coefficients help | **NO (deg_var lost)** |
| HO-50 remains best | **YES (0.792)** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO51_STABLE_*` (v1), `RSI_HO51_STABLE_V2_*` (+ RFC-3161 `.tsr`)
- Code: `cain/meta_evo_v10/ho51_stable.py`
- External replication: **0**
