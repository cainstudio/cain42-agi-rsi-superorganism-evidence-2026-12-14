# RSI-HOE-1 — Cross-Type Third-Order Meta-Evolution (Honest Negative Primary Result & Epistasis Diagnosis)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HOE-1-CROSS-TYPE-THIRD-ORDER-EVOLUTION` · **Attempt:** `1` (first frozen run, no retry)  
**Prereg SHA-256:** `7fef479fbc1fe592…` (RFC-3161 verified at `https://timestamp.sectigo.com`, fresh drand beacon)  
**Verdict:** **`CROSS_TYPE_THIRD_ORDER_EVOLUTION_NOT_SUPPORTED`** — **3/7** primary hypotheses passed (`H1 ✅ H2 ❌ H3 ❌ H4 ✅ H5 ❌ H6 ❌ H7 ✅`)  
**External replications:** `0` · **Model calls:** `0` · **Total charged ops:** `186,072,154` · **Wall time:** `254.82 s`

---

## 1. Scientific Motivation & Competing Hypotheses

Across CAIN-42's verified record (`OOS-10`, `INV-2`, `PRIM-29`, `CERT-1/2`, `COMP-5`), two major acceptance gates remained unresolved:
1. **Gate I (Third-Order RSI: FAIL):** prior third-order attempts (`SO-3`, `PRIM-21..27`) tuned scalar triggers or candidate sort orders in flat policy spaces and failed against frozen/compute-matched controls.
2. **Gates B / J / K (Non-Algebraic Operator Invention & Cross-Representation Transfer: PARTIAL / FAIL):** prior studies operated exclusively on 1D integer lists inside algebraic or unary-chain closures.

`RSI-HOE-1` constructed **four non-isomorphic typed domains** (`SEQ` 1D sequences, `GRAPH` weighted directed graphs, `GRID` 2D spatial stencils, `INTERVAL` weighted interval schedules) sharing a non-algebraic combinator algebra (`gate`, `pos`, `neg_clip`, `gt1`, `sq`, `abs`, `mul`, `sub`, `max2`, `sum`, `max`, `count_pos`, `span`, `s_add`, `s_sub`, `s_mul`), a 972-configuration composable improver space (6 axes: `dedup_mode`, `abstraction_mode`, `residual_mode`, `falsify_mode`, `forgetting_mode`, `budget_alloc`), **OOS-Probe-Augmented Observational Equivalence (`OE+OOS`)** for anti-masquerade separation, **AST Anti-Unification (`lgg_ast`)** for domain-free `HOLE:VEC` combinator lifting, and an additive ridge **Third-Order Meta-Scientist** trained on `SEQ + GRAPH` and tested cold-start (from weak `GEN0_WEAK`, strictly 6 candidate trials) on protected unseen `GRID` and `INTERVAL` across **8 independent drand-seeded lineages** ($n = 224$ solvable + $32$ unsolvable = $256$ protected tasks per arm).

---

## 2. Primary Confirmatory Results (Protected `GRID + INTERVAL`, 8 Lineages, `n = 224` Solvable + `32` Unsolvable)

| Arm | Solve Rate (k/224) | Wilson 95% CI | GRID | INTERVAL | FP (/256) | CP95 FP UB | Mean Task Ops | Episode Meta Ops |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `GEN0_BASE` | 0.2455 (55/224) | [0.194, 0.306] | 0.241 | 0.250 | 65 | 0.303 | 2,962.6 | 0 |
| `FROZEN_G1_2ND` | 0.2946 (66/224) | [0.239, 0.357] | 0.232 | 0.357 | 42 | 0.207 | 3,282.5 | 54,530 |
| `HUMAN_STATIC` | 0.4286 (96/224) | [0.365, 0.494] | 0.393 | 0.464 | 43 | 0.211 | 3,059.3 | 51,227 |
| `NONREC_CM_5X` (5× cap) | **0.6786 (152/224)** | [0.615, 0.736] | 0.679 | 0.679 | 43 | 0.211 | 6,303.0 | 0 |
| `FROZEN_META_GEN0` | 0.3527 (79/224) | [0.293, 0.417] | 0.286 | 0.420 | 65 | 0.303 | 2,815.7 | 348,299 |
| `FROZEN_META_CAL` | 0.4911 (110/224) | [0.426, 0.556] | 0.464 | 0.518 | 10 | 0.066 | 3,333.9 | 353,667 |
| `RANDOM_META_CM` | 0.5223 (117/224) | [0.457, 0.587] | 0.473 | 0.571 | 7 | 0.051 | 3,361.7 | 362,765 |
| `SHUFFLED_META_CTRL` | 0.3259 (73/224) | [0.268, 0.390] | 0.268 | 0.384 | 61 | 0.286 | 2,931.4 | 349,494 |
| `THIRD_ORDER_POLICY` | **0.5848 (131/224)** | [0.519, 0.647] | 0.545 | 0.625 | **1** | **0.018** | 3,458.8 | 381,965 |
| `THIRD_ORDER_FULL` | 0.5446 (122/224) | [0.479, 0.609] | 0.527 | 0.562 | 4 | 0.035 | 3,453.8 | 378,644 |

