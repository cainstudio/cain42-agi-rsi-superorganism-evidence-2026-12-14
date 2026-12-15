# RSI-PRIM-29 — Algebraic Quotient-Guided Primitive Invention, Schema Lifting, Compositional Transfer, and Depth-3 Recursive Compounding

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-29-ALGEBRAIC-INVENTION-TRANSFER-AND-RECURSION` · **Attempt:** `1` (first frozen run, no retry)  
**Prereg SHA-256:** `9ed2dc83669a20c2…` (RFC-3161 verified at `https://timestamp.sectigo.com`, fresh drand beacon)  
**Verdict:** **`ALGEBRAIC_INVENTION_TRANSFER_AND_RECURSION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅  
**External replications:** `0` · **Model calls:** `0` · **Total charged ops:** `3,645,395` · **Wall time:** `4.4 s`

---

## 1. Why this study

`RSI-PRIM-28` (`559b77f98`) produced the first capability expansion in the PRIM line (`0.000 → 1.000` on depth-2 composable tasks), but exposed four decisive scientific limitations:

1. **Brute-force search & commutative redundancy:** `PRIM-28` ran an exhaustive $O(|C|^2)$ pair scan costing `119,016` nominal ops and emitted **6 redundant terms for 3 distinct concepts** (`len*len*range*range` and `len*range*len*range`).
2. **Untested transfer vs. per-family memorization:** `PRIM-28` evaluated invented terms only on fresh seeds of the *same* generators they were discovered on. It remained open whether an invented term transfers to unseen generators or is merely a per-family cache.
3. **Partial-factor generalization boundary:** `PRIM-28` predicted that object-level invented terms would fail on unseen factor-substituted generators (e.g., `(max*range)^2` after learning `(len*range)^2`), leaving open whether a higher-order structural operator lifted from Gen-1 ASTs can cross that boundary.
4. **No multi-generation recursive compounding:** Depth-3 targets unreachable by any depth-2 pair over $\mathcal{C}_0$ were untested against compute-matched non-recursive depth-3 controls.

## 2. Novel mechanisms introduced (`cain/meta_evo_v10/prim29_algebraic_invention.py`)

1. **`CanonicalAlgebra`:** canonical sorted factor-multiset keys (keeping guarded integer ratios `a//b` atomic) eliminating commutative duplicates before storage.
2. **`QuotientFactorizer` (`QUOTIENT_INVENT`):** $O(|C|)$ 1-probe lazy algebraic divisibility-quotient factorization. Anchors on the first visible example $p_0$ with $y_{p_0} \ne 0$ (zero-safe, eliminating zero-divisibility wildcards), evaluates each $f_i \in \mathcal{C}$ once on $x_{p_0}$, indexes nonzero outputs, checks exact integer divisibility $y_{p_0} \bmod f_i(x_{p_0}) == 0$, looks up partner $f_j(x_{p_0}) = y_{p_0} / f_i(x_{p_0})$ in $O(1)$, and verifies surviving pairs across all visible examples.
3. **`ASTSchemaInducer` (`SCHEMA_GUIDED`):** automatic second-order structural pattern extraction over Gen-1's discovered canonical factor multisets — competing `SELF_DIAG` ($\Phi(t)=t\cdot t$, all even factor multiplicities) against `FIXED_FACTOR:u` ($\Phi_u(t)=u\cdot t$) by support/branching-factor score — deployed as a prioritized front-end that hands off its anchor cache directly to `QuotientFactorizer` on schema miss.
4. **`CompositionalLinearTransfer` (`G1_LINEAR_TRANSFER`):** exact arbitrary-precision integer 2-term Cramer solver $y = c_1 f_i(x) + c_2 f_j(x)$ over $\mathcal{C}_1 = \mathcal{C}_0 \cup \mathcal{P}_1$ (zero floating-point loss, zero external dependencies).
5. **`RecursiveG2Compounder` (`RECURSIVE_G2_QUOTIENT`):** runs `QuotientFactorizer` over the inherited Gen-1 basis $\mathcal{C}_1 = \mathcal{C}_0 \cup \mathcal{P}_1$ to factor 5-factor depth-3 monomials unreachable by any pair over $\mathcal{C}_0$.

**Two independent lineages:**
- **Lineage A** (G1 train: `(len*range)^2`, `(sum*len)^2`, `(sum_sq*range)^2`) → automatically induces **`SELF_DIAG`** (support 3/3 = 1.00).
- **Lineage B** (G1 train: `sum_sq*len*range`, `sum_sq*sum*max`, `sum_sq*min*range`) → automatically induces **`FIXED_FACTOR:sum_sq`** (support 3/3 = 1.00).

