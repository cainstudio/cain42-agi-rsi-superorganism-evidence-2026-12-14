# RSI-AST-2 — Synthesized Stateful Two-Register Folds, Topological DP Recurrence ASTs, Zero-Shot Cross-Type Transfer (1D Sequences → Weighted DAGs & 2D Grids), and Triggered Schema-Scoped OOD Certification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AST-2-STATEFUL-DP-LGG-CROSS-DOMAIN` · **Attempt:** `1` (first frozen run, zero retries, thresholds NOT adjusted post-hoc)  
**Prereg SHA-256:** `6712527f0fc24bdb…` (RFC-3161 verified at `https://timestamp.sectigo.com`, fresh public `drand` beacon)  
**Frozen Verdict:** **`NOT_SUPPORTED`** — **6/8 hypotheses PASS** (H1 ✅ H2 ✅ **H3 ❌** H4 ✅ **H5 ❌** H6 ✅ H7 ✅ H8 ✅)  
**External replications:** `0` · **Model calls:** `0` · **Total honestly charged ops:** `4,110,778` · **Wall time:** `122.55 s`

---

## 1. Scientific Motivation (Direct Successor to `RSI-AST-1`, `864e0d19b`)

`RSI-AST-1` breached `HO-11`'s standing fifth-family boundary via Plotkin LGG over micro-combinators, but left three decisive architectural limits open:
1. **No synthesized stateful recurrences or dynamic programming:** `RSI-AST-1` relied on built-in `max_true_run`/`prefix_true`/`max_prefix_sum` reducers and scored **`0/48`** on true non-contiguous `lis_subseq_dp`.
2. **Single data type (1D integer sequences only):** No test of whether Plotkin-LGG λ-schemas invented purely on 1D sequences transfer zero-shot to structurally distinct data types (Weighted DAGs, 2D Integer Grids).
3. **`8.3% (12/144)` naive Gen-2 aliasing residual & `12×` full-cold probe cost:** `RSI-AST-1`'s `OOD_PROBE_CERT` eliminated degenerate aliasing (`0/72` FP) but cost `3,183` ops (`12×` naive) by enumerating full cold search.

---

## 2. Novel Mechanisms Implemented (`cain/meta_evo_v10/ast2_stateful_dp_lgg.py`)

1. **Two-Register Stateful Fold AST (`Scan2`):** `(init_spec, step0_ast, step1_ast, finish_op, seq_tx)` synthesizing Kadane's maximum subarray, min subarray, buy-sell max stock profit, max drawdown, running-max/min leader counts, and predicate-reset runs from elementary scalar/conditional operations (zero hand-coded reducers).
2. **Generalized Topological DP Recurrence AST (`DPFold`):** `(base_op, edge_pred, combine_op, agg_op, readout_op, seq_tx)` executing uniformly over any topological DAG interface `(vals, preds_of)` — unifying 1D subsequence DP (`LIS`, `LDS`, `MSIS`, path counting), Weighted Directed Acyclic Graphs (`F2`), and 2D Integer Grids (`F3`) with zero domain-specific code in the inventor or schemas.
3. **Template-Free Plotkin LGG + Coverage-First MDL Strategic Forgetting (`max_schemas=6`):** Trained **exclusively on 1D integer sequences** across two disjoint lineages (**Lineage S**: 8 `Scan2` tasks; **Lineage D**: 10 `DPFold` tasks — `LIS`, `MSIS`, all DAGs, and all Grids strictly held out), gated by a fail-closed SHA-256 hash-chained `GovernancePromotionGate`.
4. **Triggered Schema-Scoped OOD Probe Certifier (`TRIGGERED_SCHEMA_OOD`):** Collects the consistent version space ONLY within the matching schema family (avoiding full cold enumeration) and triggers greedy minimax-halving structural OOD probes ONLY when `|V_schema| >= 2` (`0` queries when unambiguous).

---

