# RSI-RESID-1 — Residual-Guided Multi-Generation Representation Recursion, Mixed Additive-Multiplicative Synthesis, Probe-Gated Cross-Generation Integrity, and Diagnostic Strategic Forgetting

**Organization:** FIRME AI CORPORATION  
**Scientific Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**  
**Study ID:** `RSI-RESID-1-RESIDUAL-RECURSION-AND-FORGETTING` · **Attempt:** `1` (first frozen run, zero retries)  
**Preregistration SHA-256:** `36e7d64deccf0551...` (frozen via `prereg_guard.freeze`, RFC-3161 verified at `https://timestamp.sectigo.com`, fresh public `drand` beacon)  
**Verdict:** **`RESIDUAL_RECURSION_AND_DIAGNOSTIC_FORGETTING_SUPPORTED`** — **H1–H7 all PASS (`7/7`)**  
**External replications:** `0` · **Model calls:** `0` · **Total charged ops:** `39,607,170` · **Wall time:** `71.19 s`

---

## 1. Frontier State Inspected & Architectural Limitations Targeted

Before writing code, we audited the verified HEAD state (`0ec063031` — `RSI-INV-2`, `RSI-PRIM-29`, `RSI-PRIM-30`, `RSI-COMP-5`, `RSI-CERT-1/2`) and identified **four tightly coupled unresolved architectural ceilings**:

1. **Factor-Share / Residual Recombination Boundary (`INV-2` `N8`):** `RSI-INV-2` (`ITER2`) reached depth-12 `F1·F2·F3` at `4,124` ops, but scored **`0/6 (0.000)`** on `N8 = (len·range·sum·max)²` despite retaining `F1 = (len·range)²`. Its only fallback (`FLAT2`, 1,478 unselected terms) cost `385,672` ops (`90×`) and still failed depth-12 (`0/6`, `2.36M` ops). Likewise, `PRIM-29`'s 1-step `QuotientFactorizer` scores **`0.000`** whenever a factor is missing from the retained pool.
2. **Mixed Additive-Multiplicative Unseen Residuals:** Both `INV-2`'s `LIN_ITER1` and `PRIM-29`'s `G1_LINEAR_TRANSFER` require **every** additive summand to already exist in the pool; `QuotientFactorizer` requires pure multiplicative divisibility ($y \bmod f_i = 0$). Neither can solve $y(x) = c \cdot u(x) + s \cdot v(x)$ when $v(x)$ is an *unseen* composite product absent from the pool.
3. **Cross-Generation Cascading Twin Poisoning:** `RSI-PRIM-30` (`2e98c2c8d`) proved that same-distribution validation accepts extensionally wrong twins (`range` vs `max` on `min=0`; `sum_sq` vs `sum` on `{0,1}`) `39.6%` of the time in single-step discovery, but never tested whether Gen-1 decoy promotion cascades into Gen-2 OOD collapse, nor whether disagreement-triggered probing eliminates fixed 12-probe overhead.
4. **Bounded-Capacity Strategic Forgetting Under Distractors vs Regime Shift (`INV-2` §11.3–11.4):** Unbounded retention (`NO_FORGET`) inflates search ops under distractors; recency eviction (`LRU`) flushes foundational primitives; static frequency/coverage retention (`LFU_SPAN`) risks lock-in when the task distribution genuinely shifts.

---

## 2. Novel Computational Primitives Introduced (`cain/meta_evo_v10/resid1_residual_recursion.py`)

