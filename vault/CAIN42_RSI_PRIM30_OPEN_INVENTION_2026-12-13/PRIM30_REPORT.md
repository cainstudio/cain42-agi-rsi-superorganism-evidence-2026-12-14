# RSI-PRIM-30 — Open-Ended Primitive Invention, Bounded Residuals, Recursive Operator Composition, and a Third-Order Controller

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-30-OPEN-INVENTION-AND-THIRD-ORDER-SELF-EVOLUTION`
**Attempt:** 1 (single frozen confirmatory run, no retry)
**Starting commit:** `86ae358ac` · **HEAD at freeze:** `745852a36`
**Prereg payload SHA-256:** `1d91ee43ea83fe05db6600cd5d7a34d2ff1671c6f4e7649f50688227d7e520d5`
**Prereg file SHA-256:** `0d21f333ad842e6b734de3dd43ef22ca2fd7134864abd6b234220f52b3d9a2f0`
**RFC-3161:** verified at `https://timestamp.sectigo.com`
**External replications:** `0` · **Model calls:** `0` · **Confirmatory wall time:** `329.7 s`

**Verdict:** **`BOUNDED_RESIDUAL_AND_RECURSIVE_COMPOSITION_SUPPORTED · THIRD-ORDER_RSI_NOT_GENERALIZED`**

No successor is promoted. PRIM-29's verdict and all seven of its hypotheses are preserved unchanged. PRIM-29 remains a same-distribution, constructed-domain result with `0` unaffiliated replications.

---

## 1. What changed relative to PRIM-29

PRIM-29 established exact quotient factorization, two-template AST schema lifting, zero-shot linear transfer, and depth-3 term recursion. PRIM-30 adds five mechanisms and removes one weak claim:

1. **`BRQ` — bounded-residual quotient.** A single-anchor value index with a tolerance window, lazy verification, and explicit residual-model selection (`exact`, `constant`, `linear-in-one-base-feature`, `sparse-support`). `B=0` is exactly the PRIM-29 quotient, so it is a strict generalization.
2. **`RelationMiner` — structural discovery beyond the two templates.** It inverts candidate algebraic relations at an anchor, verifies a consistent relation across a corpus, validates on a held-out validation task, rejects failures, and classifies novelty against the two-template catalog.
3. **`discover_operator_sequence` / `grow_composition_library` — recursive operator composition.** PRIM-30 found that adding *factors* to a monomial is not genuine depth: the declared basis already contains all pair products, so depth-4 monomials collapse. Genuine depth is operator nesting (`AFF(x)=x²+x`, `SQ(x)=x²`). Verified programs at generation *g* become primitives at generation *g+1*.
4. **`PortfolioController` / `select_phi` — second- and third-order controllers.** The second-order process routes a portfolio of invention algorithms with early exit. The third-order process selects/modifies the second-order configuration (window, cost weight, allocation, enabled strategies, routing, hysteresis) from development streams only.
5. **Primitive inventor.** A declared primitive grammar (`stateful_fold`, `conditional_aggregate`, `run_state`, `bounded_dp`) is searched; the system selects the primitive that fits each gap task and validates on hidden data.

**Claim removed:** PRIM-29's wording that depth-3 is "unreachable by nonrecursive controls" is too strong. PRIM-30's independent audit shows it is **budget-relative**: a random nonrecursive triple search solves `1–4/72` at ~202 ops and `6–10/72` at ~971 ops (mean `8.4/72` across five fresh audit seeds), consistent with PRIM-29's reported `1/72` and `6/72`. The defensible claim is "unreachable at the tested 1× pair/triple budget", not "unreachable in principle".

---

## 2. Gate table