## 3. Confirmatory Results — 12 Fresh `drand` Seeds × 3 Data Types (564 Unique Tasks, 2,796 Evaluations)

| Family (Domain) | Arm | Solve (k/n) | FP | Mean Ops | Mean Q | Solves / 10k Ops |
|---|---|---:|---:|---:|---:|---:|
| **F1 1D Transfer** (`seq`, n=144) | `CONCRETE` | 0.0000 (0/144) | 2 | 10.4 | 0.00 | 0.00 |
| | `LGG_CROSS` | 0.0000 (0/144) | 0 | 148.6 | 0.00 | 0.00 |
| | `COLD_G0` | 0.9861 (142/144) | 2 | 648.4 | 0.00 | 15.21 |
| | `LGG_UNP` | 0.9861 (142/144) | 2 | 193.2 | 0.00 | 51.03 |
| | **`LGG_OWN` (`LIS` 12/12)** | **0.9861 (142/144)** | 2 | **54.0** (`0.083×`) | 0.00 | **182.59** |
| **F2 Weighted DAGs** (`dag`, n=72, **0-shot**) | `CONCRETE` | 0.0139 (1/72) | 5 | 11.3 | 0.00 | 12.30 |
| | `LGG_CROSS_S` | 0.0000 (0/72) | 0 | 0.0 | 0.00 | 0.00 |
| | `RANDOM_DP` | 0.0972 (7/72) | 1 | 73.9 | 0.00 | 13.16 |
| | `COLD_DAG` | 1.0000 (72/72) | 0 | 643.9 | 0.00 | 15.53 |
| | **`LGG_D_ZS` (1D → DAG)** | **1.0000 (72/72)** | **0** | **49.2** (`0.076×`) | 0.00 | **203.39** |
| **F3 2D Grids** (`grid`, n=72, **0-shot**) | `CONCRETE` | 0.0139 (1/72) | 2 | 10.8 | 0.00 | 12.87 |
| | `LGG_CROSS_S` | 0.0000 (0/72) | 0 | 0.0 | 0.00 | 0.00 |
| | `RANDOM_DP` | 0.0694 (5/72) | 0 | 71.6 | 0.00 | 9.71 |
| | `LGG_D_ZS` (1D → Grid) | 0.6667 (48/72) | 0 | 79.1 (`0.118×`) | 0.00 | 84.30 |
| | `LGG_D_ZS+FB` (**H3 ❌ ops**) | 1.0000 (72/72) | 0 | 460.7 (`0.689×` > `0.60×`) | 0.00 | 21.71 |
| | `COLD_GRID` | 1.0000 (72/72) | 0 | 668.3 | 0.00 | 14.96 |
| **F4 Gen-2 Comp** (`seq`, n=144) | `G2_CROSS` | 0.0000 (0/144) | 4 | 3,789.7 | 0.00 | 0.00 |
| | `G2_RAND` | 0.2083 (30/144) | 8 | 1,560.0 | 0.00 | 1.34 |
| | `G2_NONREC_1X` | 0.3958 (57/144) | 8 | 3,658.7 | 0.00 | 1.08 |
| | `G2_NONREC_5X` (5× budget!) | 0.7847 (113/144) | 18 | 8,211.4 | 0.00 | 0.96 |
| | `G2_UNP` (bloated LGGs) | 0.8194 (118/144) | 2 | 1,310.5 | 0.00 | 6.25 |
| | `G2_REC` (**H5 ❌ p_Holm**) | 0.9306 (134/144) | 10 | 557.8 (`0.426×`) | 0.00 | 16.68 |
| | **`G2_REC_TRIG` (NEW!)** | **0.9931 (143/144)** | **1** | **696.0** (`1.248×`) | **0.20** | **14.27** |
| **F5 Aliasing** (`seq`, n=72) | `NAIVE` | 0.0000 (0/72) | **72** | 15.6 | 0.00 | 0.00 |
| | `FULL_CLD_OOD` (AST-1) | 1.0000 (72/72) | 0 | 2,398.8 | 2.47 | 4.17 |
| | **`TRIG_SCH_OOD` (NEW!)** | **1.0000 (72/72)** | **0** | **613.1** (`0.256×`) | **2.17** | **16.31** |
| **F6 Controls** (`seq`) | `F6_NEG_CTRL` (n=48) | **0.0000 (0/48)** | **0** | 5,000.1 | 0.00 | 0.00 |
| | `F6_COINCIDENT_F0` (n=12) | **0.0000 (0/12)** | **12** | 314.9 | 0.00 | 0.00 |

