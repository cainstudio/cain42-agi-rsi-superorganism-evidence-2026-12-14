# CAIN-42 EVOLUTION REPORT — RSI-HO-9 / RSI-HO-10

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `37e6859c8`
**Evidence packages:** `CAIN42_RSI_HO12_IDENT_HO9_2026-12-12/`,
`CAIN42_RSI_HO12_IDENT_HO10_2026-12-12/`
**Frozen verdicts:** HO-9 `SUBSTRATE_IDENTIFIABILITY_NOT_SUPPORTED`;
HO-10 `CORRECTED_IDENTIFIABILITY_NOT_CONFIRMED`
**Authorisation chain:** AGENT PROPOSES → CAIN DECIDES → MCPGATE ENFORCES →
SYSTEM EXECUTES → EVIDENCE REMEMBERS. No external action was taken.

---

## 1. What the previous state actually was

RSI-HO-8 ended with 8 of 10 candidate meta-architectures tied at 0.328125 and
published the diagnosis that **evaluation resolution** was the bottleneck. That
diagnosis was not tested; it was inferred from a tie.

This cycle began by measuring the mechanism each candidate actually reaches. On
the HO8 graded family, 8/10 arms converge to the *same* two-lever mechanism
(`el_stage1_beam_abstraction`, `el_two_stage_compositional_synth`). The tie is
therefore exact behavioural equivalence, not a coarse instrument. Whenever two
arms hold the same mechanism, their per-task outcomes are identical: 693/693
conditional arm-seed pairs in HO-9 and 675/675 in HO-10. The HO8 "Top-1 miss"
(oracle top `S1` vs proxy pick `S4`) is within the same class at 23/24 seeds
(95.8%).

**Consequence:** four cycles of proxy-feature work were optimizing a selector
against a candidate set with ≤3 effective behaviours on that substrate. No
finer proxy could have recovered a distinction the candidates did not have.

## 2. New mechanisms and instruments

| artifact | purpose |
|---|---|
| `substrate_ho9.py` / `substrate_ho10.py` | two-substrate adapters with single-pass, honestly metered evaluation |
| `shift_family_ho10.py` | 40-task distribution-shift family: enlarged grids/trees/strings + two unseen Partition-3 1D domains |
| `posthoc_ho9.py` | conditional-identity estimator, best-oriented ranks, functional-spread decomposition |
| `meta_analysis_ho9_ho10.py` | permutation test of rank predictability, exact random-selection null, inverse-variance pooling |
| `verify_ho9.py` / `verify_ho10.py` | zero-import standalone recomputation of every endpoint |
| `finalize_evidence.py` | reconstructs the exact RFC 3161-stamped payload and binds it to the working prereg |
| `tamper_tests_ho9_ho10.py` | four adversarial mutations, all required to be detected |
| `reproduce_ho9.py` / `reproduce_ho10.py` | re-execution into `reproduced/` without overwriting canonical evidence |

## 3. Experiments executed

Both studies were preregistered with a fresh drand beacon and a Sectigo RFC 3161
timestamp **before execution**. Seeds are disjoint between dev and held-out.

- **HO-9.** Board A: 10 HO8 arms × 24 dev seeds. Board A2: the exact 10-arm
  Thompson pool × 24 dev seeds. Board B: full 2^4 V7 flag factorial (16 arms) ×
  24 dev + 24 held-out seeds. 1,248 runs, 28,416,426 actual ops.
- **HO-10.** Fresh seeds. Board A: 10 arms × 24 dev. Board B: 16 arms × 24 dev +
  24 held, with every held run also evaluated on the 40-task shift family.
  1,008 runs, 21,199,541 actual ops.
- **Selection is charged in full.** The k=12 dev board is counted in the compute
  totals; it is not hidden behind a deployment number.

## 4. Raw results and statistical outcomes

### 4.1 The homogeneous substrate is degenerate (H1′, HO-9 H1/H7)

| quantity | HO-9 | HO-10 |
|---|---:|---:|
| largest modal class | 8/10 (80%) | 8/10 (80%) |
| conditional per-task identity | 693/693 (100%) | 675/675 (100%) |
| unconditional identity | 166/168 (98.8%) | — |
| HO8 S1≡S4 | 23/24 (95.8%) | — |

The two unconditional disagreements occur on seeds where an arm left its modal
mechanism; conditional identity is exact. HO-10 H1′ passes.

