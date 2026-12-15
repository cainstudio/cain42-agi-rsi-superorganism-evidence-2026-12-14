# UNSEALED PILOT — generic feature learning does not deliver grammar invention (2026-12-14)

**Not a confirmatory result. Dev seeds, one host. Preserved because it failed; no capability claim.**

## Question

GRAM-1 selected among four declared axes. GRAM-2 asks whether the axis can be *invented* from
the residual: learn `sum(x) if f(x) <= theta else 0` where `f` is not in the declared list
(`len+maxabs`, `sum-first`, `pos-neg`, `range`, quadratic `len^2+maxabs`).

## Attempts and measurements

All prototypes use the same 12 primitive features (`len`, `maxabs`, `minabs`, `sum`, `abssum`,
`first`, `last`, `pos`, `neg`, `range`, `meanabs`, `nzero`), a contrast battery, and hidden
data with values in `[-20,20]`.

1. **Dense linear perceptron over all features** (`pilot_dense_linear.py`): with the GRAM-1
   ladder battery, solve 0.00–0.56, false up to 0.83, abstain up to 1.00. Active refinement
   (add validation labels, refit) did not fix it.
2. **Sparse subset search, sizes 1–2** (`pilot_sparse_subset.py`): the correct subset is often
   *selected* (`len+maxabs`, `sum-first`, `pos-neg`), but solve remains 0.27–0.67 with 0.13–0.40
   false. The bottleneck is threshold calibration, not subset selection.
3. **Oracle subset + active boundary probes** (`pilot_oracle_calibration.py`): given the true
   subset, 8 boundary-targeted probes reach solve **0.92** on `len+maxabs` and `sum-first`,
   **1.00** on `maxabs`, but **0.67** on `pos-neg` and **0.00** on `range` (1-D solver failure).
   Active calibration helps, but is not sufficient and is not uniform.
4. **Version-space identifiability** (`pilot_identifiability.py`): sampling 12 battery-consistent
   perceptrons per cell, the orthogonal battery raises the fraction of behaviourally correct
   models on `maxabs` (1/12 -> 7/12) and `len+maxabs` (1.3/12 -> 2.7/12), but not on
   `sum-first` (0/12 -> 1/12) or `range` (0.3/12 -> 0/12), and it *lowers* `pos-neg` (8/12 ->
   3/12). The effect is family-dependent; a universal orthogonality claim is not supported.

## What the failure teaches

- The GRAM-1 **ladder battery confounds features** (`[v]*6` ties `maxabs`, `sum`, `pos`, …), so
  a generic learner cannot tell which feature defines the axis. This explains why a mechanism
  that works with a declared axis fails when the axis must be inferred.
- Subset selection and threshold calibration are **separable problems**; the pilot shows the
  first is partly solved and the second is not. A confirmatory study must isolate them.
- Identifiability is a property of the **battery × feature grammar × family**, not of
  "more features" or "more labels". The negative result is a design constraint for GRAM-2.

## Next

Do not seal these as evidence. The strongest next experiment is **RSI-CALIB-1**: keep the
declared sparse grammar, replace the confounded battery with a preregistered orthogonal design,
and isolate active threshold calibration from subset selection. Include the oracle-subset,
extended-library, refuse and coincident controls, and a theory section on the battery's
identifiability. Primary endpoint: composite-axis solve >= 0.90 at false <= 0.01, with an
out-of-grammar axis refused. If calibration cannot reach that, the honest conclusion is that
grammar invention is not available at this label budget and the architecture must expose the
declared feature space as an assumption.
