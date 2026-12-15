# RSI-OW-4 — OBSERVABILITY: THE TERM HELPS, THE MODEL IS STILL MISCALIBRATED, THE REFUSAL POLICY WINS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OW-4-OBSERVABILITY`
**RFC-3161:** verified (Sectigo), fresh drand round
**Verdict (frozen logic):** **`OBSERVABILITY_MODEL_FAILS`**
**Integrity:** standalone verifier PASS

---

## 1. The question

OW-3 showed the risk model `P(singleton)(1−q)^k` calibrates identification but
underestimates the post-validation residual by 5–6 pp, because it assumes every
exception probe is visible. OW-4 manipulates observability directly and tests

> P(false accept after m) ≈ P(singleton) · (1 − q·o)^k · (1 − q·o)^m

with `o` estimated on development seeds.

## 2. Design

12 new rare-exception primitives in three intended observability classes
(4 each: always visible, visible on length-4 probes, visible on length-4 probes
with positive first element), distinct conditions. A candidate was accepted
only if the development candle was the **parent** on every singleton run
(`candle_parent_rate = 1.00` for all 12), so `o` is the visibility manipulation
and not a candle-identity artifact. Measured `o` spans **0.14–1.00**.

16 fresh seeds; nested 80-probe validation battery; arms ACTIVE, VAL5/10/20/40,
ADAPTIVE, REUSE5. The policy targets residual 0.15 and returns
`CERTIFY_IMPOSSIBLE` when the required budget exceeds 80.

## 3. Results

| arm | false-accept | mean queries | certify-impossible |
|---|---:|---:|---:|
| ACTIVE | 0.906 | 1.64 | — |
| VAL10 | 0.604 | 10.70 | — |
| VAL20 | 0.417 | 19.76 | — |
| **VAL40** | **0.229** | **37.89** | — |
| **ADAPTIVE** | **0.078** | **27.16** | **0.328** |

- **H3 PASS:** adding `o` reduces calibration MAE from **0.192** (no
  observability) to **0.132**. The mechanism is real.
- **H1 FAIL:** MAE 0.132 > 0.05. The corrected model is better but still not
  quantitatively calibrated.
- **H6 FAIL:** measured `o` does not rank held-out detection well
  (Spearman **0.296** < 0.6). The dev estimate of `o` is noisy and does not
  transfer as a per-atom ordering.
- **H2 PASS:** ADAPTIVE is **Pareto-better** than fixed VAL40 — residual 0.078
  at 27.16 queries vs 0.229 at 37.89 — with a 32.8% refusal rate, below the
  40% ceiling.
- **H4 PASS:** nested batteries monotone in 100% of cases.
- **H5 PASS:** in-world VAL40 success@10 = 1.000; C0 PASS.

**Disclosed deviations.** One refused atom was labelled `no_decision` instead
of `certify_impossible`; refused by budget is 64/192 (0.333), labelled 63/192
(0.328 as recorded). No refused row accepted or validated; the 0.40 coverage
gate passes either way. One budget sits on the 80/None cap boundary after
rounding; the stored 80 is the full-precision decision. See `DEVIATIONS.md`.

## 4. The honest reading of H2

The adaptive policy is safe **by abstention**, not by accurate prediction. It
refuses 32.8% of atoms (mostly low-`o`, where the required budget exceeds 80),
and refused cases cannot false-accept. Among the atoms it does certify, the
model is still miscalibrated. H2 therefore demonstrates a working *decision
rule*, not a validated *predictor*. Conflating the two would be the exact error
this programme is meant to avoid.

## 5. What this establishes

**Establishes (internally):**
- Observability is a real missing term: it cuts calibration error by 31%.
- The remaining error (0.132) means the independence/constant-`o` assumptions
  are wrong; dev `o` is too noisy to rank confirmatory detection (ρ 0.296).
- A refusal-based policy can be Pareto-better than fixed VAL40 even with a
  miscalibrated point model, because refusal removes the worst cases.

**Does not establish:**
- A calibrated open-world risk predictor.
- That `o` transfers across pools.
- Anything outside this catalog, readout or q range.
- Any AGI/RSI/Level-E capability. **External replications: 0.**

## 6. Next objective

**RSI-OW-5 — calibrate with uncertainty.** Replace the point estimate of `o`
with a Beta posterior per atom and certify only when an upper confidence bound
on the residual is ≤0.15. Fit the posterior on development seeds, freeze it,
and test prospectively on a new family. Acceptance: calibration MAE ≤0.05,
certification coverage ≥0.50, and the policy Pareto-better than VAL40
(residual ≤0.15 at mean queries ≤37.9).

## 7. Files

- `OW4_PREREGISTRATION.json` / `.tsr` (v2 frozen; v1 superseded and preserved).
- `PREREG_REVISION.md` — the candle-identity correction, made before data.
- `OW4_RESULTS.json`, `OW4_RAW_ROWS.jsonl`, `verify_ow4.py`.