### 4.2 Heterogeneity restores selectable signal

| quantity | HO-9 | HO-10 |
|---|---:|---:|
| dev spread | 0.3156 | 0.2844 |
| held spread | 0.3333 | 0.3333 |
| dev→held Spearman | **0.980** | **0.970** |
| 95% seed-bootstrap CI | 0.824–0.988 | 0.859–0.988 |
| permutation p (independence) | 5e-05 | 5e-05 |
| Fisher-combined p | — | **5.2e-08** |

The functional-spread gate failed in both frozen studies for different reasons:
HO-9 used a raw range inflated by the deliberately broken no-lever arm
(ratio 1.03); HO-10 used a standard-deviation ratio of 2.28 against a 3.0
threshold, while the IQR ratio was 8.51. These are instrument-design errors in
the *gate*, not absence of signal; the frozen verdicts stand.

### 4.3 Causal attribution: one lever, not four (H4′)

| flag | HO-9 held | HO-10 held | pooled (inverse variance) |
|---|---:|---:|---:|
| `modality_diag` | **+0.148** [.121,.174] | **+0.180** [.128,.232] | **+0.154** [.131,.178] |
| `auto_synergy` | +0.011 [−.009,.031] | +0.009 [−.006,.024] | null |
| `backward_pruner` | +0.007 [−.013,.026] | −0.013 [−.034,.008] | null |
| `budget_pacer` | −0.014 [−.043,.015] | +0.013 [−.018,.043] | **not established** (sign flips) |

`modality_diag` (runtime structural-type triage) is the causal lever on this
substrate. Two V7 mechanisms are inert; `budget_pacer` is unstable. H4′ passes.

### 4.4 V7_E consolidation is not distinctly superior (H5)

- HO-9 held: `V8_1111` 0.7271, `V8_1110` 0.7250 — margin +0.0021.
- HO-10 held: `V8_1111` 0.7135, `V8_1110` 0.7448 — margin −0.0313
  (CI −0.116 to +0.053; 7W/3T/14L).
- The preregistered "not optimal" claim is **falsified** in HO-9 (all-on was
  top) and the "not distinctly superior" equivalence claim **fails by 0.00125**
  in HO-10.

The honest reading: **all-on is within noise of the three-flag arm; the claim
that consolidation is distinctly better is not supported.** The earlier
"V7_E dominates" framing must be retired.

### 4.5 Selector: reliable top-tier, not proven better than random (H6, H7)

| quantity | HO-9 | HO-10 |
|---|---:|---:|
| k=12 pick | `V8_0111` | `V8_1111` |
| held mean | 0.6792 | 0.7135 |
| held best | 0.7271 | 0.7594 |
| held regret | 0.0479 | 0.0458 |
| held top tier (≤0.05) | yes (4 arms) | yes (4 arms) |
| shift mean / best / regret | — | 0.6792 / 0.6958 / **0.0167** |
| shift top tier | — | yes (4 arms) |

The detector works: dev-board ranking predicts held-out ranking almost perfectly
(p=5.2e-08). But the selector's **advantage over a uniform random pick is not
statistically significant** (exact p=0.25 and 0.25; Fisher p=0.236), because
four of sixteen arms occupy the top tier. Prior language such as "beats 81–88%
of random picks" is a percentile, not evidence of selection value. That
distinction is now recorded.

### 4.6 False positives and the shift family

HO-9: 0 flagged false positives. HO-10: 40 hidden-eval violations were raised
by candidate programs on the shift family and **all 40 were rejected** by the
independent evaluator; 0 were accepted as solves. The shift family reorders the
top candidates (HO-10 held top `0110`; shift top `0111`/`1110`), which is why it
is a meaningful transfer test; complete mechanisms saturate the shifted
non-list tasks at 1.0, so the remaining discrimination comes from the two unseen
1D domains. This is a family/instance shift, not a new modality.

## 5. Verification and integrity

- RFC 3161 tokens verify against the **canonical** payload; the working prereg
  differs only by two appended TSA-metadata fields, disclosed in
  `PREREG_BINDING.json`.
- Code-hash locks were verified before execution and remain unchanged.
- Standalone verifiers (`python3 -I`) recompute every arm mean, class structure,
  conditional identity, Spearman, selector, tiers, regressions, causal effect
  and false-positive count from raw rows: **PASS** for both studies.
