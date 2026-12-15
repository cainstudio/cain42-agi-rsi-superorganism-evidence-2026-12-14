# RSI-HO-10P — THE SELECTION TARGET IS UNRELIABLE, NOT THE SELECTOR

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-10P-SELECTION-INSTRUMENT-POWER`
**Preregistration SHA-256:** `b9de423c7855ab7c…` (full value in `RSI_HO10P_PREREGISTRATION.json`)
**RFC-3161 timestamp:** verified (`https://timestamp.sectigo.com`)
**Primary verdict:** `SELECTION_TARGET_UNRELIABLE · TARGET_DEGENERATE_AT_SESOI`
**Integrity:** independent offline verifier **PASS** (all checks, including tamper test)

---

## 1. The question

HO-5 through HO-9 all failed the same way: a cheap *blind* selector recovered the
wrong architecture, and each cycle blamed the selector's model (complexity
penalty in HO-6, budget in HO-7, tie-break rules in HO-8, proxy features in
HO-9). Nobody had tested the instrument the selector is scored against.

Three competing causal explanations were preregistered and separated:

| Hypothesis | Prediction if true |
|---|---|
| **H_MEAS** — the selection *target* is noise | board rankings do not reproduce across independent task draws; exact Top-1 agreement is low; the top is a statistical tie |
| **H_MODEL** — the target is stable, the proxy is wrong | high test–retest rank correlation, but blind structural proxies still mis-rank |
| **H_FAMILY** — the board family is a bad proxy for deployment | board ranking does not correlate with the deployment-family ranking |

## 2. Design (frozen before any data)

* Two architecture pools: **P_A = the exact HO-8 pool** (10 architectures) and
  **P_B = a fresh 10-architecture distribution** never evaluated before.
* **96 task draws per architecture** (2,000,xxx seeds from a recorded drand
  beacon), each draw being one full HO-8 `oracle_one` computation
  (3 generations of V5 meta-discovery + one CRN evaluation).
  `board_run` reproduces `oracle_one` **bit-exactly** on solve rate, meta ops,
  levers and false positives (checked on 6 pairs before the run).
* **Cross-fitting:** 48 draws for the candidate board, 48 disjoint draws to
  define the reference target; both directions pooled.
* **Target:** practical-equivalence top tier at **δ = 0.03** (the lineage SESOI).
* **Deployment family:** the 5 untouched domains under the identical
  3-generation procedure, on 20 architectures × 24 draws.

## 3. Results

### 3.1 The ranking is real, but the winner is not

| Pool | test–retest Spearman ρ | permutation p | exact Top-1 agreement |
|---|---:|---:|---:|
| P_A (HO-8 pool) | **0.803** | 0.0078 | **0 / 2 folds** |
| P_B (fresh pool) | **0.702** | 0.0256 | **0 / 2 folds** |
| median | **0.752** | — | **0.0** |

Architecture *order* is reproducible (ρ≈0.75, p<0.03). The *identity of the
best* flips in **every fold of every pool**. The quantity HO-5…HO-9 required
their selectors to match is a coin toss among near-equivalent architectures.

### 3.2 The top is statistically degenerate

| Pool | top-tier size (δ=0.03) | chance Top-1 | chance tier hit |
|---|---:|---:|---:|
| P_A | 8 / 10 and 7 / 10 | 0.10 | 0.75 |
| P_B | 7 / 10 and 6 / 10 | 0.10 | 0.65 |

Median top-tier size = **7 of 10**. Effective architecture diversity (identical
per-draw score trajectories) is 10/10 in P_A but **8/10 in P_B** — a nominal
10-architecture pool can contain behaviourally identical arms.

### 3.3 The board family is *not* the problem

| Contrast | Spearman ρ | permutation p |
|---|---:|---:|
| graded board vs 5-domain deployment, 20 architectures | **0.841** | <0.001 |
| P_A only | 0.784 | 0.0097 |
| P_B only | 0.870 | 0.0021 |

The graded family ranks architectures the way the deployment family does.
**H_FAMILY is rejected for expressible families.** (This does not rescue
inexpressible families: a separate concurrent probe found graph/dynamic
families floor at 0 levers for every architecture, which is a representation
limit, not a ranking signal.)

### 3.4 Exact Top-1 identification never leaves chance

Measured board cost and success (P_A; P_B is the same shape):

| draws/arch | runs | mean measured ops | P(tier hit) | chance-corrected skill | **P(exact Top-1)** |
|---:|---:|---:|---:|---:|---:|
| 4 | 40 | 140,745 | 0.960 | 0.80 | **0.100** |
| 8 | 80 | 281,489 | 0.980 | 0.90 | **0.136** |
| 16 | 160 | 562,978 | 0.969 | 0.84 | **0.123** |
| 24 | 240 | 844,468 | 0.986 | 0.93 | **0.143** |
| 32 | 320 | 1,125,957 | 0.993 | 0.96 | **0.156** |

Chance for exact Top-1 is 0.10. Even at **320 evaluation runs and 1.13 M
measured operations**, exact identification is **0.156** — statistically
indistinguishable from guessing one of ten. Tier identification, by contrast,
is easy (skill 0.80–0.96 at every budget).

This is the decisive result: **the HO-5…HO-9 exact-Top-1 gate was testing
noise, and no amount of board compute fixes it.**