| Gate | Classification | Evidence summary | Boundary |
|---|---|---|---|
| **A. Algebraic invention beyond exact divisibility** | **PASS** | BRQ `48/48` on dense-constant, dense-linear, sparse-corruption; exact quotient `0/48`; permissive threshold `48/48` false accepts; BRQ `0/48` on unmodelled dense residuals; paired `48–0`, Holm `p=4.26e-14`; unseen parameterizations `48/48`. | Constructed integer list domain; structured residuals only. |
| **B. Schema discovery beyond two templates** | **PARTIAL** | Relation miner `1.000` on all 8 novel families; two-template/quotient/brute `0.000`; 7 `NEW_SCHEMA_FAMILY` + 1 `NEW_TERM`; paired `48–0`, Holm `p≈5e-14`; ops `90–160` vs brute `~1711`. | Relation grammar is declared by the experimenter; open-ended grammar invention is not demonstrated. |
| **C. Non-stationary regime adaptation** | **PARTIAL** | T3 `0.868` vs best frozen `0.440` (+0.428); detection delay `0.67` vs `9.51`; recovery `0.93` vs `10.02`; false alarms `0.000`; stationary no-loss. **But** T3 uses `16,140` ops/task vs `205` for the best frozen (`78.6×`). | Capability gain is real but not compute-efficient; the adaptive portfolio buys solve rate with much more search. |
| **D. Third-order improvement of the second-order process** | **PARTIAL** | T3 changes the process (`window`, `λ`, `routing=quotient_first`, `enable_primitive=False`); held-out S1/S2 solve `0.868` vs `0.853` (paired `14–0–10`, `p=1.22e-4`), ops `−3.75%`, false alarms `0.416→0.000`, regret `0.96→0.12`; ablation = default; stable across 3 generations. **Independent S3 family drops to `0.755` vs `0.858`** because T3 disabled the primitive strategy needed for the unseen `STATEFUL` regime. | Third-order control improves the dev-distribution process but **overfits the development regime order** and fails independent-family generalization. Not established third-order RSI. |
| **E. Recursive compositional capability** | **PASS** | Recursive library `1.000` on depth-4, depth-5, mixed `AFF∘SQ`, and stateful `AFF(prefix_max_sum)`; depth-limited `0.000`; nonrecursive `0.000`; random composition `≤0.167`; `0` semantic counterexamples on 200 fresh inputs per accepted program. Flat adaptive search also solves (`1.000`) but costs more on depth-5 (`2,479` vs `1,976` ops), mixed (`737` vs `224`) and stateful (`539` vs `224`). | Recursive library transfers only to same-family parameterizations; new factor pairs (`D4_new`) are `0.000` for the library while flat cold-start search is `1.000`. |
| **F. New computational primitives** | **PARTIAL** | System-selected primitive `1.000` on all 7 gap tasks; catalog exact/brute/3× search `0.000`; random primitive `0–25%`; novelty verified on witness suites; `0` termination errors. | Primitive grammar is human-declared; the system selects and validates, it does not invent the operator space. |
| **G. Cross-lineage transfer** | **PASS** | `T_SQUARE_D3`: L1 `1.000` (`207` ops) vs no-transfer `0.000`; `T_SHARED_D3`: L2 `1.000` (`217`) vs `0.000`; same-compute rediscovery `781–784` ops (`3.6–3.8×` more); negative transfer on unrelated target `+3.2%` ops (`≤5%`). | Two constructed algebraic transfer targets; overlap exists (L3 also transfers square; L4 also transfers shared). |
| **H. Compute-efficient discovery** | **PASS** | BRQ vs naive all-pairs residual scan at equal solve: `293` vs `558` ops (`0.53×`, exact), `298` vs `559` (`0.53×`, dense-constant). `0` correctness loss; `0` missed solutions on `480` adversarial pruning pairs. | On exact tasks an anchor-pruned brute (`244`) is still cheaper than BRQ; pruning itself added ops and is reported as not useful. |
| **I. Generalization beyond the algebraic family** | **PARTIAL** | Same method, different string feature basis: `4/4` string families solved by `EXACT_THEN_BRQ`, including additive and residual; brute `0` on additive/residual. | One additional *constructed* domain; not real-world or open-ended generalization. |
| **Soundness** | **PASS** | `2,780` accepted programs from proposed (non-control) arms, `0` hidden-wrong accepts, exact Clopper-Pearson 95% upper bound `0.001077 ≤ 0.01`. | Same-distribution and held-out length shift; not a proof of semantic correctness everywhere. |
| **J. Unaffiliated external reproduction** | **BLOCKED** | Package prepared; `0` unaffiliated researchers have completed it. | Internal verification and fresh-seed runs are not external replication. |

---

## 3. Gate A — bounded-residual invention

