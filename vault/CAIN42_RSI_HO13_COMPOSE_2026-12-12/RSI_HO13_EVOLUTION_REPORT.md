# CAIN-42 EVOLUTION REPORT — RSI-HO-13

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `ca3ad8f0d`
**Evidence package:** `CAIN42_RSI_HO13_COMPOSE_2026-12-12/`
**Frozen verdict:** `COMPOSITIONAL_SYNTHESIS_NOT_SUPPORTED`
**Post-hoc decomposition:** `RSI_HO13_POSTHOC_ADDENDUM.md`

---

## 1. The limitation targeted

HO-9/10 showed that the selection bottleneck was upstream of the selector: the
candidate set collapsed to a few behaviours, and the homogeneous substrate had
almost no functional spread. The prescribed next step was to break the
representation ceiling with compositional synthesis.

## 2. What was built

- `compositional_family.py`: 24 two-stage targets `reducer(atom(x))` from the
  engine's own primitive catalogs, plus four disjoint 12-pair held-out families.
- `phase_rsi_ho13.py`: a frozen 2^4 factorial of `{beam, two_stage,
  three_stage, cegis}` at a 150-op per-task budget, with `fail_fast+dedup` fixed
  on, plus a 32-bundle cross-family selection study.
- `posthoc_ho13.py`: conditional factorial decomposition and
  leave-one-family-out selection.
- `verify_ho13.py`: standalone recomputation of every endpoint; 2/2 tamper
  mutations detected.

## 3. Raw results

### 3.1 Representation causality (dev, 24 seeds × 24 tasks)

| cell (beam,two_stage,three_stage,cegis) | mean solve | ops/task |
|---|---:|---:|
| `0000` | 0.0000 | 0 |
| `1000` (beam only) | 0.0000 | 432 |
| `0100` (two_stage only) | 0.0417 | 338 |
| `0010` (three_stage only) | 0.1667 | 275 |
| `1100` (beam+two_stage) | **0.6146** | 2700 |
| `1110` (+three_stage) | 0.6128 | 2840 |
| `1111` (+cegis) | 0.6198 | 2826 |

| estimand | effect | 95% CI | W/T/L |
|---|---:|---|---|
| `two_stage` given beam | **+0.6146** | [0.5658, 0.6633] | 24/0/0 |
| `beam` given two_stage | **+0.5729** | [0.5242, 0.6217] | 24/0/0 |
| `two_stage` without beam | +0.0417 | [0.0417, 0.0417] | 24/0/0 |
| `three_stage` given beam+two_stage | −0.0017 | [−0.0658, 0.0623] | 10/4/10 |
| `cegis` given beam+two_stage+three_stage | +0.0069 | [−0.0411, 0.0550] | 8/5/11 |
| beam × two_stage interaction | **+0.5729** | [0.5242, 0.6217] | 24/0/0 |

**Single-stage search floors at 0.000.** The pair `{beam, two_stage}` is jointly
necessary and sufficient for 0.615. `three_stage` alone lifts a single-stage
search (0 → 0.167) but is **redundant** once beam+two_stage are present.
`cegis` is inert.

### 3.2 Frozen gates

| gate | outcome |
|---|---|
| H1 floor ≤0.05 | **PASS** (0.000) |
| H2 two_stage main effect ≥0.40 | **FAIL** (0.280; interaction dilution) |
| H3 three_stage main effect ≥0.03 | PASS (0.132) — but conditional effect is null |
| H4 cegis null | PASS |
| H5 dev→held Spearman ≥0.7 | PASS (0.974) |
| H6 cross-family selection ≥3/4 | **FAIL** (1/4; regret 0.078) |
| H7 permutation p<0.05 | PASS (0.029) but hits=1, so not evidence of value |

The frozen verdict is negative. The two failures are of different kinds:
H2 is an estimand-specification error (main effect vs conditional effect under
a strong interaction); H6 is a genuine scientific negative.

### 3.3 Cross-family selection failed — even with a multi-family board

| family | best | tier size | dev pick | pick | regret |
|---|---:|---:|---|---:|---:|
| h0 | 0.5972 | 4 | `B_1110_E3` | 0.5972 | 0.0000 |
| h1 | 0.6528 | 4 | `B_1110_E3` | 0.5625 | 0.0903 |
| h2 | 0.6250 | 3 | `B_1110_E3` | 0.5556 | 0.0694 |
| h3 | 0.7361 | 1 | `B_1110_E3` | 0.5833 | 0.1528 |

Single-family dev selection hits the top tier in **1/4** families (regret
0.0781). Leave-one-family-out selection — training on three families and testing
on the fourth — also hits **1/4** (regret 0.0642). The efficiency configuration
is family-dependent: E1 (`fail_fast+dedup`) wins 3/4 held families; E3
(`+io_prior+alloc`) wins the dev board and h0. **The causal core is
identifiable; the fine-grained efficiency choice is not.**

### 3.4 Compute and false positives

- 2,304 runs; **1,438,512 actual ops** (selection board charged in full).
- 191 candidate programs were flagged by the independent evaluator on
  `hidden_eval` and rejected. **0 accepted false solutions.**

## 4. Verification

- RFC 3161 verifies the stamped prereg bytes (TSA metadata stored separately;
  the prereg was not modified after stamping).
- Standalone verifier recomputes every cell mean, main effect, conditional
  effect, floor, Spearman, pick, hit count, regret, the 10,000-shuffle
  permutation p, and the false-positive total: **PASS**.
- Tamper tests: results-value and prereg-seed mutations: **2/2 detected**.
- Merkle manifest and Ed25519 signature are produced over an explicit allowlist.
- External replications: **0**. Independent review: **0**.

## 5. What genuinely improved

1. **The representation ceiling is broken.** A two-stage composition schema
   moves solve from 0.000 to 0.615, with 24/24 paired wins, at ~2.7k ops/task.
2. **Causal attribution is sharp.** The mechanism is the *pair* `{beam,
   two_stage}`; the interaction is +0.573. `three_stage` is redundant
   conditional on it; `cegis` is inert.
3. **A methodological error was found and corrected.** Factorial main effects
   are not causal estimands under strong interactions. Future studies must
   preregister conditional effects (or the interaction), not average main
   effects.
4. **A genuine selection negative is established.** Fine-grained mechanism
   selection across composition families fails even with a multi-family dev
   board. This rules out "just use more dev families" as the fix.

## 6. What did not improve

No architecture was promoted; no recursive improvement was demonstrated; no
cross-family selection claim is supported; the frozen verdict is negative. The
compositional result is bounded to catalogs built into the engine.

## 7. Exact next research objective

**Depth-3 with unseen primitives, and causal-core selection.**

1. Build depth-3 compositions from primitive *families not present* in the
   current atom/reducer catalogs (e.g., run-length and digit-level transforms),
   and preregister the conditional effect of a three-stage schema at
   `beam+two_stage` fixed on. Falsifier: conditional effect ≤0.03.
2. Change the selection target from "exact bundle" to **causal-core selection**:
   select the mechanism class (does it contain the beam+two_stage core?) and
   only then test secondary levers. Preregister regret relative to the causal
   core, not exact top-tier membership.
3. If both hold, rebuild the selector pool on the expanded substrate and require
   a randomized selection advantage with p<0.05.

## 8. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

The compositional result is a constructed-substrate representation finding, not
evidence of general intelligence, open-ended composition, or recursive
self-improvement.