1. **`solve_residual_peel` (Algebraic Residual-Guided Recursive Factorization):** When 1-step $O(|\mathcal{P}|)$ `QuotientFactorizer` fails, identifies exact zero-safe divisors $u \in \mathcal{P}$ across all visible examples, ranks divisors by canonical factor weight descending (peeling promoted composites before singletons) with smallest-residual tie-breaking, computes exact multiplicative residuals $r_k = y_k / u(x_k)$, and invokes $O(|\mathcal{P}|)$ `QuotientFactorizer` on $r_k$, verifying $u(x)q(x) = y(x)$ on all visible examples.
2. **`solve_additive_residual` (Additive-Residual + Quotient Synthesis):** For promoted pool terms $u \in \mathcal{P}_{\text{prom}}$ and small integer coefficients $c \in \{1,-1,2,-2\}$, sign $s \in \{1,-1\}$, forms exact additive residuals $r_k = s(y_k - c \cdot u(x_k))$ and invokes $O(|\mathcal{P}|)$ `QuotientFactorizer` on $r_k$.
3. **`discover_with_probe_policy(..., "ADAPTIVE_DISAGREE_PROBE")` (Disagreement-Driven Minimal Structural Probing):** Runs one $O(|\mathcal{P}|)$ pass collecting all visible- and dev-consistent canonical concepts. If only 1 concept survives → **0 oracle queries**. If $>1$ survive (twin ambiguity detected) → greedily selects the structural probe maximizing candidate-set split and queries the black box until 1 concept remains.
4. **`BoundedMemoryManager(..., "ADAPTIVE_META_FORGET")` (Diagnostic Shift-Aware Forgetting at Hard Capacity $K=6$):** Operates strictly within $K=6$ active slots (identical capacity to `LRU_FORGET`, `RAND_FORGET`, `LFU_SPAN_FORGET`). Protects reused core terms against disjoint one-off distractors via a probation slot, while monitoring core dormancy ($\ge 4$ consecutive core misses) combined with coherent new-regime recurrence or composite formation to demote dormant prior-regime terms to probation and decay stale reuse counts.

**Strict Compute & Leakage Accounting:** Every primitive evaluation, arithmetic/divisibility/residual step, hash lookup, Cramer op, and oracle query (`+2` ops + `+1` query counter) is charged to `Ledger`. `ProtectedTaskView` physically omits `hidden_eval`; solvers never observe hidden examples.

---

## 3. Confirmatory Results (Frozen Drand Seeds, Attempt 1)

Two structurally distinct lineages tested across 3 promoted generations (`Gen-0 -> Gen-1 -> Gen-2 -> Gen-3`):
- **Lineage A** (squared-pair basis): `R1 = {F1, F2, F3}` (wt 4), `R2 = {G1=F1·F2, G2=F2·F3}` (wt 8), `R3 = {H12=F1·F2·F3}` (wt 12). Dev ops: `1,328`.
- **Lineage B** (asymmetric 3-factor basis): `R1 = {B1, B2, B3}` (wt 3), `R2 = {BG1=B1·B2, BG2=B2·B3}` (wt 6), `R3 = {BH9=B1·B2·B3}` (wt 9). Dev ops: `1,356`.

### 3.1 Module A — Multi-Generation Residual Boundary Recursion (`n=16` confirmatory seeds/family, `n=6` for `FLAT2_QUOT_REF`)

| Family | `INV2_ITER2` | `PRIM29_QUOT_G2` | `PEEL_BASE57` | `PEEL_ITER1` | `PEEL_ITER2` | `PEEL_ITER3` | `WRONG_LINEAGE` | `NONREC_CM_5X` | `FLAT2_QUOT_REF` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **N8** (wt 8 bnd) | 0.000 (5,923) | 0.000 (208) | 0.000 (2,270) | **1.000 (1,006)** | 1.000 (1,022) | 1.000 (1,029) | 1.000\* (1,015) | 0.000 (5,147) | 1.000 (2,747) |
| **N8s** (shifted) | 0.000 (5,921) | 0.000 (205) | 0.000 (2,252) | **1.000 (1,002)** | 1.000 (1,016) | 1.000 (1,023) | 1.000\* (1,016) | — | — |
| **N12** (wt 12 bnd) | 0.000 (5,921) | 0.000 (208) | 0.000 (2,282) | 0.000 (2,432) | **1.000 (1,041)** | 1.000 (1,048) | 0.000 (2,509) | 0.000 (5,240) | 0.000 (4,249) |
| **N12s** (shifted) | 0.000 (5,921) | 0.000 (206) | 0.000 (2,231) | 0.000 (2,379) | **1.000 (1,006)** | 1.000 (1,013) | 0.000 (2,452) | — | — |
| **N16** (wt 16 bnd) | 0.000 (5,922) | 0.000 (224) | 0.000 (2,708) | 0.000 (2,873) | 0.000 (2,976) | **1.000 (1,454)** | 0.000 (3,063) | 0.000 (7,272) | — |
| **N16s** (shifted) | 0.000 (5,922) | 0.000 (222) | 0.000 (2,687) | 0.000 (2,849) | 0.000 (2,951) | **1.000 (1,444)** | 0.000 (3,039) | — | — |
| **BN7** (Lin B wt 7) | 0.000 (5,921) | 0.000 (210) | 0.000 (2,258) | **1.000 (961)** | 1.000 (976) | 1.000 (983) | 0.000 (2,445) | 0.000 (4,917) | — |
| **BN10** (Lin B wt 10) | 0.000 (5,921) | 0.000 (215) | 0.000 (2,374) | 0.000 (2,518) | **1.000 (1,135)** | 1.000 (1,142) | 0.000 (2,583) | 0.000 (5,714) | — |
| **BN13** (Lin B wt 13) | 0.000 (5,921) | 0.000 (220) | 0.000 (2,612) | 0.000 (2,784) | 0.000 (2,895) | **1.000 (1,397)** | 0.000 (2,845) | 0.000 (6,989) | — |
| **BN13s** (shifted) | 0.000 (5,921) | 0.000 (217) | 0.000 (2,581) | 0.000 (2,752) | 0.000 (2,862) | **1.000 (1,392)** | 0.000 (2,819) | — | — |
| **CTRL_A / CTRL_B** | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | **0.000** | 0.000 | — | — |