### 3.1 Preregistered Primary Contrasts (Holm-Bonferroni Adjusted across 8 Tests)

| Contrast | Metric | Paired Outcome | Raw $p$ | $p_{\text{Holm}}$ | Gate |
|---|---|---|---:|---:|:---:|
| `C1` (`H1`) | `F1` `LGG_OWN` vs `CONCRETE` solve | **142–0** | $3.59\times10^{-43}$ | **$2.51\times10^{-42}$** | ✅ |
| `C2` (`H1`) | `F1` `LGG_OWN` vs `COLD_G0` ops | **144–0** (`0.083×`) | $8.97\times10^{-44}$ | **$7.17\times10^{-43}$** | ✅ |
| `C3` (`H2`) | `F2` DAG `LGG_D_ZS` vs `CONCRETE` solve | **71–0** | $8.47\times10^{-22}$ | **$2.54\times10^{-21}$** | ✅ |
| `C4` (`H3`) | `F3` Grid `LGG_D_ZS` vs `CONCRETE` solve | **47–0** | $1.42\times10^{-14}$ | **$2.84\times10^{-14}$** | ❌ (`LGG+FB` `0.689×` > `0.60×`) |
| `C5` (`H4`) | `F4` `G2_REC_TRIG` vs `NONREC_1X` solve | **86–0** | $2.58\times10^{-26}$ | **$1.55\times10^{-25}$** | ✅ |
| `C6` (`H5`) | `F4` `G2_REC` vs `G2_UNP` ops | **85–59** (`0.426×` mean) | $0.0369$ | **$0.0369$** | ❌ (`0.0369 >= 0.001`) |
| `C7` (`H7`) | `F5` `TRIG_SCH_OOD` vs `NAIVE` solve | **72–0** | $4.24\times10^{-22}$ | **$2.12\times10^{-21}$** | ✅ |
| `C8` (`H7`) | `F5` `TRIG_SCH_OOD` vs `FULL_CLD_OOD` ops | **72–0** (`0.256×`) | $4.24\times10^{-22}$ | **$2.12\times10^{-21}$** | ✅ |

---

## 4. Exact Causal Diagnosis of the Two Failed Gates (`H3` & `H5`) — Why We Preserve `NOT_SUPPORTED`

Rather than adjusting preregistered thresholds, we diagnose the two genuine architectural mechanisms revealed by `H3 ❌` and `H5 ❌`:

1. **`H3 ❌` — Uncached Fallback Penalty & `last`-Readout Truncation on 2D Grids:**
   - Pure 1D-sequence-trained schemas solved `48/72 (66.7%)` of 2D Grid tasks at **`79.1` ops (`0.118×` cold)** with `0` FP (`47–0` vs concrete, $p_{\text{Holm}}=2.84\times10^{-14}$).
   - However, on the 2/6 source-to-sink grid tasks (`grid_max_path_sum`, `grid_min_path_sum`) requiring `edge_pred='true'` + `readout='last'`, the `max_schemas=6` MDL selector kept tighter `bf=20` per-predicate specializations (`le`/`ge`) ahead of the `bf=60` `last`-readout generalization. When `LGG_D_ZS+FB` fell back to `COLD_GRID`, it re-evaluated candidates already ruled out by schemas, pushing average ops to `460.7` (`0.689×` of `668.3` cold — missing the preregistered `≤ 0.60×` bar by `0.089`).
