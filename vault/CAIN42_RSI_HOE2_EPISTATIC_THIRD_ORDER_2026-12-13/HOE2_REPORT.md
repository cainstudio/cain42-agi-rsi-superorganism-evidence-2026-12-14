# RSI-HOE-2 — Epistatic Dual-Kernel Third-Order Meta-Evolution vs. Additive Gen-1 Predecessor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HOE-2-EPISTATIC-THIRD-ORDER-EVOLUTION` · **Attempt:** `1` (first frozen run, no retry)  
**Prereg SHA-256:** `d20a263ceba906f6…` (RFC-3161 verified at `https://timestamp.sectigo.com`, fresh drand beacon)  
**Verdict:** **`EPISTATIC_THIRD_ORDER_EVOLUTION_PARTIAL`** — **5/7** primary hypotheses passed (`H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ❌ H7 ❌`)  
**External replications:** `0` · **Model calls:** `0` · **Total charged ops:** `183,439,067` · **Wall time:** `238.67 s`

---

## 1. Scientific Motivation (Directly Derived from `RSI-HOE-1`'s Failure)

Cycle 1 (`RSI-HOE-1`, sealed `NOT_SUPPORTED`, 3/7) established high Gate-L predictive correlation ($r = 0.889\text{–}0.912$) and strong causal attribution over shuffled logs ($p_{\text{Holm}} < 10^{-9}$), **but falsified additive main-effect third-order meta-learning (`H2, H3, H5, H6` failed)**. Post-hoc diagnosis identified the exact failure mechanism: **epistasis blindness** — an additive main-effects surrogate ($\widehat{\Delta J} = \sum_i w_i^\top \mathbf{d}$) assigned near-zero or negative main effects to co-dependent mechanisms (`lgg_cross` requires `abstraction_first` + `mdl_coverage` + `oe` + `add_sub` + `oos_support`), promoting `lgg_cross` in **0/16** cold-start episodes despite Part B proving `lgg_cross` boosts hard solve rate by `+18.8 pts` at lower ops.

`RSI-HOE-2` tests whether a **Gen-2 Third-Order Meta-Scientist (`EpistaticMetaScientist`)** overcomes epistasis blindness and directly outperforms its own Gen-1 predecessor (`THIRD_ORDER_ADDITIVE_HOE1`) and every control when **all 9 arms execute on the exact same V2 compositional solver engine (`solve_task_v2`, zero solver-engine confound)**:

1. **Hierarchically Shrunk Dual-Kernel Epistasis Surrogate (`DualEpistasisSurrogate`):** exact dual kernel ridge regression over intercept + main effects ($2.0 c$) + masquerade-regime conditioning ($2.5 m_1 m_2 c$) + cross-library context ($1.5 x_1 x_2 c$) + exact 147-dim pairwise epistasis ($0.25 \cdot \binom{c}{2}$), predicting both utility $\hat{U}(s, \mathbf{d})$ and false-positive rate $\widehat{\text{FP}}(s, \mathbf{d})$ from real `SEQ + GRAPH` trials (zero hardcoded pairs or repair rules).
2. **Orthogonal Multi-Axis Covering Training Design:** explores diverse multi-axis combinations during `SEQ + GRAPH` training instead of 1-axis perturbations from `GEN0_WEAK`.
3. **Risk-Constrained Full-Space 972-Architecture Acquisition + Online Gen-2 Bayesian Refinement:** scores all 972 candidate architectures on cold-start `GRID` and `INTERVAL` (strictly 6 candidate evaluations from `GEN0_WEAK`), penalizing predicted masquerade risk, with every promotion governed by hash-chained SHA-256 CAIN receipts (`NO AUTHORIZATION → NO EXECUTION`).

---

## 2. Primary Confirmatory Results (Protected `GRID + INTERVAL`, 8 Fresh Drand Lineages, `n = 224` Solvable + `32` Unsolvable)

