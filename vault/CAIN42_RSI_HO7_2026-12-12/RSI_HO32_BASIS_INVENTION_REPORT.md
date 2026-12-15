# BASIS INVENTION — 2/4; PROPOSAL WORKS, GREEDY SELECTION IS UNRELIABLE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

Base features `{sum, len, sum_sq, max, min, range}`; proposed terms are
originals, squares, products, and guarded ratios (declared before the run).
Selection is greedy forward addition by least-squares residual with integer
rounding and exact verification.

## 2. Result (16 fresh seeds)

**Solve 0.5000 (2/4)**, 2,476 ops, 0 FP → `BASIS_INVENTION_PARTIAL`.

| Task | Outcome | Programme |
|---|---|---|
| len_times_range | **solved** | `1*len*range` |
| range_sq | **solved** | `1*range*range` |
| max_times_sum | failed | — |
| sum_sq_over_len_sq | failed | — |

## 3. Two distinct failures

- **max_times_sum**: `max*sum` *is* in the proposal set, but greedy selection
  chose an earlier term that fit the visible examples and failed hidden
  validation, and the search did not backtrack. This is a **selection artifact**,
  not a missing primitive.
- **sum_sq_over_len_sq**: needs a nested denominator (`len*len` inside the
  divisor), which the depth-1 proposal cannot generate. This is a **proposal-depth
  boundary**.

## 4. What this teaches

Candidate-term proposal **does invent useful terms** (`len*range`, `range*range`)
that were not in the previous basis. But greedy forward selection is unreliable
when a spurious term fits the visible split; exhaustive small-subset search (or
proper cross-validation) is required.

## 5. Status

| Claim | Status |
|---|---|
| Proposal invents terms not previously given | **YES (2 terms)** |
| Greedy selection is reliable | **NO** |
| Nested structures are proposed | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO32_BASIS_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO32_BASIS_RESULTS.json`
- Code: `cain/meta_evo_v10/basis_invention.py`, `ho32_basis_eval.py`
- External replication: **0**