- Four tamper mutations (one result value and one prereg seed per study) were
  **all detected** (`TAMPER_TEST_RESULTS.json`).
- Merkle manifests and Ed25519 signatures are produced over an explicit file
  allowlist. A seal proves integrity at sealing time, not scientific truth.
- External replications: **0**. Independent review: **0**. No claim here is an
  external replication.

### Concurrency disclosure

At least three research loops were writing to this repository simultaneously.
Directory names collided twice. This study moved its artifacts to
`HO12_IDENT_*`; the other loop's incident record is preserved and its
fine-oracle prereg is intact in git commit `d409ce2bb`
(SHA-256 `5958…`). Foreign files were neither modified nor deleted and are
excluded from this seal. See `NAMESPACE_AND_CONCURRENCY.md`.

## 6. Comparison with the previous generation

| claim | HO-8 | this cycle |
|---|---|---|
| cause of 8/10 tie | "instrument resolution" (inferred) | **behavioural degeneracy**, measured (80% one class; 100% conditional identity) |
| proxy Top-1 miss | treated as selector failure | within-class at 95.8% of seeds; not a measurable error |
| selector validation | vs compute-matched nonrecursive control | vs held board, shift board, and an explicit uniform-random null |
| causal attribution | none | `modality_diag` +0.154 pooled; two flags null; one unstable |
| consolidation | V7_E assumed dominant | not distinctly superior (margins +0.002 / −0.031) |
| transfer | none | 40-task shift, regret 0.0167, top tier |

## 7. Acceptance gates

| gate | outcome |
|---|---|
| HO-9 primary (H2 ∧ H3 ∧ H6) | **FAIL** (H3 passed; H2/H6 gates mis-specified) |
| HO-10 primary (H2′ ∧ H3′ ∧ H6′ ∧ H7′) | **FAIL** (H3′, H6′, H7′ passed; H2′ std ratio 2.28) |
| causal lever replication | **PASS** (pooled +0.154, CI excludes 0) |
| rank predictability replication | **PASS** (Fisher p=5.2e-08) |
| shift transfer | **PASS** (top tier, regret 0.0167) |
| selector > random | **NOT ESTABLISHED** (p=0.236) |
| 0 accepted false solutions | **PASS** (0; 40 rejected) |
| independent verifier + tamper detection | **PASS** (4/4 detected) |
| external replication | **NOT DONE** (0) |

## 8. What genuinely improved, and what did not

**Improved:** the causal model of the selection failure; the measurement
instruments (conditional identity, functional spread, tier/regret, shift
family, standalone verifiers); the honest null for selector value; the
identification of `modality_diag` as the operative lever; the retirement of the
"V7_E dominates" claim; a collision-safe namespace protocol.

**Did not improve:** no architecture was promoted; no recursive improvement was
demonstrated; no capability claim above the prior generation is made. The
selector does not yet beat random with statistical support. The shift is not a
new modality. Two frozen primary verdicts are negative and remain negative.

## 9. Exact next research objective

**Break the representation ceiling before running another selector study.**

The shift probe shows complete mechanisms saturate shifted non-list tasks at
1.0 while incomplete ones floor at 0.0; the remaining discrimination is a single
structural lever. A selector study on such a substrate has at most ~4 effective
top behaviours, which is why the random contrast lacks power. The next
falsifiable step is therefore **compositional synthesis**, not more selection:

1. Build a task family whose target is a *composition* of two primitives
   (e.g., grid DP path cost composed with a border statistic; tree fold
   composed with height), so no single candidate program matches.
2. Add a first-class two-stage composition schema to the empty-library engine
   and preregister that it lifts compositional solve over the single-stage
   engine at ≤1.10× actual ops.
3. Only if that succeeds, rebuild the selector pool and require **≥8 distinct
   top-tier behaviours** so a random-selection contrast has power; then test
   successor selection and inheritance on the expanded substrate.

Falsifier: if two-stage synthesis does not lift compositional solve, or if the
expanded pool still collapses to ≤4 top-tier behaviours, the binding constraint
is representational and no selection or proxy work should proceed until it is
fixed.

## 10. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

No benchmark score, internal verification, autonomous run, cryptographic seal,
or successful mission is evidence of general intelligence. The results above
are bounded to constructed substrates, fresh instances, and one family shift.
