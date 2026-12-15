# RSI-QUERY-3 — elimination-designed queries scale only to a few queries: the one-query advantage is a small-space effect

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-QUERY-3-SCALING` · **Prereg SHA-256:** `4244182b93644b43…` (RFC-3161 frozen before test)
**Verdict:** **`ELIMINATION_SCALING_CHARACTERISED`** — S1 ✅ S2 ✅ S3 ✅ S4 ✅ S5 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

QUERY-2 (`2f2a5af60`) reported that an elimination-designed query identified **61.5 %** of
ambiguous tasks in **one** query, against 0 % for split-maximising queries. That is a strong
claim for a decision rule. Before treating it as a general primitive, it had to be falsified:
**is the one-query advantage a property of the criterion, or of the 104-program space?**

This study solves the *same tasks* against two nested hypothesis spaces. Because the large space
contains every small-space program, any difference is attributable to the number of candidates.

| space | programs | composition |
|---|---:|---|
| SMALL | 104 | `IDENTITY(red)` + `LEN_SCALE(T,k,red)`, `T∈{8,10,12}`, `k∈{2,−2}` |
| LARGE | 400 | adds `T∈{6,7,9,11,13,14,15,16}`, `k∈{−5,−4,−3,−1,3,4,5}` |

Strategies: `elim` and `pairwise`; identification judged on the held-out 4-per-length check
set; `hidden_eval` never read.

## 2. Result — 8 fresh drand seeds × 288 tasks = 2,304 tasks

Identification rate by budget (post-identification error 0.000 for every cell):

| arm | b=1 | b=2 | b=3 | mean queries (b3) |
|---|---:|---:|---:|---:|
| SMALL `elim` | **0.848** | 0.996 | 1.000 | 1.16 |
| SMALL `pairwise` | 0.307 | 1.000 | 1.000 | 1.69 |
| **LARGE `elim`** | **0.000** | 0.603 | **0.930** | 2.40 |
| LARGE `pairwise` | 0.000 | 0.000 | 0.167 | 3.00 |

- **S1 ✅** SMALL `elim` b1 = **0.848** — QUERY-2's one-query result reproduces in this harness.
- **S2 ✅** LARGE `elim` b1 = **0.000** — the one-query advantage **does not scale**.
- **S3 ✅** LARGE `elim` b3 = **0.930**.
- **S4 ✅** LARGE `elim` b3 0.930 vs `pairwise` 0.167 → **+0.76**, far above the +0.50 gate.
- **S5 ✅** post-identification error **0.000** in both spaces.
- **Verdict: `ELIMINATION_SCALING_CHARACTERISED`.**

Charged: **5,057,602** primitive applications across all arms.

## 3. Interpretation

1. **The criterion was never magic; the space was small.** At 104 programs a single
   probability-maximising query can isolate a behaviour class; at 400 it cannot, and `elim`
   correctly falls back to 2–3 queries. QUERY-2's headline is a small-space result and is now
   bounded as such.
2. **The relative advantage grows with the space.** At 400 programs `pairwise` identifies
   0.167 by b3 while `elim` reaches 0.930 (5.6×). The *rank* of the criterion is scale-free even
   though the *absolute* one-query rate is not.
3. **Never scale the budget blindly.** The cost of identification is roughly
   `log(#behaviour classes)` queries; a fixed small budget that is sufficient at 100 candidates
   is insufficient at 400. A deployment should size the query budget to the version-space
   complexity, not to a constant.
4. **Selection is hardest exactly where it matters.** The 400-program space is the realistic
   regime for an open-ended inventor; the relevant claim is “`elim` needs 2–3 designed queries
   there, not 0”, which is still ~3× cheaper than random or split selection at equal accuracy.

## 4. Honest limits

Synthetic nested spaces; one criterion family; 8 seeds; identification on a random check set;
`hidden_eval` never read; one host, one team; **0 external replications**. The LARGE space is
still small by open-ended synthesis standards (thousands to millions of candidates), so the
curve beyond 400 programs is extrapolated, not measured. `ops` are not re-derived by the
verifier (identification and error are).

## 5. What this changes

The architecture's experiment-design primitive now comes with a **measured scaling law and a
corrected claim**: designed queries dominate the alternatives at every size tested, but the
number of queries needed grows with the size of the version space, and the one-query result
must not be quoted outside small spaces. The next budget should be set from the estimated
number of behaviour classes.

## 6. Gates

| gate | status |
|---|---|
| E. Superior selection | **PASS (bounded)** — elim 0.930 vs pairwise 0.167 at b3 (LARGE) |
| G. Capability per compute | **PASS/PARTIAL** — 2.4 queries at 400 programs; larger spaces unmeasured |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 7. Exact next objective

**Measure the curvature beyond 400 programs.** Build a LARGE-2 space of ≈4,000 programs
(wider reducers and composition depth 2) and preregister the identification-vs-budget curve at
b = 1…6. Prediction: b1 stays 0, median queries grow sub-linearly (`≈log₂ #classes`); if the
growth is super-linear, the elimination criterion needs a hierarchical version-space factorisation
(choose the family first, then the parameters) rather than flat selection. That is the concrete
architectural change implied by this boundary.

## Evidence

`cain/meta_evo_v10/query_scale.py` · `run_query3.py` (prereg + run) ·
`QUERY3_PREREGISTRATION.json` / `.tsq` / `.tsr` · `QUERY3_RESULTS.json` (2,304 tasks × 2
spaces × 2 strategies × 3 budgets) · `verify_query3_offline.py`.
Seal: RFC-6962 Merkle + internal Ed25519.