### Primary Paired Contrasts (Exact Two-Sided McNemar, Holm-Bonferroni Adjusted)

| Endpoint | Contrast | Diff | W / L | Exact $p$ | Holm $p$ | Prereg Gate |
|---|---|---:|---:|---:|---:|---|
| `H1` | `THIRD_ORDER_FULL` vs `FROZEN_META_GEN0` | +0.1920 | 57 / 14 | $2.67 \times 10^{-7}$ | $1.33 \times 10^{-6}$ | **PASS ✅** |
| `H2` | `THIRD_ORDER_FULL` vs `FROZEN_META_CAL` | +0.0536 | 26 / 14 | $8.07 \times 10^{-2}$ | $1.61 \times 10^{-1}$ | **FAIL ❌** |
| `H3` | `THIRD_ORDER_FULL` vs `RANDOM_META_CM` | +0.0223 | 26 / 21 | $5.60 \times 10^{-1}$ | $5.60 \times 10^{-1}$ | **FAIL ❌** |
| `H4a` | `THIRD_ORDER_FULL` vs `SHUFFLED_META_CTRL` | +0.2188 | 56 / 7 | $1.36 \times 10^{-10}$ | $9.55 \times 10^{-10}$ | **PASS ✅** |
| `H4b` | `THIRD_ORDER_POLICY` vs `SHUFFLED_META_CTRL` | +0.2589 | 66 / 8 | $1.81 \times 10^{-12}$ | $1.45 \times 10^{-11}$ | **PASS ✅** |
| `H5a` | `THIRD_ORDER_FULL` vs `HUMAN_STATIC` | +0.1161 | 53 / 27 | $4.87 \times 10^{-3}$ | $1.69 \times 10^{-2}$ | **FAIL ❌** ($p_{\text{Holm}} \ge 0.01$) |
| `H5b` | `THIRD_ORDER_FULL` vs `FROZEN_G1_2ND` | +0.2500 | 69 / 13 | $2.26 \times 10^{-10}$ | $1.35 \times 10^{-9}$ | (passes sub-check) |
| `H6` | `THIRD_ORDER_FULL` FP ≤ 0.02 & CP95 UB ≤ 0.03 | 4/256 (0.0156) | — | UB=0.0354 | — | **FAIL ❌** (UB > 0.03; `0/32` unsolv FP) |
| `H7` | Gate L Pre-run Prediction ($n=96$ cold-start trials) | $r=0.8887$, $\rho=0.8071$ | vs shuf $r=0.1032$ | perm $p=0.0005$ | — | **PASS ✅** |

---

## 3. Secondary & Diagnostic Findings (What Worked vs. Why `THIRD_ORDER_FULL` Failed)

1. **Gate L (Autonomous Scientist Outcome Prediction) — Strongly Positive (`H7 PASS`):**
   On 96 cold-start candidate trials on unseen `GRID` and `INTERVAL`, `THIRD_ORDER_POLICY` achieved **Pearson $r = 0.9122$ ($\rho = 0.8110, p = 0.0005$)** and `THIRD_ORDER_FULL` achieved **$r = 0.8887$ ($\rho = 0.8071, p = 0.0005$)** vs `SHUFFLED_META_CTRL` **$r = 0.1032$ ($p = 0.147$)**.
2. **Conditional Regime Adaptation (`Part S2`) — Cleanly Positive:**
   On zero-masquerade `INTERVAL_CLEAN`, `THIRD_ORDER_FULL` **dropped `oos_support` on 8/8 lineages (`0/8` selected)** whereas blind `COPY_G2_SPEC` kept it on `8/8`, yielding **higher solve rate (`0.4792` vs `0.3542`, +12.5 pts) at lower ops (`3,694` vs `3,861`, `0.957×`)**.