12 confirm seeds × 4 in-distribution + 4 unseen parameterizations × 5 families × 6 arms.

| family | exact quotient | **BRQ** | residual brute | permissive threshold |
|---|---:|---:|---:|---:|
| exact | `1.000` | `1.000` | `1.000` | `0.000` (48 FP) |
| dense constant | `0.000` | **`1.000`** | `1.000` | `0.000` (48 FP) |
| dense linear | `0.000` | **`1.000`** | `1.000` | `0.000` (48 FP) |
| sparse corruption | `0.000` | **`1.000`** | `1.000` | `0.000` (48 FP) |
| dense unmodelled | `0.000` | `0.000` (0 FP) | `0.000` | `0.000` (48 FP) |

The critical adversarial result is the last row: a dense residual outside the declared grammar is **rejected** by BRQ (`0` false accepts) while a permissive threshold accepts every task (`48/48` false accepts). Held-out parameterizations are also `48/48` for BRQ. Mean ops: dense-constant `298`, sparse `303`, dense-linear `2,162`; the linear case is slightly more expensive than the residual brute (`1,914`), reported honestly.

**Boundary:** residual models are `exact`, `constant`, `linear in one declared base feature`, or `sparse ≤2`. Arbitrary noise, heteroscedastic noise, and rational/nonlinear residuals are not covered.

---

## 4. Gate B — structural discovery beyond two templates

Corpus: 3 train tasks + 1 validation task; 4 unseen held-out parameterizations; 12 seeds.

| family | truth relation | two-template | quotient | brute | **relation miner** | random relation |
|---|---|---|---:|---:|---:|---:|
| SELF_DIAG | known | 1.000 | 1.000 | 1.000 | 1.000 | 0.104 |
| FIXED_FACTOR | known | 1.000 | 1.000 | 1.000 | 1.000 | 0.083 |
| AFFINE_SQ | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.042 |
| SQ_PLUS_U2 | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.000 |
| NESTED | new term | 0.000 | 0.000 | 0.000 | **1.000** | 0.083 |
| SQUARE_OF_SUM | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.000 |
| SQ_PLUS_C | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.104 |
| AFFINE_SQ_LIN | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.021 |
| SQ_MINUS_U2 | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.062 |
| PROD_PLUS_LIN | new | 0.000 | 0.000 | 0.000 | **1.000** | 0.062 |

Seven families are classified `NEW_SCHEMA_FAMILY` after failing the witness-level catalog-equivalence test; `NESTED` is classified `NEW_TERM` because it is a multiplicative monomial composition, not a new schema. Mean ops: relation miner `90–160` vs brute `1,711` and quotient `183–209`.

**Boundary:** the miner selects from a *declared relation grammar*. It discovers which relation holds, rejects it on a validation task, and classifies novelty, but it does not invent the grammar. Gate B is therefore **PARTIAL**, not an open-ended schema-invention result.

---

## 5. Gates C and D — non-stationary adaptation and third-order control

Held-out streams: 12 seeds × 2 regime orders (`S1`, `S2`), 9 blocks × 6 tasks. Independent family: 6 seeds × `S3` (a different order containing `STATEFUL`). Stationary controls: 4 seeds × 2 regimes.

| controller | solve | ops/task | detection delay | recovery | false alarms | oracle regret |
|---|---:|---:|---:|---:|---:|---:|
| frozen `EXACT_C0` | 0.219 | 196 | 12.40 | 14.55 | 0.000 | 35.96 |
| frozen `EXACT_C1` | 0.440 | 205 | 9.51 | 10.02 | 0.000 | 23.75 |
| frozen `EXACT_C2` | 0.440 | 216 | 9.51 | 10.02 | 0.000 | 23.75 |
| frozen `SCHEMA2` | 0.440 | 490 | 9.51 | 10.02 | 0.000 | 23.75 |
| frozen `BRQ` | 0.419 | 2,216 | 4.80 | 5.56 | 0.000 | 24.92 |
| frozen `LINEAR` | 0.388 | 7,573 | 5.33 | 6.30 | 0.000 | 26.67 |
| random | 0.332 | 5,224 | 4.81 | 12.49 | 0.942 | 29.71 |
| nonrecursive adaptive | 0.514 | 3,473 | 4.52 | 6.07 | 0.153 | 19.67 |
| second-order default | 0.853 | 16,769 | 0.72 | 1.14 | 0.416 | 0.96 |
| **third-order T3** | **0.868** | **16,140** | **0.67** | **0.93** | **0.000** | **0.12** |
| higher-order-disabled (default) | 0.853 | 16,769 | 0.72 | 1.14 | 0.416 | 0.96 |

