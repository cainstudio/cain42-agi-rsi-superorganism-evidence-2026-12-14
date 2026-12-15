# RSI-OW-5 — UCB CALIBRATION: THE BOUND IS VALID, THE POINT MODEL STILL MISSES, COVERAGE IS PROBE-LIMITED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OW-5-UCB-CALIBRATION`
**RFC-3161:** verified (Sectigo), fresh drand round
**Verdict (frozen logic):** **`POINT_MODEL_MISCALIBRATED`**
**Integrity:** standalone verifier PASS

---

## 1. The question

OW-4's point observability model cut MAE to 0.132 but missed absolute
calibration and its policy was safe mainly by refusing a third of atoms. OW-5
estimated the per-probe detection probability **directly** from development
batteries (8 seeds × 80 probes/atom), formed Wilson bounds, and certified only
when `p0_ucb · (1−p_det_lcb)^m ≤ 0.15`.

## 2. Design

12 new rare-exception primitives selected across measured `p_det` (4 low,
4 mid, 4 high), distinct conditions, candle==parent on every development
singleton. 16 fresh seeds, nested 80-probe batteries. Arms: ACTIVE,
VAL10/20/40, **ADAPT_UCB**, **ADAPT_POINT** (same rule with point estimates),
REUSE5, PASSIVE, RANDOM.

The measured rates expose the economics immediately: with a 200-probe pool and
`p0≈1`, certifying to 0.15 within 80 probes requires `p_det ≳ 0.024`. Eight of
the twelve atoms are below that. They are **refused**, correctly, rather than
certified on faith.

## 3. Results

| arm | false-accept | mean queries | refused |
|---|---:|---:|---:|
| ACTIVE | 0.969 | 1.65 | — |
| VAL20 | 0.568 | 21.02 | — |
| VAL40 | 0.354 | 40.40 | — |
| **ADAPT_UCB** | **0.036** | **14.90** | **0.667**\* |
| ADAPT_POINT | 0.063 | 11.30 | 0.667\* |

\*Refused by budget 128/192; 125 rows carry the `certify_impossible` label and
3 undecided rows were labelled `no_decision`. No refused row accepted or
validated. See `DEVIATIONS.md`.

| gate | outcome |
|---|---|
| C0 in-world calibration | PASS |
| H1 point calibration (MAE ≤0.05) | **FAIL** (0.071) |
| H2 UCB coverage (≥90%) | **PASS (100%)** |
| H3 adaptive (residual ≤0.15, refuse ≤0.40, cost ≤VAL40) | **FAIL** (refuse 0.667) |
| H4 UCB vs point policy | **PASS** |
| H5 nested dose | PASS (100%) |
| H6 in-world non-inferiority | PASS |

**Frozen verdict: `POINT_MODEL_MISCALIBRATED`.**

## 4. What actually improved

- Direct dev-battery estimation cut point MAE from **0.132** (OW-4) to **0.071**
  — a 46% reduction — but it still misses the 0.05 gate.
- The UCB is **valid and conservative**: observed residual was below the bound
  in **36/36** cells (100% coverage). It is not vacuous.
- The UCB policy is safer than the point policy (3.6% vs 6.3% residual) at
  modest extra cost (14.9 vs 11.3 queries), so uncertainty is doing real work.
- The binding limitation is **probe supply**, not the bound: 66.7% of atoms
  cannot be certified within 80 probes on a 200-probe pool. Refusing them is
  the correct decision, but it limits coverage.

## 5. What this establishes

**Establishes (internally):**
- A Wilson-UCB certification rule is empirically valid on this substrate
  (100% coverage) and improves safety over point certification.
- Direct estimation of `p_det` from fresh-probe batteries improves point
  calibration substantially but not to ±0.05.
- Rare-anomaly certification has a hard probe-budget frontier:
  `m ≈ ln(target/p0)/ln(1−p_det)`; below `p_det≈0.024` an 80-probe budget
  cannot certify to 0.15.

**Does not establish:**
- A calibrated point predictor.
- That coverage ≥50% is achievable without a larger probe supply.
- Anything outside this catalog, readout or budget.
- Any AGI/RSI/Level-E capability. **External replications: 0.**

## 6. Next objective

**RSI-OW-6 — the certifiability frontier.** Treat probe supply as the variable,
not the nuisance. Expand pools to 600 probes (up to 400 fresh validation
probes), re-estimate `p_det` on 16 development seeds, and test prospectively
whether coverage rises above 0.80 while residual stays ≤0.15. Freeze the
predicted frontier `m(p_det) = ln(0.15/p0)/ln(1−p_det)` and test its accuracy.
Acceptance: frontier prediction error ≤10% of m, coverage ≥0.80, residual
≤0.15, and mean queries ≤ VAL40.

If coverage still fails at 600 probes, the conclusion is that rare-anomaly
certification in this substrate is fundamentally probe-bound, and the programme
should stop tuning this family and move to a substrate with richer observations.

## 7. Files

- `OW5_PREREGISTRATION.json` / `.tsr`
- `OW5_RESULTS.json`, `OW5_RAW_ROWS.jsonl`, `verify_ow5.py`.
