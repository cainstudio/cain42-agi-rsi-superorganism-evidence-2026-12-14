# SELECTION v2 — DEPTH-2 PROPOSALS LIFT COVERAGE TO ~3.2/4

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Mechanism

- Candidate proposals extended to depth-2 forms: `f//(g*g)` and `(f*f)//g`.
- Correlation prefilter to 24 candidates on train only.
- Exhaustive subset search over ≤2 terms, fit on train, accepted only if exact on
  train **and** the adv/test holdout.

## 2. Budget disclosure

The first run (engine 250 + 400) charged feature precomputation against the
candidate budget, which exhausted it before any fit: 0/4. This is a
budget-charging artifact, preserved. A second preregistered run with a budget
sized to the filtered search (engine 250 + 3,000, fresh seeds) is the result below.

## 3. Result (16 fresh seeds)

**Solve 0.7969**, 11,490 ops, 0 FP → `SELECTION_V2_COVERS`.

| Task | Solve | Programme |
|---|---:|---|
| sum_sq_over_len_sq | **1.00** | `1*sum_sq//(len*len)` |
| sum_times_range | **1.00** | `1*range*sum` |
| max_sq_over_len | **1.00** | `1*(max*max)//len` |
| range_sq_minus_sum | **0.19** | `-1*sum + 1*range*range` (correct form, intermittent) |

## 4. Interpretation

- Depth-2 proposals **invent nested statistics** (`sum_sq/(len*len)`,
  `(max*max)/len`) and the system selects them correctly.
- One task is intermittently fooled: a spurious 2-term fit passes the visible
  holdout but fails the hidden split on ~13/16 seeds. The correct form is found
  on the rest.

So **small-sample selection remains the limit**, not proposal coverage.

## 5. Status

| Claim | Status |
|---|---|
| Depth-2 proposals cover nested statistics | **YES (3/4 fully)** |
| Cross-validated selection is reliable | **PARTIAL (one task at 0.19)** |
| Spurious visible fits remain possible | **YES** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO33_SELECTION_PREREGISTRATION.json`, `..._RESULTS.json` (v1, artifact)
- `RSI_HO33_SELECTION_V2_PREREGISTRATION.json` (+ RFC-3161 `.tsr`), `..._V2_RESULTS.json`
- Code: `cain/meta_evo_v10/selection_v2.py`, `ho33_selection.py`
- External replication: **0**