*\*Disclosed cross-lineage factor-sharing finding:* `WRONG_LINEAGE_PEEL` solved `N8` (`1.000`) because Lineage B's `B2 = len·max·sum` divides `N8 = (len·range·sum·max)²` leaving `B2 · range²`, a 2-term product in Lineage B's pool. On `N12`, `N16`, `BN7`, `BN10`, and `BN13`, `WRONG_LINEAGE_PEEL` scored **`0.000` (0/80)**, proving specificity at every higher boundary.

**Causal Staircase:** `PEEL_BASE57` (`0.000`) → `PEEL_ITER1` (closes `N8`/`BN7` `1.000`, fails `N12`/`BN10` `0.000`) → `PEEL_ITER2` (closes `N12`/`BN10` `1.000`, fails `N16`/`BN13` `0.000`) → `PEEL_ITER3` (closes `N16`/`BN13` `1.000` at `~1,400` ops). Both recursive promotion AND residual peeling are individually necessary and jointly sufficient. `NONREC_CM_1X` and `NONREC_CM_5X` (`5×` compute budget) scored **`0.000` (0/96)** across all boundary tasks. Compared to `INV-2`'s `FLAT2` (`385,672` ops on `N8`), `PEEL_ITER2` (`1,022` ops) is **`377×` cheaper**; even against `FLAT2` upgraded with `QuotientFactorizer` (`FLAT2_QUOT_REF`, `2,747` ops on `N8`), `PEEL_ITER2` is **`2.69×` cheaper** on `N8` and solves `N12` where `FLAT2_QUOT_REF` fails (`0/6`).

### 3.2 Module B — Mixed Additive-Multiplicative Unseen-Residual Synthesis (`n=16` seeds/family)

| Family | `LIN_ITER2` | `QUOTIENT_ITER2` | `ADD_RESID_BASE57` | `WRONG_LINEAGE_ADD` | `NONREC_ADD_CM_5X` | **`ADD_RESID_ITER2`** |
|---|---:|---:|---:|---:|---:|---:|
| **M1** `F1+(sum·max)²` | 0.000 (6,487) | 0.000 (186) | 0.000 (81,439) | 0.000 (7,797) | 0.000 (16,577) | **1.000 (3,315)** |
| **M2** `2·G1-(max·range)²` | 0.000 (6,545) | 0.000 (191) | 0.000 (81,620) | 0.000 (7,938) | 0.000 (13,850) | **1.000 (2,770)** |
| **M1s** (shifted) | 0.000 (6,365) | 0.000 (186) | 0.000 (81,361) | 0.000 (7,808) | — | **1.000 (3,312)** |
| **BM1** `B1+(max·range)²` | 0.000 (6,525) | 0.000 (188) | 0.000 (81,442) | 0.000 (7,825) | 0.000 (24,403) | **1.000 (4,880)** |
| **BM2** `2·BG1-(sum·max)²` | 0.000 (6,539) | 0.000 (194) | 0.000 (82,586) | 0.000 (7,996) | 0.000 (14,095) | **1.000 (2,819)** |
| **BM1s** (shifted) | 0.000 (6,542) | 0.000 (190) | 0.000 (81,694) | 0.000 (7,854) | — | **1.000 (4,924)** |
| **CTRL_MA / CTRL_MB** | 0.000 | 0.000 | 0.000 | 0.000 | — | **0.000 (0 FP)** |

`ADD_RESID_ITER2` solves **`96/96` (`1.000`)** unseen-residual mixed additive-multiplicative tasks across both lineages and out-of-range shift at `2,770–4,924` ops, while EVERY baseline (`LIN_ITER2`, `QUOTIENT_ITER2`, `ADD_RESID_BASE57`, `WRONG_LINEAGE_ADD`, `NONREC_ADD_CM_5X`) scores **`0.000`**, and adversarial mixed traps (`F1 + parity`) yield **`0/32` solves, `0` FP**.