| Arm | Protected Solve (`k/224`) | Wilson 95% CI | GRID | INTERVAL | `lgg_cross` Promoted | FP (`/256`) | Mean Task Ops | Lineage Wins (`EPIST` vs arm) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `FROZEN_G1_2ND` | 0.3080 (69/224) | [0.251, 0.371] | 0.205 | 0.411 | 0/16 | 30 | 3,468.9 | 8W / 0T / 0L |
| `HUMAN_STATIC` | 0.4062 (91/224) | [0.344, 0.472] | 0.321 | 0.491 | 0/16 | 31 | 3,272.9 | 8W / 0T / 0L |
| `SHUFFLED_EPISTATIC_CTRL` | 0.3973 (89/224) | [0.335, 0.463] | 0.304 | 0.491 | 2/16 | 65 | 2,819.2 | 8W / 0T / 0L |
| `FROZEN_META_CAL` | 0.5045 (113/224) | [0.440, 0.569] | 0.491 | 0.518 | 5/16 | 10 | 3,389.3 | 8W / 0T / 0L |
| `RANDOM_META_CM` | 0.5938 (133/224) | [0.528, 0.656] | 0.554 | 0.634 | 6/16 | 5 | 3,245.6 | 7W / 0T / 1L |
| `THIRD_ORDER_EPISTATIC_NOCROSS` | 0.5982 (134/224) | [0.533, 0.660] | 0.509 | 0.688 | 0/16 | 3 | 3,333.6 | — |
| `THIRD_ORDER_ADDITIVE_HOE1` (Gen-1) | 0.6116 (137/224) | [0.546, 0.673] | 0.545 | 0.679 | 1/16 | 3 | 3,449.2 | 7W / 1T / 0L |
| `NONREC_CM_5X` (5× cap = 24,000) | 0.6518 (146/224) | [0.587, 0.711] | 0.643 | 0.661 | 0/16 | 32 | 6,612.5 | 6W / 1T / 1L |
| **`THIRD_ORDER_EPISTATIC_FULL` (Gen-2)** | **`0.7277 (163/224)`** | **`[0.666, 0.782]`** | **`0.661`** | **`0.795`** | **`14/16`** | **`4`** | **`2,962.1`** | — |

### Exact Paired McNemar Contrasts (Holm-Bonferroni Adjusted Across All 7 Primary Binary Contrasts)

| Endpoint | Contrast | Diff | W / L | Exact $p$ | Holm $p$ | Prereg Gate |
|---|---|---:|---:|---:|---:|---|
| `H1` | Gen-2 `EPISTATIC_FULL` vs Gen-1 `ADDITIVE_HOE1` | **+0.1161** | 36 / 10 | $1.56 \times 10^{-4}$ | **$1.56 \times 10^{-4}$** | **PASS ✅** |
| `H2` | `EPISTATIC_FULL` vs `FROZEN_META_CAL` | **+0.2232** | 56 / 6 | $2.97 \times 10^{-11}$ | **$1.19 \times 10^{-10}$** | **PASS ✅** |
| `H3` | `EPISTATIC_FULL` vs `RANDOM_META_CM` | **+0.1339** | 39 / 9 | $1.52 \times 10^{-5}$ | **$3.04 \times 10^{-5}$** | **PASS ✅** |
| `H4a` | `EPISTATIC_FULL` vs `SHUFFLED_EPISTATIC_CTRL` | **+0.3304** | 80 / 6 | $1.31 \times 10^{-17}$ | **$6.56 \times 10^{-17}$** | **PASS ✅** |
| `H4b` | `EPISTATIC_NOCROSS` vs `SHUFFLED_EPISTATIC_CTRL` | **+0.2009** | 54 / 9 | $6.11 \times 10^{-9}$ | **$1.83 \times 10^{-8}$** | **PASS ✅** |
| `H5a` | `EPISTATIC_FULL` vs `HUMAN_STATIC` | **+0.3214** | 75 / 3 | $5.24 \times 10^{-19}$ | **$3.14 \times 10^{-18}$** | **PASS ✅** |
| `H5b` | `EPISTATIC_FULL` vs `FROZEN_G1_2ND` | **+0.4196** | 103 / 9 | $2.32 \times 10^{-21}$ | **$1.62 \times 10^{-20}$** | **PASS ✅** |
| `H5c` | `EPISTATIC_FULL` vs `NONREC_CM_5X` (safety + ops) | +0.0759 solve; FP 4 vs 32; **0.448× ops** (`2,962` vs `6,613`) | — | — | — | **PASS ✅** |
| `S1` | `EPISTATIC_FULL` vs `EPISTATIC_NOCROSS` (cross-type lift) | **+0.1295** | 36 / 7 | **$8.96 \times 10^{-6}$** | (secondary) | **POSITIVE ✅** |

