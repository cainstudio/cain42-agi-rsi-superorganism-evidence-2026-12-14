# RSI-INV-2 — selective, iterated promotion of invented representations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-INV-2-REPRESENTATION-RECURSION` · **Prereg SHA-256:** `5a49010b3fbeef8a…`
(RFC-3161 frozen after the pilot, before held seeds)
**Verdict:** **`SELECTIVE_REPRESENTATION_RECURSION_SUPPORTED`** — P1–P10 pass
**External replications: 0 · Model calls: 0 · Charged compute: 113,787,830 primitive ops**

---

## 1. Why this study

The latest verified state was inspected before designing anything:

* **OOS-10** (`cain/meta_evo_v10/oos10_iterated_promotion.py`): a learned *chain* is promoted
  into a primitive, and promotion iterates to depth 16. The promoted object is a concatenation
  of stages; the study explicitly bounds itself to a constructed family.
* **PRIM-28** (`prim28_invention.py`): a *one-shot* product search over 57 declared candidates
  invents a term that solves depth-2 tasks the declared basis cannot fit. It does not test
  whether the invented term is reusable, whether invention iterates, or whether the term
  transfers to a different composition operator.
* **BUDGET-2** (`adaptive_budget.py`): the reliability layer now has a calibrated query budget;
  its next open link is sparse-probe deployment, not representation growth.
* The standing gates are unchanged: **C** compositional discovery is bounded-positive, **I**
  third-order improvement is FAIL/PARTIAL, **O** external replication is 0.

The gap is precise: **no study tested representation-level recursion** — validating invented
terms, retaining them, and using the retained pool to invent the next generation of terms — and
no study tested whether such a pool transfers beyond the operator used to discover it. PRIM-28
named this as its next objective ("transfer of invented terms… the distinction between inventing
a reusable primitive and fitting a family is exactly what the next study decides").

## 2. Mechanism

The declared basis is PRIM-28's 57 candidates (6 base features, 6 squares, 15 products, 30
ratios). A *term* is a product of basis features or earlier terms; its identity is the canonical
multiset of its factors, so commutative duplicates are removed.

| round | candidate pool | dev families | selection rule |
|---|---|---|---|
| 1 | 57 declared | `F1=(len·range)²`, `F2=(sum·len)²`, `F3=(sum_sq·min)²` | products of two declared candidates that exactly fit all visible examples **and** validate on the dev hidden set; first per family; deduped by factor multiset |
| 2 | 57 + round-1 terms | `G1=F1·F2`, `G2=F2·F3` | products of two pool terms under the same exact-fit + hidden-validation rule |

Round 1 selected three terms; round 2 selected two. The retained pool is therefore
`declared + {F1,F2,F3} + {F1·F2, F2·F3}` (62 symbols). Pair search over this pool can express
products of up to **four** retained factors, i.e. weight 12 in the base-factor exponent space.

The mechanism is deliberately *not* a new operator. It is **validated term promotion with
selection**: terms that survive a held-out dev check become candidates for the next round.
Everything else is discarded (strategic forgetting of unvalidated proposals).

## 3. Design

Held families (fresh seeds, generated after the pilot; the held hidden sets were never read
during selection):

| family | function | what it tests |
|---|---|---|
| `H8` | `F1·F3` | unseen pairing, weight 8; reachable after round 1 |
| `H8s` | same, lists 20–40, values −100…100 | out-of-range shift |
| `H12` | `F1·F2·F3` | depth-3 product, weight 12; reachable only after round 2 by pair search |
| `H12s` | same, shifted | shift at depth 12 |
| `L1` | `F1+F2` | **addition** operator, never used in discovery |
| `L2` | `2·F1−F3` | addition with coefficients |
| `N8` | `(len·range·sum·max)²` | **boundary**: shares factors with `F1/F2`, but the exact weight-4 pairing is not in the retained pool |
| `CTRL` | parity count; endpoint product | non-multiplicative specificity controls |

Arms (every primitive application is charged; search early-exits on the first visible mismatch):

* `BASE57` — pair search over the declared basis (PRIM-28 baseline).
* `ITER1` — pair search over declared + round-1 terms.
* `ITER2` — pair search over declared + round-1 + round-2 terms.
* `FLAT2` — pair search over declared + **all** one-shot terms (1,478 concepts; no selection).
* `QUAD57` — depth-4 brute-force search over the declared basis (nonrecursive, deeper).
* `TRIPLE1` — depth-3 brute-force search over the `ITER1` pool (nonrecursive, deeper, same pool).
* `FLAT_CM` — random 2,000-pair sample from the `FLAT2` pool (compute-matched, no selection).
* `RAND2` — `ITER1` pool + random round-2-sized terms.
* `LIN_BASE` / `LIN_ITER1` — exact 2-term integer linear fit over declared / round-1 pool.