### 3.3 Module C — Cross-Generation Cascading Twin Poisoning & Adaptive Probing (`n=48` ambiguous, `n=24` controls)

| Group | Policy | G1a decoy | G1b decoy | G2 same-dist | **G2 OOD solve** | G2 silent poison | Mean ops | **Oracle queries** |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **AMB** (n=48) | `UNPROBED_RECUR` | 0.6250 | 0.5000 | 0.5000 | **0.2292** | **0.2708** | 416.0 | 0.0 |
| **AMB** (n=48) | `FIXED_12_PROBE` | 0.0000 | 0.0000 | 1.0000 | **1.0000** | 0.0000 | 728.3 | 36.0 |
| **AMB** (n=48) | **`ADAPTIVE_DISAGREE_PROBE`** | **0.0000** | **0.0000** | **1.0000** | **1.0000** | **0.0000** | **664.5** | **2.0** (`0.056×`) |
| **CTL** (n=24) | `UNPROBED_RECUR` | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 0.0000 | 543.2 | 0.0 |
| **CTL** (n=24) | `FIXED_12_PROBE` | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 0.0000 | 721.8 | 36.0 |
| **CTL** (n=24) | **`ADAPTIVE_DISAGREE_PROBE`** | **0.0000** | **0.0000** | **1.0000** | **1.0000** | **0.0000** | **649.8** | **0.0** (`0.000×`) |

Under `UNPROBED_RECUR`, Gen-1 twin acceptance cascades catastrophically into Gen-2: **77.1% total OOD failure** (`11/48` OOD solve), including **27.1% silent poisoning** (`13/24 = 54.2%` of all Gen-2 same-dist passes failed OOD). `ADAPTIVE_DISAGREE_PROBE` eliminates all decoys (`48/48` OOD solve, `0` silent poison) while cutting oracle queries by **94.4%** on ambiguous episodes (`2.0` vs `36.0`) and **100%** on clean controls (`0.0` vs `36.0`).

### 3.4 Module D — Strategic Forgetting Under Hard Capacity $K=6$ (`n=24` seeds × 5 eval tasks = 120 tasks/cell)

| Policy | Capacity | `DISTRACTOR_FLOOD` solve | Flood eval ops | `REGIME_SHIFT` solve | Shift eval ops | Shift triggers (Flood / Shift) |
|---|---:|---:|---:|---:|---:|---:|
| `NO_FORGET` | ∞ (10–11) | 1.0000 (120/120) | 8,032.2 | 1.0000 (120/120) | 16,567.2 | 0.0 / 0.0 |
| `LRU_FORGET` | 6 | **0.4000** (48/120) | 16,899.1 | **1.0000** (120/120) | 9,230.1 | 0.0 / 0.0 |
| `RAND_FORGET` | 6 | 0.7667 (92/120) | 10,658.6 | 0.8500 (102/120) | 11,898.3 | 0.0 / 0.0 |
| `LFU_SPAN_FORGET` | 6 | **1.0000** (120/120) | 5,891.8 | **0.2000** (24/120) | 18,557.9 | 0.0 / 0.0 |
| **`ADAPTIVE_META_FORGET`** | **6** | **1.0000** (120/120) | **5,891.8** (`0.73×` NO_FORGET) | **1.0000** (120/120) | **9,228.0** (`0.56×` NO_FORGET) | **0.0 / 2.0** |

Double dissociation confirmed: `LRU` collapses on `DISTRACTOR_FLOOD` (`0.400`), static `LFU_SPAN` suffers severe stale-pool lock-in on `REGIME_SHIFT` (`0.200`), while `ADAPTIVE_META_FORGET` solves **`1.000`** on both while cutting eval ops by **26.6%** (flood) and **44.3%** (shift) relative to unbounded `NO_FORGET`, with `0` false positives.

---

## 4. Statistical Inference & Independent Replication

### 4.1 Exact Paired Sign Tests (McNemar on Discordant Pairs, Holm-Bonferroni Adjusted)