---

## 3. Honest Disclosure of the Two Failed Preregistered Gates (`H6` & `H7`)

1. **`H6` FAILED (Soundness Upper Bound: `4/256 = 1.56%`, CP95 UB = `0.0354 > 0.0300`):**
   - `THIRD_ORDER_EPISTATIC_FULL` achieved **0/64** false positives on adversarial `MASQ` tasks (100% masquerade protection) and **0/32** false positives on `UNSOLVABLE` controls, meeting the point-estimate target (`1.56% <= 2.0%`).
   - However, **4/256** tasks produced a false positive (missing the strict `<= 0.0300` 95% Clopper-Pearson upper bound by 1 task: 3/256 gives UB `0.0299`). Inspecting all 4 cases revealed **correlated-feature latent masquerades on non-degenerate `SHIFT`/`DEEP` tasks** (3 on `INTERVAL SHIFT`, 1 on `GRID DEEP`, e.g., `sum(gate(sq(cell), nbr4_diff))` matching `sum(gate(sq(pos(cell)), nbr4_diff))` across all 8 visible+probe inputs because `nbr4_diff > 0` coincided with `cell > 0` on small 3×3 grids). This is a genuine remaining soundness limit requiring **candidate-pair separating queries** (querying inputs where two visible-consistent hypotheses disagree, not only support-envelope outliers).
2. **`H7` FAILED (Range-Restriction Paradox on Gate L: $r = 0.1871$, perm $p = 0.0385$):**
   - `THIRD_ORDER_EPISTATIC_FULL` broke epistasis blindness (`lgg_cross` promoted **`14/16`** vs `1/16` for `HOE-1`!) and beat `SHUFFLED_EPISTATIC_CTRL` ($r = -0.4202, p = 1.0$) decisively on prediction correlation.
   - However, its Pearson $r = 0.1871$ missed the preregistered `>= 0.40` threshold due to **top-k range restriction**: unlike `HOE-1` (which proposed weak 1-axis mutations spanning utilities `0.05..0.70`, yielding $r = 0.912$), `HOE-2`'s full-space argmax ONLY queried the top-0.6% elite tail of the 972-architecture space (`0.55..0.80`), compressing variance within the evaluated proposals. Future Gate-L evaluations must measure surrogate calibration on a stratified probe panel rather than solely on argmax-selected elite proposals.
3. **`S2` Clean-Regime Adaptation (`INTERVAL_CLEAN`):**
   - `THIRD_ORDER_EPISTATIC_FULL` beat blind `COPY_G2_SPEC` on both solve rate (`0.6771` vs `0.6250`, `+5.2 pts`) and ops (`3,428.6` vs `3,635.7`, `0.943×`), dropping `oos_support` on `3/8` lineages vs `0/8` for `COPY_G2_SPEC` (partial conditional adaptation; weaker than `HOE-1`'s `8/8` drop rate because `EPISTATIC_FULL` weighted the regime-invariant epistatic bundle heavily).

---

## 4. Independent Verification, Tamper Suite & External Reproduction Kit

- **Zero-CAIN offline verifier (`verify_hoe2_offline.py`):** pure Python 3 stdlib; independently re-implemented all 4 domains, AST parser/evaluator, ledger sums, oracle cap ($\le 2$), paired McNemar, Holm-Bonferroni, Clopper-Pearson bounds, Gate-L correlation, and verdict; replayed **3,424/3,424 rows** and **1,847/1,847 accepted ASTs** with **0 errors (`HOE2 VERIFIED`)** and caught **8/8** adversarial tamper mutations.
- **Standalone External Reproduction Kit (`reproduce_hoe2/`):** pure Python 3 stdlib, zero CAIN imports, verified under `python3 -I` from an isolated `/tmp` directory on both frozen drand seeds and a fresh independent seed. External replications remain **0** until an unaffiliated researcher runs it independently.
- **Honest Bounds:** constructed 4-domain micro-DSL (`SEQ`, `GRAPH`, `GRID`, `INTERVAL`); finite 972-architecture composable improver space (not unconstrained open-ended code synthesis); single host, single team, 0 external replications; standing status unchanged: **`AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`**.