Sample plan: 16 confirmatory seeds and 16 fresh replication seeds for the primary arms; 6 of the
confirmatory seeds for the expensive arms (`FLAT2`, `QUAD57`, `TRIPLE1`, `FLAT_CM`, `RAND2`).
The pilot used 4 disjoint seeds. All seeds were derived from the public drand beacon frozen in
the preregistration.

## 4. Confirmatory result

Solve rate (mean charged ops per task in parentheses; `n=16` unless marked `n=6`):

| family | BASE57 | ITER1 | ITER2 | FLAT2 | QUAD57 | TRIPLE1 | FLAT_CM |
|---|---:|---:|---:|---:|---:|---:|---:|
| **H8** | 0.000 (3,306) | **1.000 (3,732)** | 1.000 (3,960) | 1.000 (343,433)ᵈ | 1.000 (154,849)ᵈ | 1.000 (6,784)ᵈ | 0.000 (4,001)ᵈ |
| **H8s** | 0.000 | **1.000** | 1.000 | — | — | — | — |
| **H12** | 0.000 (3,438) | 0.000 (3,806) | **1.000 (4,124)** | 0.000 (2,357,760)ᵈ | 0.000 (1,950,540)ᵈ | 1.000 (113,562)ᵈ | 0.000 (4,000)ᵈ |
| **H12s** | 0.000 | 0.000 | **1.000 (3,964)** | 0.000 (2,357,760)ᵈ | 0.000 (1,950,540)ᵈ | 1.000 (113,562)ᵈ | 0.000 (4,000)ᵈ |
| **L1** | — | — | — | — | — | — | — |
| **L2** | — | — | — | — | — | — | — |
| **N8** | 0.000 (3,659)ᵈ | 0.000 (4,048)ᵈ | 0.000 (4,335)ᵈ | **1.000 (385,672)ᵈ** | 1.000 (161,933)ᵈ | 1.000 (18,644)ᵈ | 0.167 (4,505)ᵈ |
| **CTRL** | 0.000 | 0.000 | 0.000 | 0.000ᵈ | 0.000ᵈ | 0.000ᵈ | 0.000ᵈ |

`ᵈ` = expensive-arm subset (`n=6`). Linear arms: `LIN_ITER1` solves L1 and L2 **16/16**,
`LIN_BASE` **0/16** on both. `RAND2` solves H8 (because the round-1 terms are in its pool) but
**0/16** on H12 and **0/6** on N8.

**Replication batch (16 fresh seeds):** `ITER1` H8 16/16, `ITER1` H8s 16/16, `ITER2` H12 16/16,
`ITER2` H12s 16/16, `LIN_ITER1` L1 16/16; `BASE57` and `LIN_BASE` 0/16 on the corresponding
tasks. The primary endpoints reproduced exactly.

**False positives:** 0 accepted-but-hidden-wrong out of 323 accepted solutions (0.000).
**Capped searches:** 0. The failing `FLAT2`/`QUAD57` searches enumerated their full candidate
spaces (≈1.18M pairs and 487,635 quadruples respectively) and failed; they were not cut off.

## 5. Statistical inference (and a disclosed correction)

The preregistration specified Fisher exact tests. Fisher treats the two arms as independent
samples, but they were run on the same 16 seeds. That overstates significance. The correct
paired test is an exact McNemar/sign test on discordant pairs.

| contrast | arm vs baseline | wins / losses | paired exact p | Holm-adjusted (6 primary) |
|---|---|---:|---:|---:|
| P1 | ITER1 vs BASE57, H8 | 16 / 0 | 1.53e-05 | 9.16e-05 |
| P2 | ITER2 vs BASE57, H12 | 16 / 0 | 1.53e-05 | 9.16e-05 |
| P5a | LIN_ITER1 vs LIN_BASE, L1 | 16 / 0 | 1.53e-05 | 9.16e-05 |
| P5b | LIN_ITER1 vs LIN_BASE, L2 | 16 / 0 | 1.53e-05 | 9.16e-05 |
| P7a | ITER1 vs BASE57, H8s | 16 / 0 | 1.53e-05 | 9.16e-05 |
| P7b | ITER2 vs BASE57, H12s | 16 / 0 | 1.53e-05 | 9.16e-05 |