| Contrast | Families | Wins / Losses (Ties) | Exact $p$ | Holm-adjusted $p$ |
|---|---|---:|---:|---:|
| `C1` `PEEL_ITER2` vs `INV2_ITER2` | `N8, N12, BN7, BN10` | **64 / 0** (0) | `1.084e-19` | `5.421e-19` |
| `C2` `PEEL_ITER2` vs `PEEL_BASE57` | `N8, N12, BN7, BN10` | **64 / 0** (0) | `1.084e-19` | `5.421e-19` |
| `C3` `PEEL_ITER3` vs `PEEL_ITER2` | `N16, BN13` | **32 / 0** (0) | `4.657e-10` | `4.657e-10` |
| `C4` `PEEL_ITER3` vs `NONREC_CM_5X` | `N8, N12, N16, BN7, BN10, BN13` | **96 / 0** (0) | `2.524e-29` | `1.515e-28` |
| `C5` `ADD_RESID_ITER2` vs `LIN_ITER2` | `M1, M2, BM1, BM2` | **64 / 0** (0) | `1.084e-19` | `5.421e-19` |
| `C6` `ADD_RESID_ITER2` vs `NONREC_ADD_CM_5X` | `M1, M2, BM1, BM2` | **64 / 0** (0) | `1.084e-19` | `5.421e-19` |

- **Global Soundness (`H7`):** **`0 / 726`** hidden-wrong false accepts in confirmatory Modules A+B (exact one-sided Clopper-Pearson 95% upper bound **`0.004118 ≤ 0.01`**), `0` FP in Module D, and `0` FP in the replication batch.
- **Independent Replication Batch (16 fresh drand seeds):** Replicated **100% identically** across every boundary and mixed family (`N8`, `N12`, `N16`, `BN7`, `BN10`, `BN13`, `M1`, `M2`, `BM1`, `BM2` all `1.000` vs `0.000` baselines; `0` FP).

---

## 5. Falsification Controls & Exposed Honest Boundaries

### 5.1 Core Falsification (`RESID1_FALSIFICATION.json`)
- **Label shuffle (`N12`, `N16`, `M1`):** `0 / 18` solves, `0` FP (rules out leakage or trivial fitting).
- **Divisor-weight ranking ablation (`N12`, `N16`):** ranked `12/12` at `1,247.8` ops vs unranked pool-order `12/12` at `1,908.3` ops (`34.6%` op savings from weight-first peeling).
- **Pool-order shuffle invariance (`N8`, `N12`, `N16`):** `18 / 18` solved regardless of pool permutation.

### 5.2 Adversarial Boundary-Breaking Probes (`RESID1_BOUNDARY_FALSIFICATION.json`)
We actively attempted to break our own mechanisms and preserve all discovered failure boundaries:
1. **Bursty-Distractor Trap (`[D1, D2, D1, D2, D3, D3]`, `n=12`):** **BROKE `ADAPTIVE_META_FORGET`!** Repeating distractors twice inside the miss window triggered `2.0` false regime-shift decays, dropping `ADAPTIVE_META_FORGET` from `1.000` → **`0.800`** (matching `LRU_FORGET` `0.800`), while static `LFU_SPAN_FORGET` held `1.000`. **Diagnosis:** key recurrence alone cannot distinguish a bursty repeating distractor from a genuine compositional regime shift; requiring *compositional reuse* (a new term actually composing into a higher-order product) is needed.
2. **Observation Noise (`±1` deterministic noise on `N12` and `M1`, `n=12` each):** `PEEL_ITER3` `0/12` (`0` FP) and `ADD_RESID_ITER2` `0/12` (`0` FP). Exact divisibility fails closed cleanly under noise.
3. **Out-of-Grid Coefficients (`3·F1 + (sum·max)²` and `F1 + 3·(sum·max)²`, `n=12` each):** `ADD_RESID_ITER2` `0/12` (`0` FP) on both. Current additive-residual synthesis is strictly bounded to small integer coefficient grid `c ∈ {±1, ±2}` and unit residual scale.

---

## 6. Independent Verification, Tamper Tests & External Reproduction Kit

- **`verify_resid1_offline.py`** (zero CAIN imports, pure Python 3 stdlib, tested under `python3 -I`): independently re-implements base features, AST evaluation, and statistics; replays **`726 / 726`** accepted programs against `visible` and `hidden_eval`; checks all **`3,044`** confirmatory rows; verifies RFC-6962 Merkle root and Ed25519 signature → **`RESID1 VERIFIED`**.
- **Adversarial Tamper Self-Test (`--tamper-test`):** **`6 / 6` caught** (`T1_PREREG_BYTE_FLIP`, `T2_FLIPPED_SOLVED_FLAG`, `T3_UNDERREPORTED_OPS`, `T4_CORRUPTED_HIDDEN_EVAL`, `T5_FORGED_EXT_REPLICATION`, `T6_FORGED_SIGNATURE`).
- **Standalone External Reproduction Kit (`reproduce_resid1/`):** pure Python 3 stdlib, zero CAIN imports, verified under `python3 -I`:
  - Frozen drand seeds: `42.09 s`, `726/726` accepted, `0` FP, `7/7` flags PASS.
  - Independent fresh seed (`--fresh-seed 20261214`): `42.38 s`, `726/726` accepted, `0` FP, `7/7` flags PASS.
