# RSI-OW-3 — PREDICT BEFORE YOU PROBE: THE IDENTIFICATION MODEL CALIBRATES, THE VALIDATION MODEL DOES NOT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OW-3-PREDICT-BEFORE-PROBE`
**Preregistration SHA-256:** see `OW3_RESULTS.json`
**RFC-3161 timestamp:** verified (Sectigo), drand round 6722639
**Verdict (frozen logic):** **`MODEL_NOT_CALIBRATED`**
**Integrity:** standalone verifier PASS

---

## 1. The question

OW-2 found that a fixed validation gate detects far novelty well but
near-miss novelty poorly, and proposed `P(detect) ≈ 1 − (1−q)^k`. OW-3 makes
that prospective: derive the risk model on development seeds, freeze it, then
test it on fresh seeds — and let a risk-calibrated policy choose the validation
budget, refusing when the target cannot be met.

## 2. A design audit changed the study before data

The original plan stratified atoms by identification depth `k`. Measuring the
substrate showed depth is **bimodal**: 70 catalog atoms identify in 1.0–2.5
queries, 33 never identify (the `sum` readout collapses them), and **nothing
lies between**. The full-list readout is the same (1.0–2.33). A genuinely deep
identifiable stratum does not exist here, so the depth-stratified test was
**not run**. This also means OW-2's post-hoc `k` association was confounded
with unidentifiability. See `DESIGN_AUDIT.md`.

OW-3 was revised pre-data to vary **exception frequency** instead: 4 low-q,
4 mid-q, 4 high-q atoms, distinct conditions, 16 fresh seeds, 192 observations
per arm. All revisions are recorded in `PREREG_REVISION.md`; v1 and v2 and
their RFC-3161 tokens are preserved.

## 3. Results

### 3.1 Identification stage — the model works in absolute terms

| | value |
|---|---:|
| predicted mean `p0_M1` | ~0.92 |
| observed ACTIVE false-accept | **0.932** (Wilson 95% [0.887, 0.960]) |
| MAE(M1, observed) | **0.044** |
| Spearman(M1, observed) | **0.424** |
| MAE(M2 empirical dev) | 0.047 |

The absolute prediction is close: the analytic model expected ~92% and the
system produced 93.2%. It fails the preregistered **conjunctive** calibration
gate because rank correlation is 0.424 < 0.5. With only 12 atoms and a narrow
predicted range (0.88–0.96), the rank test is fragile; the absolute error is
small. Both facts are reported.

### 3.2 Validation stage — the model is optimistic

| arm | predicted residual | observed false-accept | gap |
|---|---:|---:|---:|
| VAL10 | 0.606 | 0.625 | +0.019 |
| VAL20 | 0.405 | 0.469 | +0.064 |
| VAL40 | 0.192 | 0.245 | +0.053 |
| ADAPTIVE | 0.146 | 0.198 | +0.052 |

The model assumes a fresh exception probe is always **detectable**. It is not:
the perturbation can be masked by the parent function, so some exception
probes produce no visible disagreement. The missing factor is an
**observability** term `o`, giving

> P(false accept after m) ≈ P(singleton) · (1−q)^k · (1 − q·o)^m.

With `o < 1`, the residual falls more slowly than the model predicts. This is
the precise reason the preregistered validation-stage predictions are low by
5–6 pp.

### 3.3 The adaptive policy fails its target

| arm | false-accept | mean queries | certify-impossible |
|---|---:|---:|---:|
| ACTIVE | 0.932 | 1.59 | — |
| VAL10 | 0.625 | 10.91 | — |
| VAL20 | 0.469 | 20.23 | — |
| **VAL40** | **0.245** | **38.88** | — |
| **ADAPTIVE** | **0.198** | **46.02** | 0.000 |

The policy targeted 0.15 residual. It achieved **0.198** while spending
**46.0** queries, more than fixed VAL40 (38.9) which achieved 0.245. It is
neither at target nor cheaper.

- **H2 FAIL**: 0.198 > 0.15 and 46.0 > 38.9.
- **H4 FAIL**: 46.0 > 0.85 × 38.9 = 33.0.
- **H6 FAIL**: the empirical dev model was not better than the analytic one
  (0.047 vs 0.044); both omit observability.

### 3.4 Controls

- **C0 PASS**: IN ACTIVE success@10 = 1.000.
- **H3 PASS**: nested batteries are monotone in 100% of cases; aggregate
  false-accept falls 0.625 → 0.469 → 0.245 as validation grows 10 → 20 → 40.
- **H5 PASS**: IN VAL40 success@10 = 1.000.

## 4. Compute

5.37 s wall; 256 identifications. ACTIVE ≈ `designer_lookups` in the results
JSON; the precompute matrix is 20,600 atom evaluations per pool. Queries and
internal compute are reported separately.

## 5. What this establishes

**Establishes (internally):**
- The identification-stage risk model is **absolutely calibrated** (MAE 0.044)
  across a 2.5–6.9% exception-frequency range.
- The model **underestimates post-validation risk** by 5–6 pp because it
  ignores the observability of the exception through the parent.
- A risk-calibrated budget built on this model **misses its target and costs
  more** than fixed VAL40.
- Identification depth is not a controllable axis in this substrate; OW-2's
  depth association is confounded with unidentifiability.

**Does not establish:**
- That the `o` term is correctly specified; it is a diagnosis, not yet a fitted
  and confirmed model.
- Any result outside the 2.5–6.9% q range, the `sum` readout, or this catalog.
- Any AGI/RSI/Level-E capability. **External replications: 0.**

## 6. Next objective

**RSI-OW-4 — model the observability term.** Estimate, on development seeds,
`o = P(visible disagreement | exception probe)` per parent, freeze
`P(false accept after m) ≈ P(singleton)·(1−q)^k·(1−q·o)^m`, and test it
prospectively on a new near-miss family with a wider q range (2–12%). The
adaptive policy must achieve residual ≤0.15 at mean queries ≤ VAL40.
Acceptance: predicted vs observed residual within ±0.05 per validation dose,
and the policy is Pareto-better than fixed VAL40.

## 7. Files

- `OW3_PREREGISTRATION.json` / `.tsr` — frozen v3.
- `OW3_PREREGISTRATION_v1_SUPERSEDED.*`, `_v2_SUPERSEDED.*` — prior designs.
- `DESIGN_AUDIT.md` — why depth stratification was dropped.
- `PREREG_REVISION.md` — all pre-data revisions.
- `OW3_RESULTS.json`, `OW3_RAW_ROWS.jsonl`, `verify_ow3.py`.