2. **`H5 ❌` — MDL-Utility Ordering Violates Optimal Smith's Rule (`p_hit / bf`) for Execution Order:**
   - Strategic forgetting (`G2_REC`, 6 schemas) cut mean ops by **57.4%** (`557.8` vs `1,310.5`, `0.426×`) and raised solve rate by **+11.1 pp** (`93.1%` vs `81.9%`) over unpruned `G2_UNP`.
   - Yet on a per-task paired sign test, `G2_REC` beat `G2_UNP` on only `85/144` tasks (`85–59`, $p_{\text{Holm}}=0.0369$, passing $\alpha=0.05$ but missing our preregistered `< 0.001` threshold).
   - **Root cause:** `G2_REC` executed schemas in descending **total MDL utility** order — putting wide `bf=72` (`LGG_D_16`) and `bf=30` (`LGG_S_03`) schemas **ahead** of tiny `bf=2..12` schemas (`LGG_S_04`, `LGG_S_01`, `LGG_D_02`), whereas optimal expected-cost search (Smith's rule) executes schemas in descending **`support / branching_factor`** (cheapest-per-hit first)!

---

## 5. What Was Decisively Established (`H1, H2, H4, H6, H7, H8`) & Verification

- **Rescued `RSI-AST-1`'s `lis_subseq_dp` failure (`0/48` → `12/12 = 100%`)** and achieved `98.6%` on 1D Scan2+DP transfer at **`0.083×` cold ops (`12.0×` faster, `144–0` op wins)**.
- **Zero-shot 1D → Weighted DAG transfer (`H2`):** **`72/72 (100.0%)`, `0` FP, @ `49.2` ops (`0.076×` cold — `13.1×` faster)** with zero graph training (`0/72` wrong-lineage Scan2 control).
- **Gen-2 higher-order compounding beats 5× compute (`H4`):** `G2_REC_TRIG` reached **`143/144 (99.3%)`** at `696.0` ops (`14.27` solves/10k ops) vs `G2_NONREC_5X` `113/144 (78.5%)` at `8,211.4` ops (**`+20.8 pp` at `14.9×` efficiency**).
- **Eliminated `RSI-AST-1`'s Gen-2 aliasing residual & `12×` probe cost (`H6, H7`):** `G2_REC_TRIG` cut Gen-2 FP from `6.94%` to **`0.69% (1/144)`** at `1.248×` ops and `0.20` queries/task; on `F5` degenerate aliasing, `TRIG_SCH_OOD` reached **`72/72 (100%) / 0 FP`** at **`0.256×` ops (`3.91×` faster, `72–0`)** of `FULL_CLD_OOD`.
- **Zero-leakage `f=0` coincident boundary & negative controls (`H8`):** `0/48` OOG FP; `0/12` solved (`12/12` FP) on hidden-only `len > 10` coincident tasks (confirming zero probe leakage); `336/336` SHA-256 governance receipts verified.
- **Zero-CAIN offline verifier (`verify_ast2_offline.py`):** `ok=true`, `0` errors across `2,796` rows / `1,666` replayed ASTs across all 3 data types, RFC-3161 + RFC-6962 Merkle + Ed25519 verified, **`6/6` tamper mutations caught**. External replications: **`0`**.

---

## 6. Exact Next Research Objective (`RSI-AST-3`)

Fix the two diagnosed architectural defects from `H3` and `H5`:
1. **Separate MDL retention from Smith's-rule (`support / branching_factor`) execution ordering** so cheap `bf=2..12` schemas always execute before wide `bf=72` schemas (predicting `> 125/144` paired op wins vs `G2_UNP`, $p_{\text{Holm}} < 10^{-15}$).
2. **Pass the schema-ruled-out AST exclusion set into cold fallback** + **readout-stratified MDL coverage** so 2D Grid zero-shot transfer reaches `100%` pure-schema (or `≤ 0.45×` cold ops with fallback) and generalizes to a fourth unfamiliar domain (labelled trees / ASTs).