**Gate C is PARTIAL.** Adaptation works: T3 beats the best frozen strategy by `+0.428` solve, detects regime changes in `0.67` tasks, recovers in `0.93`, and has no stationary loss. But it costs `78.6×` the best frozen controller's ops. The honest conclusion is "adaptation buys capability with much more search", not "adaptive invention is compute-superior".

**Gate D is PARTIAL.** The third-order controller:

- **D1** changed the second-order process: `window 16`, `λ=2e-6`, `routing=quotient_first`, `enable_primitive=False`.
- **D2** held-out S1/S2: `+0.0149` solve, paired `14–0–10`, `p=1.22e-4`, `−3.75%` ops, false alarms `0.416→0.000`, regret `0.96→0.12`.
- **D3 FAILED on the independent `S3` family:** `0.755` vs `0.858` (`−0.103`). The controller disabled the primitive strategy because the dev orders contained no `STATEFUL` block; when the unseen order contained one, it lost the capability. This is **negative transfer from third-order selection**.
- **D5** generation persistence: `0.868` in generations 1, 2, and 3; the selected policy is stable.
- **D6** ablation: removing the third-order change returns exactly the default (`0.853`, `16,769` ops, FA `0.416`).
- **D7** second-order metric: false alarms and oracle regret improve.

Five of six criteria pass; the independent-family criterion fails. **Third-order RSI is not established.** The precise limitation is distribution overfitting of the meta-controller: it learned to disable a mechanism that was absent from development but necessary in an unseen regime. This is a strong, falsifiable target for PRIM-31.

---

## 6. Gate E — recursive operator composition

PRIM-30 first falsified a tempting design: extra monomial factors are not depth. Because the declared basis contains all pair products, a 6-factor monomial is reachable as `P1 * (pair)`. The revised mechanism composes **operators**:

`level 1 = SQ(T)`, `level 2 = AFF(T)`, `level 3 = AFF(AFF(T))`, `level 4 = AFF(AFF(AFF(T)))`.

| target | recursive library | flat adaptive search | depth-limited 2 | nonrecursive C0 | random composition |
|---|---:|---:|---:|---:|---:|
| depth-4 same-family | **1.000** (`1,880` ops) | 1.000 (`1,093`) | 0.000 | 0.000 | 0.000–0.083 |
| depth-5 same-family | **1.000** (`1,976`) | 1.000 (`2,479`) | 0.000 | 0.000 | 0.000–0.083 |
| mixed `AFF∘SQ` | **1.000** (`224`) | 1.000 (`737`) | 0.000 | 0.000 | 0.000–0.167 |
| stateful `AFF(prefix_max_sum)` | **1.000** (`224`) | 1.000 (`539`) | 0.000 | 0.000 | 0.000 |
| depth-4 new factor pairs | 0.000 | **1.000** (`1,110`) | 0.000 | 0.000 | 0.000–0.167 |

`0` semantic counterexamples on 200 fresh inputs per accepted program. The library is cheaper on depth-5, mixed, and stateful targets; flat search is cheaper on depth-4 and is the only mechanism that cold-starts new factor pairs. **Gate E PASS (bounded)**, with the explicit boundary that inherited recursion transfers within the discovered family, not to genuinely new sub-structures.

---

## 7. Gate F — primitive selection

| gap task | catalog exact | catalog brute | catalog 3× | **system-selected primitive** | random primitive |
|---|---:|---:|---:|---:|---:|
| `prefix_max_sum` | 0.000 | 0.000 | 0.000 | **1.000** | 0.167 |
| `positive_sum` | 0.000 | 0.000 | 0.000 | **1.000** | 0.250 |
| `max_run_positive` | 0.000 | 0.000 | 0.000 | **1.000** | 0.000 |
| `lis_length` | 0.000 | 0.000 | 0.000 | **1.000** | 0.250 |
| `prefix_max_sum × len` | 0.000 | 0.000 | 0.000 | **1.000** | 0.250 |
| `positive_sum × range` | 0.000 | 0.000 | 0.000 | **1.000** | 0.083 |
| `max_run × len` | 0.000 | 0.000 | 0.000 | **1.000** | 0.000 |