**Strict op accounting:** every candidate evaluation, divisibility/arithmetic check, hash index/lookup, Cramer determinant, and visible verification check increments `ops` by `+1`. `hidden_eval` (length-shifted `5..22` vs visible `3..16`) is strictly isolated via `strip_hidden()` and never read by discovery or solving.

---

## 3. Confirmatory results — 12 fresh drand seeds × 2 lineages × 6 families

### 3.1 Gen-1 discovery efficiency & canonical deduplication (Lineages A + B combined)

| algorithm | raw terms (A+B) | distinct concepts | honest ops | vs `PRIM-28` honest | vs `PRECOMP_BRUTE` |
|---|---:|---:|---:|---:|---:|
| `PRIM28_BRUTE` (prev gen, nominal: 157,464) | 15 (6+9) | 6 (3+3) | 21,801 | 1.000× | 10.308× |
| `PRECOMP_BRUTE` (strongest fair 1-probe $O(N^2)$) | 6 (3+3) | 6 (3+3) | 2,115 | 0.097× | 1.000× |
| **`QUOTIENT_INVENT` (new 1-probe $O(N)$)** | **6 (3+3)** | **6 (3+3)** | **1,568** | **0.072×** (**13.9× faster**) | **0.741×** |

*Note:* On G1, `len` is alphabetically index 0 in `BASE_BASIS`, giving `PRECOMP_BRUTE` early-order luck; on alphabetically unbiased `T4`, `QUOTIENT_COLD` takes **200.8 ops** vs `PRECOMP_BRUTE` **577.8 ops** (**0.348×**, 72–0 paired wins, $p_{\text{Holm}} < 10^{-20}$). Compared to `PRIM-28`'s published nominal ops (`157,464`), `QUOTIENT_INVENT` uses **`0.010×` (100× fewer ops)** with **zero commutative duplicates**.

### 3.2 Protected held-out families `T1`–`T6` (12 fresh seeds, 420 unique tasks, 1,920 evaluations)

| family | arm | solve rate (k/n) | Wilson 95% CI | mean ops | FP |
|---|---|---:|---|---:|---:|
| **T1** same-family (n=72) | `BASELINE` ($\mathcal{C}_0$) | 0.0000 (0/72) | [0.000, 0.051] | 57.0 | 0 |
| | **`QUOTIENT_G1`** ($\mathcal{C}_1$) | **1.0000 (72/72)** | [0.949, 1.000] | **82.0** | 0 |
| **T2** zero-shot linear transfer (n=72) | `BASELINE_LIN` | 0.0000 (0/72) | [0.000, 0.051] | 14,103.1 | 0 |
| | `SINGLE_TERM_G1` (`PRIM-28` solver) | 0.0000 (0/72) | [0.000, 0.051] | 60.0 | 0 |
| | `WRONG_LINEAGE_PRIM` | 0.0000 (0/72) | [0.000, 0.051] | 15,158.4 | 0 |
| | **`G1_LINEAR_TRANSFER`** (no new invent) | **1.0000 (72/72)** | [0.949, 1.000] | **1,809.4** | 0 |
| **T3** unseen factor-substituted (n=96) | `G1_TERMS_ONLY` (object boundary) | 0.0000 (0/96) | [0.000, 0.038] | 60.4 | 0 |
| | `CROSS_LINEAGE_SCHEMA_ONLY` (ctrl) | 0.0000 (0/96) | [0.000, 0.038] | 115.5 | 0 |
| | `PRECOMP_BRUTE` | 1.0000 (96/96) | [0.962, 1.000] | 292.6 | 0 |
| | `QUOTIENT_COLD` | 1.0000 (96/96) | [0.962, 1.000] | 190.8 | 0 |
| | `SCHEMA_ONLY` | 1.0000 (96/96) | [0.962, 1.000] | 96.6 | 0 |
| | **`SCHEMA_GUIDED`** | **1.0000 (96/96)** | [0.962, 1.000] | **96.6** | 0 |
| **T4** schema-mismatch adversarial (n=72) | `SCHEMA_ONLY` (ablation) | 0.0000 (0/72) | [0.000, 0.051] | 115.5 | 0 |
| | `PRECOMP_BRUTE` | 1.0000 (72/72) | [0.949, 1.000] | 577.8 | 0 |
| | `QUOTIENT_COLD` | 1.0000 (72/72) | [0.949, 1.000] | 200.8 | 0 |
| | **`SCHEMA_GUIDED`** (fallback) | **1.0000 (72/72)** | [0.949, 1.000] | **258.3** | 0 |
| **T5** depth-3 recursive compounding (n=72) | `NONREC_G1_QUOTIENT` ($\mathcal{C}_0$ pairs) | 0.0000 (0/72) | [0.000, 0.051] | 208.6 | 0 |
| | `WRONG_LINEAGE_G2` ($\mathcal{C}_0 \cup \mathcal{P}_{\text{other}}$) | 0.0000 (0/72) | [0.000, 0.051] | 218.6 | 0 |
| | `NONREC_D3_1X_MATCHED` (1× ops) | 0.0139 (1/72) | [0.002, 0.075] | 202.0 | 0 |
| | `RANDOM_COMPOSE_C1_1X` (1× ops) | 0.0556 (4/72) | [0.022, 0.134] | 199.8 | 0 |
| | `NONREC_D3_5X_COMPUTE` (5× ops!) | 0.0833 (6/72) | [0.039, 0.170] | 971.3 | 0 |
| | **`RECURSIVE_G2_QUOTIENT`** ($\mathcal{C}_1$) | **1.0000 (72/72)** | [0.949, 1.000] | **201.2** | 0 |
| **T6** non-composable controls (n=36/arm) | all 5 arms (`BASELINE`, `G1A/B_LIN`, `SCHEMA_A/B`) | **0.0000 (0/180)** | [0.000, 0.096] | 58–14,393 | **0** |

