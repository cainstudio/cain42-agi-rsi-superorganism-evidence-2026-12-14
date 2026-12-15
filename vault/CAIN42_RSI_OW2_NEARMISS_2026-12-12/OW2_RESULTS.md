# RSI-OW-2 — NEAR-MISS OPEN WORLD: SEVERITY HYPOTHESIS FALSIFIED; THE GATE COLLAPSES AT 10 PROBES AND RECOVERS AT 20

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OW-2-NEAR-MISS-OPEN-WORLD`
**Preregistration SHA-256:** see `OW2_RESULTS.json`
**RFC-3161 timestamp:** verified (Sectigo), drand round 6722624
**Verdict (frozen logic):** **`NEAR_MISS_NOT_SEVERE`**
**Integrity:** standalone verifier PASS

---

## 1. The question

OW-1 tested *far* novelty: the true primitive was globally distinct from every
catalog atom. It found 51–62% silent false accepts, but a 5–10 probe fresh
validation gate removed 82–88% of them. OW-2 tests the boundary OW-1 named:

> What if the true primitive is a **rare exception** to a catalog atom — equal
> on ~95% of inputs and different only on a rare condition?

Competing predictions: near-miss is nearly invisible (severity), or active
design still probes the exception (robustness).

## 2. Design

- 16 fresh drand seeds; 200 probes/pool; cap 20 identification queries.
- **NEAR**: 8 rare-exception primitives. Truth = catalog parent, except on
  `first==v` or `last==v` for v ∈ {−7,−5,−4,−3}, where a delta of ±1 or +2 is
  applied. Per-pool disagreement frequency 3–9%; distinct from every catalog
  atom on every pool.
- **FAR**: 8 globally distinct depth-3 compositions (within-study contrast).
- **IN**: 8 calibrated catalog atoms (calibration check).
- Arms: `PASSIVE`, `RANDOM`, `ACTIVE`, `VAL5`, `VAL10`, `VAL20`, `REUSE5`.
- 128 observations per world/arm.

A preregistration revision is recorded in `PREREG_REVISION.md`: v1 selected
all eight near-misses on the same condition (`first==−7`); the rule was
corrected to rotate conditions/deltas **before any data existed**. Both the
superseded and the frozen preregistration are preserved.

## 3. Results

### 3.1 In-world calibration

| arm | success@10 | mean queries |
|---|---:|---:|
| PASSIVE | 0.914 | 4.77 |
| RANDOM | 0.852 | 4.88 |
| **ACTIVE** | **1.000** | **1.98** |
| VAL20 | 1.000 | 21.98 |

C0 passes; active design again identifies in ~2 queries.

### 3.2 Near-miss false accepts

| world | PASSIVE | RANDOM | ACTIVE | VAL5 | VAL10 | VAL20 | REUSE5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **NEAR** | 0.586 | 0.516 | **0.547** | 0.375 | **0.328** | **0.148** | 0.547 |
| **FAR** | 0.367 | 0.375 | 0.398 | 0.086 | 0.031 | 0.016 | 0.398 |

**H1 is falsified.** Predicted NEAR ACTIVE ≥ 0.80; observed **0.547**
(Wilson 95% CI [0.461, 0.631]). Near-miss *is* more severe than far novelty
(+0.148, paired-by-seed CI [0.078, 0.219]) but nowhere near the predicted 80%.

**Why?** Two of the eight near-miss parents (`diff_o_rle`, `rle`) are hard to
identify: ACTIVE spends ~9–11 queries on them, so it almost always queries an
exception probe and returns `empty` (novelty detected) instead of a false
singleton. The six easy parents are identified in 1–2 queries and false-accept
heavily. Detection is driven by **identification depth**, not by the raw
exception frequency alone (see §5).

### 3.3 The validation gate collapses, then recovers

Among the 70 NEAR ACTIVE singletons:

| validation | detected | detection rate | residual false accepts (of 128) |
|---|---:|---:|---:|
| none | 0/70 | 0.000 | 0.547 |
| VAL5 | 22/70 | 0.314 | 0.375 |
| **VAL10** | **28/70** | **0.400** | **0.328** |
| **VAL20** | **51/70** | **0.729** | **0.148** |

- **H2 PASS**: VAL10 leaves **0.328** false accepts, far above OW-1's 0.031 on
  far novelty. The 10-probe gate is **not** a general open-world repair.
- **H3 PASS**: VAL20 reduces false accepts to **0.148** (27 net new detections
  vs VAL10). See the deviation in §6: the arms were independently sampled, not
  nested, and 4 cases reversed.
- **H4 FAIL**: NEAR − FAR at VAL20 is **+0.133**, CI [0.070, 0.195]. The
  contrast is real but below the preregistered 0.20 threshold.
- For comparison, on FAR novelty VAL10 detects **47/51 (92.2%)** of singletons;
  on NEAR it detects **28/70 (40.0%)**.

### 3.4 H5 and controls

- **H5 PASS**: in-world VAL20 success@10 = 1.000 ≥ ACTIVE − 0.05; mean queries
  21.98 ≤ 1.98 + 20.5.
- **C1 PASS**: REUSE5 = ACTIVE exactly (0.547); reused probes detect nothing.
- ACTIVE vs PASSIVE on NEAR: PASSIVE false-accepts more (11 vs 6 discordant).
  ACTIVE vs RANDOM: 13 vs 9, one-sided p = 0.262 — no evidence active is worse
  than random.

## 4. Compute

11.74 s wall; 384 identifications. ACTIVE performs **~21,500 candidate×probe
lookups** per identification, plus **20,600 atom evaluations per pool**
(329,600 total) to precompute predictions. The query savings are not free.

## 5. H6 falsified — and a better mechanistic hypothesis

H6 predicted detection would rise with the per-atom exception frequency `q`.
It did not: Spearman **ρ = −0.42** across the 8 near-miss atoms. `q` alone is
the wrong variable.

A post-hoc (clearly exploratory) association is much stronger: mean
identification depth `k` vs detection gives **ρ = +0.50**. The two atoms with
`k ≈ 9–11` are detected 100% of the time; the six with `k ≈ 1–2` are detected
31–63% of the time. The natural model is

> P(detect) ≈ 1 − (1 − q)^k,

i.e. rare exceptions are caught only if the identification procedure queries
long enough to reach them. This is a hypothesis for OW-3, not a confirmed law.

## 6. Implementation deviation (disclosed)

`VAL20` was **not** nested inside `VAL10` as the module docstring intended:
each arm drew its own fresh probes from a different RNG key. Hence the 4
"reverse" cases in the dose comparison. The preregistered H3 gate was defined
on net counts (VAL20 < VAL10 with ≥3 net new detections) and passes, but the
dose-response is **not strictly monotone per case**. A clean test would use
nested probe sets; that is deferred to OW-3 rather than retrofitted here.

## 7. What this establishes

**Establishes (internally):**
- Near-miss novelty is **more dangerous** than far novelty (+14.8 pp ACTIVE
  false accepts), but the ≥80% severity prediction is false.
- The OW-1 fresh-probe gate **collapses** on near-miss at 10 probes (40.0%
  detection vs 92.2% on far novelty) and partially recovers at 20 (72.9%).
- Detection is governed by identification depth and exception frequency
  jointly; `q` alone fails.
- Active design is not worse than random or passive on near-miss.

**Does not establish:**
- A general open-world solution. 14.8% of near-miss cases still false-accept
  even with 20 validation probes.
- That the `k × q` model is correct; it is post-hoc with n=8.
- Anything about noise, continuous parameters, or natural domains.
- Any AGI/RSI/Level-E capability. **External replications: 0.**

## 8. Next objective

**RSI-OW-3 — predict before you probe.** Freeze the model
`P(false accept) ≈ (1−q)^k` and test it prospectively on a new near-miss family
with a **nested** validation dose (5/10/20/40), stratified by identification
depth. A calibrated policy should choose the validation budget from the
predicted risk. Acceptance: predicted vs observed false-accept within ±0.08
across depth strata, and the adaptive budget no worse than fixed VAL20 at
lower mean query cost.

## 9. Files

- `OW2_PREREGISTRATION.json` / `.tsr` — frozen design (v2).
- `OW2_PREREGISTRATION_v1_SUPERSEDED.*` — superseded v1 and its timestamp.
- `PREREG_REVISION.md` — why v1 was replaced, before data.
- `OW2_RESULTS.json` — metrics, gates, verdict.
- `OW2_RAW_ROWS.jsonl` — all 2,688 rows.
- `verify_ow2.py` — standalone verifier.