Novelty: order-dependence witness for `prefix_max_sum`, `max_run_positive`, `lis_length`; witness-level no-catalog-match for the piecewise aggregates. Termination: `0` errors over lengths `0..200`. **Gate F PARTIAL**: selection inside a declared primitive grammar, not invention of the operator space.

---

## 8. Gate G — cross-lineage transfer

| target | L1 square | L2 shared | L3 cubic | L4 mixed | rediscovery |
|---|---:|---:|---:|---:|---:|
| `T_SQUARE_D3` | **1.000** (`207`) | 0.000 | **1.000** (`217`) | 0.000 | 1.000 (`781`) |
| `T_SHARED_D3` | 0.000 | **1.000** (`217`) | **1.000** (`228`) | **1.000** (`212`) | 1.000 (`784`) |
| `T_UNRELATED` | 1.000 (`196`) | 1.000 (`196`) | 1.000 (`196`) | 1.000 (`196`) | 1.000 (`190`) |

Transfer solves the target at `3.6–3.8×` fewer ops than same-compute rediscovery. Lineage specificity is real but not perfect: the cubic lineage overlaps the square target, and the mixed lineage overlaps the shared target. Negative transfer on the unrelated target is `+3.2%` ops, within the `5%` bound. **Gate G PASS (bounded)**.

---

## 9. Gate H — compute efficiency

| family | naive residual | **BRQ** | pruned BRQ | precomp brute |
|---|---:|---:|---:|---:|
| exact | 558 | **293** (0.53×) | 296 | 244 |
| dense constant | 559 | **298** (0.53×) | 300 | 1,712 (0.000 solve) |
| dense linear | 59,361 (0.000 solve) | **2,162** (1.000 solve) | 2,165 | 1,716 (0.000 solve) |

At equal solve, BRQ uses `47%` fewer ops than a naive all-pairs residual scan. Adversarial pruning: `0` missed solutions over `480` paired checks. Pruning itself *added* ops (`296` vs `293`) and is reported as not useful on this basis. On exact tasks, the older anchor-pruned brute (`244`) is still cheaper than BRQ; BRQ's advantage is residual capability, not universal exact-task speed. **Gate H PASS (bounded)**.

---

## 10. Gate I — method transfer to a second domain

Strings over `{a,b,c}`, features `len, count_a, count_b, count_c, distinct, max_run`:

| family | exact-then-BRQ | exact only | BRQ only | brute | random |
|---|---:|---:|---:|---:|---:|
| monomial | **1.000** | 1.000 | 1.000 | 1.000 | 0.000 |
| additive | **1.000** | 0.000 | 1.000 | 0.000 | 0.000 |
| square | **1.000** | 1.000 | 1.000 | 1.000 | 0.000 |
| residual | **1.000** | 0.000 | 1.000 | 0.000 | 0.000 |

The same bounded-residual machinery works with a different feature basis. **Gate I PARTIAL**: one additional constructed domain; schema mining and controller transfer to strings were not tested.

---

## 11. PRIM-29 forensic reconstruction

The independent audit (`FORENSIC_PRIM29_AUDIT.json`) replays all `827` accepted PRIM-29 programs against visible and hidden examples with **zero mismatches**, reproduces every aggregate and paired test, and re-derives `SELF_DIAG` (Lineage A) and `FIXED_FACTOR:sum_sq` (Lineage B). The external kit reproduces the frozen run.

Three findings narrow PRIM-29 without overturning it:

1. **Depth-3 "unreachable" is budget-relative.** Exhaustive pair and 2-term linear challenges solve `0/72`, but a random nonrecursive triple search at ~202 ops solves `1–4/72` (mean `2.0/72` over five audit seeds) and at ~971 ops solves `6–10/72` (mean `8.4/72`). PRIM-29's `1/72` and `6/72` are in range. The correct claim is "unreachable at the tested 1× budget", not "unreachable".
2. **The reproduction kit ships `hidden_eval`.** It is a replay/verification package, not a blind confirmatory evaluation surface.
3. **Operation counts are an algorithm proxy, not CPU instructions.** Wall time is reported separately; the kit runs in seconds.