The preregistered Fisher values are retained in `INV2_RESULTS.json` (1.66e-09); the paired values
are in `INV2_STATS_PAIRED.json` and are the honest primary inference. The verdict is unchanged.
One-sided 95% Clopper–Pearson bound for a 16/16 arm: solve rate ≥ 0.829; for a 0/16 baseline:
≤ 0.171. The intervals are disjoint.

## 6. Causal and falsification controls (exploratory)

* **RAND1 pipeline:** replace the three validated round-1 terms with three random one-shot
  terms. Round-2 invention finds **no** terms; the resulting pipeline solves **0/12** H8/H12
  tasks. The specific round-1 selection is causal, not any three terms.
* **Label shuffle:** permute the visible outputs of H8/H12; `ITER1` and `ITER2` solve **0/12**
  with **0** false positives. The result is not trivial fitting or hidden leakage.
* **Pool-order shuffle:** shuffle the retained pool; `ITER1`/`ITER2` still solve **12/12**.
  Capability does not depend on a lucky candidate position (cost does change).
* **Boundary anomaly, disclosed:** `FLAT_CM` solves `N8` **1/6** by random sampling from the full
  unselected one-shot closure. The N8 boundary is therefore a statement about the *retained
  pool*, not an impossibility: with enough unselected weight-4 terms, a random pair can
  occasionally hit the needed factorization.

## 7. What the data establish

1. **Representation promotion iterates and is selective.** Three validated round-1 terms extend
   pair-search reach from weight 4 to weight 8; two validated round-2 terms extend it to weight
   12. Unvalidated proposals are discarded, and replacing the selection with random terms
   destroys the capability.
2. **The gain is capability plus search-depth compression.** `ITER2` solves depth-12 at 4,124
   ops; the strongest deeper nonrecursive baseline (`TRIPLE1`) solves it at 113,562 ops
   (**28.6×** more). The bounded-depth nonrecursive baselines (`FLAT2`, `QUAD57`) cannot reach
   weight 12 at all and fail after ~2M ops. On depth 8, `ITER1` costs **0.011×** `FLAT2` and
   **0.024×** `QUAD57` at equal solve.
3. **The pool transfers to a different composition operator.** `F1` and `F2` were discovered by
   multiplicative composition; `LIN_ITER1` uses them to solve `F1+F2` and `2·F1−F3` **32/32**,
   while the declared basis solves **0/32**. The terms are reusable features, not
   pair-specific memorization.
4. **The pool transfers to unseen pairings and to input shift.** `H8=F1·F3` and `H12=F1·F2·F3`
   were never dev families; both solve at the same rate under 20–40-length inputs with values
   outside the fitted range.
5. **The transfer has a sharp boundary.** `N8` shares factors with the retained terms but its
   exact weight-4 pairing is absent; `ITER2` fails while `FLAT2`/`QUAD57`/`TRIPLE1` solve.
   Retained terms do not spontaneously recombine by shared factor.

## 8. Honest limits

* **Constructed multiplicative family.** Every task is a product (or sum) of six declared base
  features. This is representation-depth growth inside the multiplicative closure, not
  invention of a new operator or an open-ended concept. The depth-12 task is literally
  `F1·F2·F3`.
* **Shared generator functions.** Dev and held tasks use the same `F1/F2/F3`; the generalization
  is to unseen *compositions, operators and input ranges*, not to new base features.
* **Promotion is recovery, not magic.** Round 1 recovers terms that are products of declared
  candidates; round 2 composes recovered terms. The scientific content is the validated
  selection, the iteration, the transfer, and the measured cost, not the existence of the
  products.
* **Expensive arms use 6 seeds.** The 28.6× and 92× cost ratios are matched on those 6 seeds;
  the 16/16 vs 0/16 capability contrasts are the primary evidence.
* **H8 is not cheaper than a failing baseline.** `ITER1` uses 3,732 ops vs `BASE57`'s 3,306 on
  H8; `BASE57` fails. The efficiency claim is against *capable* baselines, stated explicitly.
* **One host, one implementation, internal verification.** External replications: **0**. The
  independent verifier is internal to this repository and re-implements the DSL; it is not an
  external replication.