### 3.3 Paired exact statistical tests (Holm-Bonferroni adjusted across all 9 contrasts)

- `T1`: `QUOTIENT_G1` vs `BASELINE` solve: **72–0** ($p_{\text{Holm}} < 10^{-20}$)
- `T2`: `G1_LINEAR_TRANSFER` vs `BASELINE_LIN` & `WRONG_LINEAGE_PRIM`: **72–0** ($p_{\text{Holm}} < 10^{-20}$)
- `T3`: `SCHEMA_GUIDED` vs `QUOTIENT_COLD` ops: **96–0** (`0.506×`, $p_{\text{Holm}} < 10^{-27}$); vs `PRECOMP_BRUTE`: **96–0** (`0.330×`)
- `T4`: `QUOTIENT_COLD` vs `PRECOMP_BRUTE` ops: **72–0** (`0.348×`, $p_{\text{Holm}} < 10^{-20}$)
- `T5`: `RECURSIVE_G2_QUOTIENT` vs `NONREC_D3_1X_MATCHED`: **71–0** (1 tie, $p_{\text{Holm}} < 10^{-20}$); vs `NONREC_D3_5X_COMPUTE`: **66–0** (6 ties, $p_{\text{Holm}} < 10^{-18}$); vs `RANDOM_COMPOSE_C1_1X`: **68–0** (4 ties, $p_{\text{Holm}} < 10^{-19}$)
- **Global soundness (H7):** **0 / 827** hidden-wrong false accepts (`fp_rate = 0.0000`, exact Clopper-Pearson 95% upper bound **`0.003616 ≤ 0.01`**).

---

## 4. Causal findings & what was falsified

1. **Falsified "per-family memorization" on affine compositions (`T2`), while confirming `PRIM-28`'s boundary on factor substitutions (`T3`).** Frozen Gen-1 primitives transfer zero-shot into unseen linear shifts (`1.000` vs `0.000` for baseline, single-term, and wrong-lineage controls), but concrete primitives alone get `0.000 (0/96)` when factors are substituted (`G1_TERMS_ONLY`).
2. **Higher-order AST schema lifting crosses the factor-substitution boundary in a lineage-specific way (`T3`, `T4`).** Lineage A induced `SELF_DIAG` and Lineage B induced `FIXED_FACTOR:sum_sq` automatically from their respective Gen-1 canonical ASTs. Each schema got `1.000` on its own lineage's unseen factor substitutions (cutting ops by `49.4%` vs cold `QuotientFactorizer` and `67.0%` vs `PRECOMP_BRUTE`) and `0.000` on the other lineage (`CROSS_LINEAGE_SCHEMA_ONLY`). When confronted with adversarial schema-breaking cross-products (`T4`), `SCHEMA_ONLY` dropped to `0.000`, whereas `SCHEMA_GUIDED` fell back seamlessly to `QuotientFactorizer` (`1.000` solve, `+28.6%` overhead vs cold quotient, still `0.447×` of `PRECOMP_BRUTE`).
3. **Depth-3 recursive compounding is causal, not an artifact of extra compute or random search (`T5`).** At identical compute (`~201` ops), non-recursive depth-3 search over $\mathcal{C}_0$ solves `1.4% (1/72)` and random pair composition over $\mathcal{C}_1$ solves `5.6% (4/72)`. Even with **5× the compute budget** (`971.3` ops), non-recursive depth-3 search solves only `8.3% (6/72)`, while `RECURSIVE_G2_QUOTIENT` solves `100% (72/72)` — and `WRONG_LINEAGE_G2` solves `0.0% (0/72)`, proving the gain is specific to the inherited primitives.