The two-template inducer is confirmed to be template-bounded: every additive/mixed PRIM-30 family is outside its grammar.

---

## 12. Soundness, tamper resistance, and external status

- **Accepted programs from proposed arms:** `2,780`.
- **Hidden-wrong accepts:** `0`.
- **Clopper-Pearson 95% upper bound:** `0.001077 ≤ 0.01`.
- **Tamper tests:** see `TAMPER_TEST_RESULTS.json` (prereg byte edit, flipped solve flag, under-reported ops, corrupted hidden output, forged replication count, forged signature).
- **External replications:** `0`. Internal verification, fresh-seed runs, and machine execution by the same organization are **not** external replication. Gate J remains **BLOCKED**.

---

## 13. What failed, and what it teaches

1. **Third-order generalization failed.** The T3 policy improved held-out S1/S2 but lost `10.6` solve points on the independent S3 order because it disabled the primitive strategy. The meta-controller optimized the development regime distribution. The next cycle must force the third-order objective to preserve *capability coverage* across regimes, not just recent performance.
2. **Adaptation is not compute-efficient.** The portfolio buys `+42.8` solve points at `78.6×` ops. A compute-matched adaptive controller is the next target.
3. **Recursive libraries do not cold-start new substructures.** The library solves depth-5 within the discovered family but `0` on new factor pairs; flat adaptive search solves the new pairs. Inheritance needs a sub-invention trigger when the library misses.
4. **Schema and primitive discovery are grammar-relative.** Seven new schema families and seven gap primitives are real capability expansions relative to PRIM-29, but the relation and primitive grammars are declared. Open-ended grammar invention remains unbuilt.
5. **Pruning did not help.** The correctness-preserving bound is sound but adds ops on this basis; the efficiency gain comes from anchor indexing, not pruning.

---

## 14. Exact next research objective — RSI-PRIM-31

**Target: robust third-order control with capability-coverage constraints and compute-matched adaptation.**

1. **Third-order objective with coverage constraints.** Require the selected second-order process to preserve at least `95%` of the best dev regime-specific solve rate on *every* regime type, including held-out types; test on S3 and a new S4 order. Hypothesis: this prevents disabling a primitive needed by an unseen regime.
2. **Compute-matched adaptive portfolio.** Add an explicit `ops_per_task` budget to the controller and compare at `1×`, `2×`, and `5×` the best frozen controller. Report capability per op, not just solve.
3. **Sub-invention trigger.** When an inherited library misses on a new factor pair, trigger a bounded flat operator search; test whether the library-plus-trigger beats either alone on `D4_new`/`D5_new`.
4. **Open-ended relation grammar search.** Replace the declared relation list with a small combinator grammar and a novelty-preserving MDL search; test whether it can discover a relation outside the PRIM-30 list without a held-out transfer loss.
5. **External replication.** Recruit an unaffiliated researcher to run the zero-CAIN-import package. Until then, Gate J stays `BLOCKED` and `external_replications = 0`.

---

## 15. Evidence index

| artifact | contents |
|---|---|
| `PRIM30_PREREGISTRATION.json` | frozen hypotheses, seeds, budgets, statistics, code hashes |
| `PRIM30_RESULTS.json` | summaries, controller metrics, gate decisions, checks |
| `PRIM30_ROWS.json` | raw gate A/B/E/F/G/H/I rows with programs |
| `PRIM30_REGIME_OUTCOMES.json` | raw per-task × per-strategy regime outcomes and labels |
| `PRIM30_GATE_TABLE.json` | machine-readable gate classifications and checks |
| `FORENSIC_PRIM29_AUDIT.json` | independent PRIM-29 replay, schema audit, depth challenge, kit run |
| `verify_prim30_offline.py` | zero-CAIN-import verifier (replay + statistics + tamper tests) |
| `reproduce_prim30/` | external reproduction kit |
| `TAMPER_TEST_RESULTS.json` | adversarial evidence mutations |
| `SHA256SUMS.txt` | file hashes |
| `PUBLIC_DISCLOSURE.md` | public-facing status and claims |

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