* **Attempt 1 invalidated.** The first frozen run crashed on a missing shifted-family key in the
  runner. The old prereg and timestamp are preserved in `ATTEMPT1_INVALID/`; no held rows were
  produced before the crash. The re-frozen prereg has a new SHA and the fixed code hash.
* **Status unchanged.** No AGI, RSI, or Level-E promotion is claimed.

## 9. Comparison with the previous generation

| | PRIM-28 (one-shot) | OOS-10 (chain promotion) | INV-2 (this study) |
|---|---|---|---|
| object | product of declared candidates | concatenated chain | product of validated terms |
| rounds | 1 | 3 (depth 16) | 2 (depth 12) |
| transfer tested | no | unseen pairings at gen 2 | unseen pairings, shift, **addition**, boundary |
| selection control | none | gate ablation | RAND1, RAND2, FLAT_CM, label shuffle |
| charged compute | 119k (12 discovery tasks) | 16.8M | 113.8M (1,088 rows, 32+16 seeds) |
| external replication | 0 | 0 | 0 |

The studies use different task families and are not directly comparable. INV-2 adds the
representation-level recursion and the transfer/boundary tests; it does not supersede OOS-10's
chain-depth result.

## 10. Gate status

* **C (compositional discovery): PASS (bounded)** — second-generation terms, depth 12, unseen
  pairings, operator transfer.
* **D (composition-preserving selection): PASS/PARTIAL** — validated selection is causal;
  still a restricted, hand-shaped search over products.
* **E (superior selection): PASS (bounded)** — `ITER2` dominates `BASE57`, `ITER1`, `FLAT2`,
  `QUAD57` on depth 12; `TRIPLE1` is the honest exception (same capability, 28.6× cost).
* **G (capability per compute): PASS (bounded)** — 0.011×/0.024× on depth 8, 0.035× on depth 12
  vs the strongest capable nonrecursive baseline.
* **I (third-order): FAIL/PARTIAL** — unchanged. This is second-order representation growth.
* **O (external): FAIL (0)** — unchanged.

## 11. Exact next objective — RSI-INV-3

The sharpest unresolved limitation is **the boundary**: the retained pool cannot recombine
shared factors into an unseen term (`N8`), and the fallback is the full unselected closure
(`FLAT2`), which is 90× more expensive on depth 8. The next study should test:

1. **Residual-guided term synthesis at the boundary.** When no pair of retained terms fits,
   diagnose the residual factor multiset and propose the missing term instead of falling back
   to the flat closure. Preregistered prediction: it recovers `N8` at ≤5× `ITER2` ops and
   ≤0.05× `FLAT2` ops, with 0 solves on the non-multiplicative controls.
2. **Third promotion round (weight 16/24).** Does the linear-in-rounds cost growth continue, and
   does `TRIPLE1`-style deeper search remain only ~30× more expensive or does the gap widen?
3. **Strategic forgetting.** Remove `F1/F2/F3` once their products are retained; measure the
   re-promotion cost and whether depth-12 capability survives. Prediction: removing the
   intermediates is safe for H12 but breaks H8; the pool needs a coverage rule, not a recency
   rule.
4. **Stream learning.** Learn the pool from one pass over a task stream instead of two separate
   dev families; test whether the same terms emerge and whether selection drifts.
5. **External reproduction kit.** A self-contained, CAIN-import-free script for INV-2, with
   pinned seeds and expected outputs. External replication remains 0 until a third party
   actually runs it.

## 12. Evidence and verification

* Prereg `INV2_PREREGISTRATION.json` (+ `.tsq`/`.tsr`, RFC-3161) · pilot `INV2_PILOT.json` ·
  results `INV2_RESULTS.json` (1,088 raw rows) · tasks `INV2_TASKS.json` · paired stats
  `INV2_STATS_PAIRED.json` · falsification `INV2_FALSIFICATION.json`.
* `verify_inv2_offline.py` (zero CAIN imports) re-implements the DSL, declared basis, both
  invention rounds, all ten arms and the task generator; it replays **1,088/1,088** rows,
  checks task exports, recomputes aggregates, flags, verdict and paired statistics, and
  confirms 0/323 false positives: **`INV2 VERIFIED`**.
* Compute: **113,787,830** charged primitive applications (invention 9,252; search
  113,778,578), under the 400M cap; **0** model calls.
* Seal: RFC-6962 Merkle root + internal Ed25519 (see `MERKLE_MANIFEST.json`,
  `PUBLICATION_LOG.json`). The seal proves integrity of recorded evidence at sealing time, not
  scientific truth and not external review.