**Addendum (post-hoc discriminator, see `RSI_HO10P_ADDENDUM_LOCAL_TIER.md`).**
The obvious alternative — that the tier is a small-sample artifact — was tested
directly. It is false: the *local* tier size grows monotonically with board size
(1.9 → 7.2 of 10 and converging to the full-sample value) precisely because the
board maximum falls from ~0.40 to ~0.336 as the winner's curse is removed. The
equivalence class is real at δ=0.03, and more evaluation makes it *more* visible.
The relationship P(exact Top-1) ≈ 1/n is therefore a consequence of a real
n-member class, not of insufficient resolution.

### 3.5 Allocation does not help

Successive halving (η=2) at matched total runs versus a uniform board:

| Pool | SH(3/round, 51 runs) − uniform(m=5, 50 runs) | SH(4/round, 68 runs) − uniform(m=7, 70 runs) |
|---|---:|---:|
| P_A | **−0.026** | **−0.034** |
| P_B | +0.023 | −0.016 |

No contrast is significant; three of four are negative. When arms are
behaviourally near-identical, there is no early signal to exploit, so racing
buys nothing.

## 4. Adjudication

| Hypothesis | Verdict | Evidence |
|---|---|---|
| **H_MEAS** | **SUPPORTED** | ρ=0.75 but 0/4 Top-1 agreement; median tier 7/10; exact Top-1 at chance up to 1.13 M ops |
| H_MODEL | not needed / not supported as the primary cause | the ranking is reliable, so the target was not stable enough for any model to match |
| H_FAMILY | **REJECTED** (expressible families) | cross-family ρ=0.841, p<0.001 |
| Allocation (racing) | **REJECTED** | no gain at matched runs; 3/4 contrasts negative |

## 5. What this changes

1. **HO-6's "selection-objective failure"** (specialist selected, Q1 better) is
   re-explained: the specialist was inside the noise band; the penalty that
   "fixed" it was fitting noise, not structure.
2. **HO-7's budget-3500 selector** and **HO-7's amortization boundary
   (N≈639)** are re-interpreted: they compute the break-even for a selector
   that, on this evidence, cannot identify the exact best at any affordable
   board size. The break-even is not a real economic horizon.
3. **HO-8's graded tie-break failure** is explained exactly: R9 0.3542 vs five
   architectures at 0.3281 is a 0.026 gap inside a 7-of-10 equivalence class.
4. **The correct target is the equivalence class, not the identity**, and the
   correct consequent question is *which member of the class is cheapest* —
   tested out-of-sample in the companion study RSI-HO-11.

No claim is upgraded. RSI remains EXPERIMENTAL; AGI and Level E remain NOT
ESTABLISHED. This study adds a *negative* result that constrains the whole
selection line.

## 6. Measured compute (not nominal)

| Item | Runs | Measured ops |
|---|---:|---:|
| Board matrix (20 archs × 96 draws) | 1,920 | 60,542,770 |
| Deployment matrix (20 archs × 24 draws) | 480 | 13,053,872 |
| **Total** | **2,400** | **73,596,642** |

Wall time 346 s on 6 workers. Every run's ops are the engine's own counters;
`board_ops == meta_ops + eval_ops` was verified for all 1,920 board runs.

## 7. Limitations

* Constructed Z/257-style microcosm; the graded family is not a general domain.
* The reference target itself is estimated (48 draws/half); δ=0.03 and the
  7-of-10 tier are properties of *this* substrate.
* Cross-family validity was measured on the 5-domain deployment family only.
* The concurrent namespace collision (two loops both numbering themselves
  HO-9) is recorded in `CAIN42_RSI_HO9_2026-12-12/INTEGRITY_INCIDENT_HO9.json`;
  the affected preregistration was recovered byte-exactly (hash restored), but
  its original RFC-3161 token was lost.
* External replication: **0**.

## 8. Next objective

The instrument is now calibrated. The binding constraint is no longer the
selector; it is that **the architecture space produces a broad equivalence
class with little behavioural spread**. The next experiment must therefore be
*diversity-first*: construct architecture pools whose pairwise capability
differences are provably above the SESOI before any selection is attempted, and
then test whether selection becomes informative. The companion study
RSI-HO-11 tests the one immediately actionable consequence — picking the
measured-cheapest member of the equivalence class at matched capability.

## 9. Evidence index

* `RSI_HO10P_PREREGISTRATION.json` / `.tsr` — frozen design, timestamped
* `RSI_HO10P_RESULTS.json` — raw score and ops matrices + all analyses
* `verify_ho10p_offline.py` — independent verifier (no CAIN imports)
* `cain/ho10_power/board_power.py` — board instrument (bit-exact vs `oracle_one`)
* `cain/ho10_power/phase_ho10_instrument_power.py` — collection + analysis

## 10. Evidence scope and co-tenancy

This directory was shared, during execution, with other concurrently running
research loops. **Only the files listed in `MERKLE_MANIFEST.json` are part of
this study's sealed evidence**, and its Merkle root and Ed25519 signature cover
exactly that set. Any other file present in the directory belongs to a
different study and is not covered by this seal.

Sealed set: preregistration + RFC-3161 tokens, results matrix, this report,
the standalone verifier, and the engine-replay script.