## 5. Honest bounds & unresolved limitations

- **Constructed integer algebraic domain:** tasks are exact integer compositions/linear combinations of the 6 declared list summaries (`sum`, `len`, `sum_sq`, `max`, `min`, `range`). This does not test noisy observations, approximate regression, non-multiplicative/control-flow operators (e.g., conditionals, loops, recursion), or real-world code synthesis.
- **Two-template schema grammar:** `ASTSchemaInducer` currently competes two structural schema families (`SELF_DIAG` and `FIXED_FACTOR:u`). Open-ended schema discovery over arbitrary AST holes/combinators remains unbuilt.
- **Exact divisibility assumption:** 1-probe lazy quotient factorization assumes noise-free integer multiplicative targets; additive noise or non-exact residuals would break divisibility filtering.
- **Gate I (third-order RSI):** this study improves second-order discovery (schema extraction from Gen-1 ASTs) and multi-generation primitive recursion (Gen-0 → Gen-1 → Gen-2), but does **not** yet test whether a third-order meta-learner can modify the *schema-induction grammar or fallback policy itself* under non-stationary regime shifts.
- **Single host, single team, 0 external replications.**

## 6. Independent verification, tamper tests & external reproduction kit

- `verify_prim29_offline.py` (zero CAIN imports, pure Python 3 stdlib): independently re-implements the DSL, canonical algebra, schema inducer, and statistics; **replays all 827 accepted programs** against visible and hidden examples from `PRIM29_TASKS.json`; verifies RFC-6962 Merkle root + internal Ed25519 signature → **`PRIM29 VERIFIED`**.
- **Tamper self-test (`--tamper-test`):** **6/6** adversarial mutations caught (prereg 1-byte edit, flipped `solved` flag, under-reported `ops`, corrupted `hidden_eval`, forged `external_replications=1`, forged Ed25519 signature).
- **Standalone reproduction kit (`reproduce_prim29/`):** pure Python 3 stdlib, tested under `python3 -I` (isolated mode). Exact match on frozen drand seeds (`827` accepted, `0` FP, `3.33 s`) and independent fresh-seed replication (`--fresh-seed 20261214`: `825` accepted, `0` FP, `3.41 s`).

## 7. Gate status

| gate | status | evidence in this cycle |
|---|---|---|
| C. Compositional discovery | **PASS (bounded)** | depth-3 5-factor compounding (72/72 vs 1/72 1× and 6/72 5× non-recursive) |
| D. Composition-preserving selection | **PASS (bounded)** | canonical deduplication + schema-with-quotient-fallback (72/72 on mismatch) |
| E. Superior selection / transfer | **PASS (bounded)** | zero-shot linear transfer (72/72 vs 0/72 controls) + lineage-specific schema transfer (96/96) |
| G. Capability per compute | **PASS (bounded)** | 13.9× fewer honest ops (100× nominal) than `PRIM-28`; 0.348× `PRECOMP_BRUTE` on unbiased T4; 0.506× `QUOTIENT_COLD` via schema |
| I. Third-order RSI | **FAIL / PARTIAL (unchanged)** | AST schema lifting is second-order; third-order grammar/policy self-modification not yet tested |
| O. External replication | **FAIL (0)** | standalone kit published; 0 unaffiliated external runs completed |

## 8. Exact next research objective — RSI-PRIM-30

**Close the exact-divisibility & fixed-schema-grammar limits (noisy/approximate residual discovery + non-stationary third-order schema-policy adaptation):**
1. **Noise-tolerant / mixed additive-multiplicative invention:** extend `QuotientFactorizer` to recover $y = c_1 P(x) + c_2 Q(x) + \epsilon$ when exact divisibility fails (e.g., GCD/affine-difference quotienting or bounded-residual factorization), tested against exact-divisibility ablation and compute-matched baselines.
2. **Non-stationary third-order meta-controller (targeting Gate I):** when a deployment stream shifts unpredictably between schema-matched (`T3`) and schema-breaking (`T4`) or non-multiplicative regimes, test whether a third-order controller that *modifies its own schema acceptance threshold and schema-vs-quotient routing rule* online outperforms frozen `SCHEMA_GUIDED`, frozen `QUOTIENT_COLD`, and compute-matched second-order controls across fresh drand seeds.