- **External replications completed:** **`0`**. Internal verification and local standalone runs do NOT constitute unaffiliated external replication.

---

## 7. Comparison with Previous Generation & Gate Status

| Dimension | `RSI-INV-2` (`0ec063031`) | `RSI-PRIM-29` (`86ae358ac`) | `RSI-PRIM-30` (`2e98c2c8d`) | **`RSI-RESID-1` (this cycle)** |
|---|---|---|---|---|
| Boundary `N8` solve (ops) | `0.000` (`FLAT2`: `385,672`) | `0.000` | — | **`1.000` (`1,022` ops; `377×` cheaper than `FLAT2`)** |
| Depth-12/16 boundary (`N12`, `N16`) | `0.000` | `0.000` | — | **`1.000` (`1,041` / `1,454` ops; 2 lineages)** |
| Mixed unseen residual (`M1`, `M2`) | `0.000` (`LIN_ITER1`) | `0.000` (`G1_LIN`) | — | **`1.000` (`2,770–4,924` ops; `0` FP on traps)** |
| Cascading Gen-2 twin poisoning | Untested | Untested | Gen-1 only (12 probes) | **Confirmed `77.1%` OOD fail; repaired with `2` adaptive queries (`0` on CTL)** |
| Bounded-capacity forgetting ($K=6$) | Untested | Untested | — | **Double dissociation (`1.000`/`1.000`); bursty trap exposed (`0.800`)** |
| External replications | `0` | `0` | `0` | **`0`** |

| Gate | Status | Evidence & Honest Limits |
|---|---|---|
| C. Compositional discovery | **PASS (bounded)** | Gen-3 depth-16/13 residual boundary across 2 lineages (`96/96` vs `0/96` 5× nonrec) |
| D. Composition-preserving selection | **PASS (bounded)** | Disagreement-driven probes (`0` decoys, `94.4%` query cut); coverage-preserving forgetting |
| E. Superior selection / transfer | **PASS (bounded)** | Unseen mixed additive-multiplicative residuals (`96/96` vs `0/96` all baselines) |
| G. Capability per compute | **PASS (bounded)** | `377×` cheaper than `INV-2` `FLAT2` on `N8`; `0.56×–0.73×` eval ops vs `NO_FORGET` |
| I. Third-order RSI | **PARTIAL (bounded)** | Diagnostic meta-forgetting resolves Flood vs Shift (`1.000`/`1.000`), but bursty-distractor trap (`0.800`) proves heuristic shift rule is brittle; not general third-order RSI |
| O. External replication | **FAIL (`0`)** | Standalone kit shipped; `0` unaffiliated third-party runs completed |

---

## 8. Exact Next Research Objective — `RSI-RESID-2`

1. **Compositional-Evidence Shift Detector (Closing the Bursty-Distractor Boundary):** Replace key-recurrence shift triggering with *compositional-reuse shift detection* (triggering prior-regime decay only when newly discovered terms actually compose into higher-order Gen-2 products rather than merely repeating flat keys), tested head-to-head on `DISTRACTOR_FLOOD`, `REGIME_SHIFT`, and the preserved `BURSTY_DISTRACTOR_TRAP` (`[D1, D2, D1, D2, D3, D3]`).
2. **Noise-Tolerant & Arbitrary-Coefficient Residual Synthesis (Closing the `±1` Noise & `c=3` Boundaries):** Replace exact integer divisibility and fixed `{±1, ±2}` grids with GCD/affine-difference quotienting and bounded-L1 residual peeling so `3·F1 + 5·(sum·max)²` and bounded-noise targets become solvable without sacrificing the `0` FP soundness floor.
3. **Cross-Domain Structural Transfer:** Port residual peeling and disagreement-driven probing outside integer list monomials into non-algebraic typed domains (e.g., graph/interval/sequence combinator trees) to test whether residual decomposition generalizes beyond algebraic divisibility.
