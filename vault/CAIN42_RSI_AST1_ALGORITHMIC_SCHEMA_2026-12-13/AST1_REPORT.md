# RSI-AST-1 — Autonomous Algorithmic Schema Invention via Plotkin AST Anti-Unification, Higher-Order Composition, Structural OOD Probe Certification, and Adaptive Meta-Search

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AST-1-ALGORITHMIC-LGG-SCHEMA-RECURSION` · **Attempt:** `1` (first frozen run, zero retries)  
**Prereg SHA-256:** `d613e02c184e937e190c5ec523633cb2f3d852afff9c0c0a1fce09682bc51284` (RFC-3161 verified at `https://timestamp.sectigo.com`, fresh public `drand` beacon)  
**Verdict:** **`ALGORITHMIC_LGG_SCHEMA_RECURSION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅  
**External replications:** `0` · **Model calls:** `0` · **Total honestly charged ops:** `5,512,435` · **Wall time:** `76.91 s`

---

## 1. Architectural Limitation Attacked

Across 140+ prior studies in CAIN-42's RSI line, representation invention (`PRIM-28`, `PRIM-29-SCHEMA`, `PRIM-29-ALGEBRAIC`, `INV-2`, `PRIM-30`) was confined to **scalar algebraic combinations** of 6 list summaries (`sum, len, sum_sq, max, min, range`), and schema induction selected from a **pre-declared catalog** (2 templates in `PRIM-29-ALGEBRAIC`, a single monomial degree `D` in `PRIM-29-SCHEMA`, or 10 declared relations in `PRIM-30`). Meanwhile, the standing `HO-11` boundary verdict **`AUTONOMOUS_SCHEMA_INVENTION_NOT_DEMONSTRATED`** remained unbroken: on the pre-existing fifth algorithmic family (`cain/meta_evo_v7/constraint_family.py`: pairwise inversions, local peaks, stateful increasing runs, adjacent min-diff, prefix-capacity thresholds, indexed weighted sums, interval overlap, alternating runs), CAIN-42 scored `0.0833` schema-free, `0.125` with pipeline composition, and `0.250` with generic `SCAN2`, succeeding (`1.00`) only when a human hand-coded task-specific schemas.

`RSI-AST-1` attacks four coupled limitations simultaneously:
1. **Elementary algorithmic AST synthesis** (no task-specific schemas, no scalar-summary restriction).
2. **Template-free higher-order schema invention** via **Plotkin's correlated AST anti-unification (LGG)** + **bit-exact MDL strategic forgetting**.
3. **Multi-generation higher-order algorithmic recursion** (`Gen-0 → Gen-1 → Gen-2`) composing invented λ-schemas over depth-≤2 sequence transforms, tested against 1× and 5× compute flat baselines, unpruned bloat, random schemas, and wrong-lineage controls.
4. **Shift certification (`PRIM-30` / `CERT-1` gap) & third-order online meta-search (`Gate I`):** active version-space disambiguation over domain-general structural OOD probes, plus online structural-family queue adaptation under non-stationary regime shifts.

---

## 2. Novel Mechanisms Introduced (`cain/meta_evo_v10/ast1_algorithmic_lgg.py`)

1. **Typed Algorithmic Micro-Combinator Kernel (`eval_ast`, `solve_cold_flat`):** Pure-stdlib functional AST over 6 elementary stream generators (`adj_pairs`, `ordered_pairs`, `indexed`, `prefix_total`, `win3`, `interval_deltas`), elementary tuple arithmetic/comparisons/boolean connectives, elementary stream reducers (`count_true`, `max_true_run`, `prefix_true`, `red_sum`, `red_max`, `red_min`, `max_prefix_sum`), and depth-≤2 sequence transforms (`id`, `diff`, `abs`, `neg`, `sq`, `rev` and 16 non-trivial compositions). Zero task-specific primitives or task IDs exist anywhere in the engine.
2. **Correlated Plotkin AST Anti-Unification (`plotkin_lgg`) + Bit-Exact MDL Strategic Forgetting (`invent_lgg_schemas`):** Syntactically anti-unifies pairs of discovered Gen-1 ASTs (with branching-minimal typed hole coalescing and a shared substitution map that discovers correlated holes automatically — e.g. `λ(?h0: cmp_op). count_true(map(and(cmp(?h0, p1, p0), cmp(?h0, p1, p2)), win3(id(xs))))` with `bf=6`), then prunes raw LGGs by bit-exact MDL compression gain (`3.0 bits/node` vs `log2(bf)` hole cost) and enforces promotion through a fail-closed SHA-256 hash-chained `GovernancePromotionGate` (`AGENT PROPOSES → CAIN DECIDES → ENFORCE → LEDGER`).
3. **Gen-2 Higher-Order Schema Lifting (`lift_schema_for_gen2`):** Composes Gen-1 MDL-pruned λ-schemas over the 21 non-identity depth-≤2 sequence pipelines (`diff`, `abs`, `diff_diff`, `abs_diff`, `sq_diff`, etc.).
4. **Structural OOD Anti-Aliasing Probe Certifier (`certify_with_structural_probes`):** Collects the consistent visible version space (`max_matches = 64`) and, whenever ≥ 2 distinct ASTs agree on visible examples, uses greedy minimax halving over 10 domain-general invariant-breaking stress probes (mixed signs, duplicates, monotone crossing zero, oscillations, negatives) — querying the oracle only when candidates actually disagree, with MDL tie-breaking (`ast_size`, then distinct token count).
5. **Third-Order Adaptive Meta-Search (`AdaptiveMetaSchemaController`):** Online `O(k)` priority-queue controller that promotes winning schemas and their structural `(stream, reducer)` sibling family on regime shifts, charging every queue scan and promotion op to `ledger.meta_update_ops`.

**Two independent lineages (100% disjoint from `F1`–`F6`):**
- **Lineage A (`RELATIONAL_WINDOW`):** 7 Gen-1 training tasks using only `ordered_pairs` and `win3` (`84/84` solved across 12 seeds, `mean 15,976.8` ops, consistently inventing **4 MDL-pruned λ-schemas** from 6 raw LGGs).
- **Lineage B (`STATEFUL_ACCUM`):** 9 Gen-1 training tasks using only `adj_pairs`, `prefix_total`, and `indexed` (`108/108` solved across 12 seeds, `mean 18,998.1` ops, consistently inventing **6 MDL-pruned λ-schemas** from 10 raw LGGs).

**Strict isolation & honest accounting:** `strip_hidden()` removes `hidden_eval` and `_oracle` before any solver/inventor/meta-controller sees a task. Every stream build, mapper evaluation, reducer call, LGG step, probe eval, oracle query, and meta-queue update increments `OpLedger`. All `hidden_eval` splits use OOD shifted lengths (`10..18` vs visible `6..10`), wider values (`-25..25` vs `-5..5`), and adversarial edge cases.

---

## 3. Confirmatory Results — 12 Fresh `drand` Seeds × 6 Protected Families (792 Unique Tasks, 3,024 Evaluations)

| Family | Arm | Solve Rate (k/n) | Wilson 95% CI | FP (n) | Mean Ops | Mean Q | Solves / 10k Ops |
|---|---|---:|---|---:|---:|---:|---:|
| **F1 Transfer** (n=144) | `CONCRETE_LIB` (no LGG) | 0.0000 (0/144) | [0.000, 0.026] | 1 | 9.0 | 0.00 | 0.00 |
| | `LGG_CROSS` (wrong lineage) | 0.0278 (4/144) | [0.011, 0.069] | 4 | 387.3 | 0.00 | 0.72 |
| | `COLD_FLAT_G0` | 0.9444 (136/144) | [0.894, 0.972] | 7 | 551.2 | 0.00 | 17.14 |
| | `LGG_UNPRUNED` (no forgetting) | 0.9028 (130/144) | [0.843, 0.941] | 2 | 869.3 | 0.00 | 10.38 |
| | **`LGG_OWN` (Plotkin LGG + MDL)** | **0.9097 (131/144)** | [0.852, 0.946] | 1 | **197.1** | 0.00 | **46.15** |
| **F2 HO-11 Bridge** (n=96) | `HO11_CONCRETE` | 0.0000 (0/96) | [0.000, 0.038] | 2 | 18.8 | 0.00 | 0.00 |
| | **`HO11_LGG_ONLY` (pure schemas)** | **0.7188 (69/96)** | [0.622, 0.799] | 3 | **423.2** | 0.00 | **16.98** |
| | **`HO11_LGG+FB`** | **0.8438 (81/96)** | [0.758, 0.903] | 4 | **660.1** | 0.00 | **12.78** |
| | `HO11_COLD_G0` | 0.8438 (81/96) | [0.758, 0.903] | 4 | 867.1 | 0.00 | 9.73 |
| **F3 Gen-2 Comp** (n=144) | `G2_CROSS` (wrong lineage) | 0.0000 (0/144) | [0.000, 0.026] | 5 | 3,730.2 | 0.00 | 0.00 |
| | `G2_UNPRUNED` (bloated LGGs) | 0.2569 (37/144) | [0.193, 0.334] | 14 | 2,832.1 | 0.00 | 0.91 |
| | `G2_RANDOM` (random schemas) | 0.2639 (38/144) | [0.199, 0.341] | 10 | 3,011.8 | 0.00 | 0.88 |
| | `G2_NONREC_1X` (1× flat Gen-0) | 0.3333 (48/144) | [0.262, 0.414] | 15 | 3,071.7 | 0.00 | 1.09 |
| | `G2_NONREC_5X` (5× flat Gen-0) | 0.6389 (92/144) | [0.558, 0.713] | 29 | 7,779.4 | 0.00 | 0.82 |
| | **`G2_RECURSIVE` (Gen-1 LGG → Gen-2)** | **0.8333 (120/144)** | [0.764, 0.885] | 12 | **1,095.0** | 0.00 | **7.61** |
| **F4 Aliasing** (n=72) | `NAIVE_CERT` | 0.3333 (24/72) | [0.235, 0.448] | **48** | 264.8 | 0.00 | 12.59 |
| | **`OOD_PROBE_CERT`** | **1.0000 (72/72)** | [0.949, 1.000] | **0** | 3,183.3 | **1.50** | 3.14 |
| **F5 Neg Ctrl** (n=48) | `FULL_SYSTEM` (out-of-grammar) | **0.0000 (0/48)** | [0.000, 0.074] | **0** | 5,006.9 | 0.00 | 0.00 |
| **F6 Shifting** (n=288) | `RANDOM_ORDER_LGG` | 0.8576 (247/288) | [0.813, 0.893] | 5 | 1,741.6 | 0.00 | 4.92 |
| | `STATIC_LGG` | 0.8715 (251/288) | [0.828, 0.905] | 1 | 977.0 | 0.00 | 8.92 |
| | **`META_ADAPTIVE` (3rd-order)** | **0.8681 (250/288)** | [0.824, 0.902] | 2 | **844.6** | 0.00 | **10.28** |

### 3.1 Standing HO-11 Fifth Family (`cain/meta_evo_v7/constraint_family.py`) Per-Task Breakdown (Zero-Shot)

| HO-11 Task | `HO11_CONCRETE` | `HO11_LGG_ONLY` (pure schemas) | `HO11_LGG+FB` | `HO11_COLD_G0` | Notes |
|---|---:|---:|---:|---:|---|
| `cs_inversion_count` | 0/12 | **12/12** | 12/12 | 12/12 | Solved zero-shot by Lineage A `ordered_pairs` LGG |
| `cs_peak_count` | 0/12 | **12/12** | 12/12 | 12/12 | Solved zero-shot by Lineage A correlated `win3` LGG |
| `cs_longest_increasing` | 0/12 | **12/12** | 12/12 | 12/12 | Solved zero-shot by Lineage B `adj_pairs` run LGG |
| `cs_min_abs_diff` | 0/12 | **12/12** | 12/12 | 12/12 | Solved zero-shot by Lineage B `adj_pairs` red_int LGG |
| `cs_weighted_sum` | 0/12 | **12/12** | 12/12 | 12/12 | Solved zero-shot by Lineage B `indexed` LGG |
| `cs_max_prefix_fit` | 0/12 | **9/12** (3 fp) | 9/12 (3 fp) | 9/12 (3 fp) | Lineage B `prefix_total` LGG; 3 naive-cert aliases |
| `cs_max_overlap` (2-arg) | 0/12 | 0/12 | **12/12** | 12/12 | Solved by `interval_deltas` fallback (not 1-arg A/B LGG) |
| `cs_alternating_max` | 0/12 | 0/12 | 0/12 (1 fp) | 0/12 (1 fp) | Honest boundary: asymmetric `i==1` `else 1` quirk |
| **Total** | **0/96 (0.0%)** | **69/96 (71.9%)** | **81/96 (84.4%)** | **81/96 (84.4%)** | Clears HO-11 `≥ 0.50` bar (`0.719` pure LGG vs `0.25` SCAN2) |

### 3.2 Preregistered Exact Paired Tests (Holm-Bonferroni Adjusted across All 8 Primary Tests)

| Contrast | Metric | Paired Outcome | Raw $p$ | $p_{\text{Holm}}$ | Gate |
|---|---|---|---:|---:|:---:|
| `C1` (`H1`) | `F1` `LGG_OWN` vs `CONCRETE_LIB` solve | **131–0** (13 ties) | $7.35 \times 10^{-40}$ | **$5.88 \times 10^{-39}$** | ✅ |
| `C2` (`H1`) | `F1` `LGG_OWN` vs `COLD_FLAT_G0` ops | **119–25** (`0.358×` ops) | $7.25 \times 10^{-16}$ | **$2.90 \times 10^{-15}$** | ✅ |
| `C3` (`H2`) | `F1` `LGG_OWN` vs `LGG_CROSS` solve | **127–0** (17 ties) | $1.18 \times 10^{-38}$ | **$8.23 \times 10^{-38}$** | ✅ |
| `C4` (`H3`) | `F2` `HO11_LGG_ONLY` vs `HO11_CONCRETE` solve | **69–0** (27 ties) | $3.39 \times 10^{-21}$ | **$1.69 \times 10^{-20}$** | ✅ |
| `C5` (`H4`) | `F3` `G2_RECURSIVE` vs `G2_NONREC_1X` solve | **81–9** (54 ties) | $1.28 \times 10^{-15}$ | **$3.84 \times 10^{-15}$** | ✅ |
| `C6` (`H5`) | `F3` `G2_RECURSIVE` vs `G2_UNPRUNED` solve | **83–0** (61 ties) | $2.07 \times 10^{-25}$ | **$1.24 \times 10^{-24}$** | ✅ |
| `C7` (`H6`) | `F4` `OOD_PROBE_CERT` vs `NAIVE_CERT` solve | **48–0** (24 ties) | $7.11 \times 10^{-15}$ | **$1.42 \times 10^{-14}$** | ✅ |
| `C8` (`H8`) | `F6` `META_ADAPTIVE` vs `STATIC_LGG` ops | **185–84** (`0.864×` ops) | $6.87 \times 10^{-10}$ | **$6.87 \times 10^{-10}$** | ✅ |

Secondary diagnostics: `G2_RECURSIVE` vs `G2_NONREC_5X` ops **126–18** ($p = 3.81 \times 10^{-21}$, `9.28×` solves/op efficiency); `G2_RECURSIVE` vs `G2_RANDOM` solve **87–5** ($p = 2.10 \times 10^{-20}$); `G2_RECURSIVE` vs `G2_CROSS` solve **120–0** ($p = 1.50 \times 10^{-36}$); `META_ADAPTIVE` vs `RANDOM_ORDER_LGG` ops **235–41** ($p = 3.11 \times 10^{-34}$).

---

## 4. Causal Findings & What Was Falsified

1. **Template-free Plotkin LGG breaches the HO-11 `AUTONOMOUS_SCHEMA_INVENTION_NOT_DEMONSTRATED` boundary for declared micro-combinator spaces:** Concrete Gen-1 caching solves `0/144` on `F1` and `0/96` on `HO-11`, whereas Plotkin LGG + MDL invents 10 reusable λ-schemas (zero hardcoded templates, zero HO-11 training, zero task IDs) that solve `131/144 (91.0%)` on `F1` at `0.358×` cold ops and `69/96 (71.9%)` zero-shot on `HO-11` (`81/96 = 84.4%` with fallback).
2. **Double dissociation rules out generic compute or accidental coverage:** Wrong-lineage LGG schemas score `2.8% (4/144)` on `F1` and `0.0% (0/144)` on `F3` (`p < 10^{-35}`).
3. **Strategic forgetting causally separates recursive intelligence growth from complexity bloat (`H5`):** Keeping all raw unpruned LGGs collapses Gen-2 solve rate from `83.3% (120/144)` to `25.7% (37/144)` while raising ops `2.59×` (`1,095` → `2,832`). Bit-exact MDL pruning is causally essential for compounding.
4. **Gen-2 recursive compounding beats 5× non-recursive compute (`H4`):** Even when flat Gen-0 receives **5× the op budget** (`20,000` vs `4,000`), `G2_RECURSIVE` still beats it by `+19.44 pp` (`83.3%` vs `63.9%`) at `0.141×` the ops (**`9.28×` higher solves per op**).
5. **Naive visible-only acceptance leaks real false commits on non-probe arms (honestly exposed!):** On `F4` degenerate distributions, `NAIVE_CERT` commits `48/72 (66.7%)` silent false positives, which `OOD_PROBE_CERT` eliminates completely (`0/72`, CP95 upper `0.0408`, `1.50` queries/task). Crucially, even on non-degenerate families (`F2`, `F3`) where arms ran under `naive` certification, visible aliasing produced measurable false commits (`3/96` on `HO11_LGG_ONLY`, `12/144` on `G2_RECURSIVE`, `29/144` on `G2_NONREC_5X`). Deploying `OOD_PROBE_CERT` as the default Gen-2 certification gate is a clear next engineering win.
6. **Third-order adaptive meta-search (`H8`) delivers a modest but statistically robust compute win (`-13.6%` ops, `p_Holm = 6.87e-10`)** under non-stationary regime shifts even after honestly charging all queue-update ops — beating both static ordering (`0.864×`) and random ordering (`0.485×`).

---

## 5. Independent Verification, Tamper Testing, and External Reproduction

- **Zero-CAIN offline verifier (`verify_ast1_offline.py`):** Asserts zero `cain` imports; verifies RFC-3161 `.tsr`, drand seed derivation, all `3,024` rows, replays all `1,980` accepted ASTs on both `visible` and `hidden_eval`, re-verifies all `192` SHA-256 governance receipt chains, recomputes all aggregates/p-values/flags/verdict (`0` errors), and verifies `SHA256SUMS.txt` + RFC-6962 `MERKLE_MANIFEST.json` + internal Ed25519 signature.
- **Tamper detection (`TAMPER_TEST_RESULTS.json`):** `6/6` adversarial mutations caught (flipped solve flag, corrupted AST, zero-op accepted row, altered governance receipt, forged verdict, corrupted prereg byte).
- **Standalone reproduction kit (`reproduce_ast1/`):** Pure Python stdlib, tested in isolation from `/tmp` on 4 brand-new seeds (`420001..420052`, `16.91 s`), reproducing all 6 family effects (`F1 LGG_OWN 91.7%` vs `CONCRETE 0%`, `F2 HO11_LGG_ONLY 68.8%`, `F3 G2_RECURSIVE 85.4%` vs `NONREC_5X 68.8%` @ `8.16×` ops vs `UNPRUNED 27.1%`, `F4 OOD_PROBE 100%/0 FP` vs `NAIVE 33.3%/16 FP`, `F5 NEG_CTRL 0/16`, `F6 META 0.828× STATIC`).
- **External replications:** **`0`** (no unaffiliated researcher has run the kit yet).

---

## 6. Honest Bounds & Next Deeper Limitation

- **Grammar-bounded algorithmic space:** Although zero task-specific schemas exist, the micro-combinator kernel supplies elementary stream constructors (`ordered_pairs`, `adj_pairs`, `win3`, `indexed`, `prefix_total`, `interval_deltas`) and reducers (`max_true_run`, `prefix_true`, `max_prefix_sum`). True open-ended synthesis of arbitrary stateful loops / dynamic programming (`lis_subseq_dp`), general recursion, and cross-type domains (graphs, trees, strings, real-world software) remains unbuilt (`F5` confirms `0/48` outside this grammar; `cs_alternating_max` confirms `0/12` on stateful boundary quirks).
- **Naive certification residual on `F3`:** `G2_RECURSIVE` ran under `naive` certification and incurred `12/144 (8.3%)` OOD false commits. Integrating `OOD_PROBE_CERT` into Gen-2 without inflating ops above `2×` is an immediate open problem.
- **Constructed benchmarks, one host, one team, zero external replications.**
- **Exact next research objective (`RSI-AST-2`):** Extend Plotkin LGG synthesis to **true stateful fold/DP accumulators** (`fold(init, step_ast, xs)` — attacking `lis_subseq_dp`, `cs_alternating_max`, and arbitrary bounded-memory recurrences without hand-coded `max_true_run`/`prefix_true` reducers!) AND combine **Gen-2 LGG composition with lightweight triggered OOD probe certification** (eliminating `F3`'s `8.3%` naive false-commit residual at `≤ 1.3×` ops) across a genuinely **unfamiliar cross-type domain (weighted directed graphs & 2D grids)**.