3. **Cross-Type Domain-Free LGG Combinator Transfer (`Part B`, `CAP=4200`, `n=96` Hard `DEEP+SHIFT` Tasks):**
   Pure domain-free schemas (`sum(gate(sq(?0),?1))`, `sum(mul(pos(?0),?1))`) lifted from `SEQ+GRAPH` transferred zero-shot to `GRID+INTERVAL`:
   - `LGG_CROSS`: **50/96 (52.08%) at 2,828.3 ops** (`fp=2`)
   - `NO_ABSTRACTION`: 39/96 (40.63%) at 3,052.7 ops (paired McNemar $p=0.080$)
   - `CONCRETE_ONLY`: 33/96 (34.38%) at 3,047.0 ops (22W/5L, **$p=0.0015$**)
   - `LGG_LOCAL`: 32/96 (33.33%) at 3,037.2 ops (24W/6L, **$p=0.0014$**)
   - `NONREC_5X_FACT` (5× budget): 85/96 (88.54%) at **6,782.7 ops** (2.40× more ops).
4. **Falsification Controls (`Part S3`) — All Pass:**
   Label-shuffle yielded **0/24 accepts, 0/24 solves**; **100%** of CAIN governance SHA-256 hash-chained promotion receipts verified cleanly.
5. **THE DECISIVE CAUSAL DIAGNOSIS — Why `H2/H3/H5/H6` Failed (Epistasis Blindness):**
   - Inspecting the promoted specs across `L0..L7` revealed a striking paradox: **0/8 lineages of `THIRD_ORDER_FULL` ever promoted `lgg_cross`**, even though `THIRD_ORDER_FULL` had already lifted the winning cross-type schemas AND Part B proved `LGG_CROSS` boosts hard solve rate by +11.5 to +18.8 pts at lower ops!
   - **Root cause:** `ThirdOrderMetaScientist` used an **additive main-effects ridge surrogate** ($\widehat{\Delta J} = \sum_i w_i^\top \mathbf{d}$) with zero interaction terms. When `lgg_cross` is screened alone under `budget_alloc=base_heavy` (Stage A gets only 4% budget), its isolated main effect is $\approx 0$ or negative; likewise `abstraction_first` tested alone under `abstraction_mode=none` has zero main effect. The additive model therefore concluded BOTH were useless and never proposed the coupled `(lgg_cross, abstraction_first, mdl_coverage)` bundle.
   - Worse, spending training trials on uncoupled `lgg_cross` diluted sample coverage on `oe/add_sub/oos_support`, causing `THIRD_ORDER_FULL` (`0.5446`, `fp=4`, with `L6 INTERVAL` picking `random_probe` for 3 FPs) to **underperform its own ablation `THIRD_ORDER_POLICY`** (`0.5848`, **`fp=1/256 = 0.39%`**, CP95 UB `0.0184 <= 0.03`; exploratory vs `FROZEN_META_CAL`: `+0.0938`, 35W/14L, $p=0.0038$; vs `HUMAN_STATIC`: `+0.1563`, 54W/19L, $p=5.06 \times 10^{-5}$).
   - Finally, `FROZEN_META_GEN0` (`0.3527`) → `FROZEN_META_CAL` (`0.4911`) shows that **+0.1384** of the `H1` gain came from **selector calibration** (rejecting masquerades), while the remaining proposal-policy lift was `+0.0536` (`FULL`, non-significant) / `+0.0938` (`POLICY`, exploratory).

---

## 4. Verification & Next Objective (`RSI-HOE-2`)

- **Zero-CAIN offline verifier (`verify_hoe1_offline.py`):** independently re-implemented all 4 domains, AST parser/evaluator, ledger sum checks, statistics, and seal checks; replayed **5,072/5,072 rows** and **2,595/2,595 accepted ASTs** with **0 errors** (`HOE1 VERIFIED`) and caught **8/8** adversarial tamper mutations.
- **Exact Next Objective (`RSI-HOE-2`):** replace the additive main-effects surrogate with a **Pairwise Epistatic Interaction Surrogate + Full-Space Exact Argmax Proposal (`EpistaticMetaScientist`)** and test directly against `HOE-1`'s additive predecessor (`THIRD_ORDER_ADDITIVE`), `FROZEN_META_CAL`, `RANDOM_META_CM`, `SHUFFLED_EPISTATIC_CTRL`, and `HUMAN_STATIC` on fresh drand lineages.
- **Standing Status Unchanged:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`. External replications: `0`.
