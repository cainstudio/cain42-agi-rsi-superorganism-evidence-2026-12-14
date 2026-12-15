# RSI-ABSTAIN-1 — version-space disagreement turns silent induction failures into abstentions

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-ABSTAIN-1-VERSION-SPACE` · **Prereg SHA-256:** `71f16be5f42e6eeb…` (RFC-3161 frozen before test seeds)
**Verdict:** **`CALIBRATED_ABSTENTION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

Every synthesis study in the V8 line commits to the induced program as soon as it is
consistent with the visible examples. When the visible data **underdetermine** the target —
for example, every training list is shorter than a length gate that will fire at deployment —
many structurally different programs fit the visible data perfectly and diverge only on inputs
the system has not seen. Committing to the simplest one is a **silent** failure: the system
reports a solution and is wrong on hidden evaluation.

The program had no mechanism for "I do not have enough evidence". This study adds one and
tests whether it is calibrated: **keep the whole version space, and abstain when two consistent
programs disagree on unlabeled probes.**

## 2. Mechanism

Hypothesis space (104 programs), exactly the INV-1 primitive plus its ungated special case:

| class | form | count |
|---|---|---:|
| `IDENTITY(red)` | `red(x)` | 4 |
| `LEN_SCALE(T,k,red)` | `red(x)` if `len(x) < T` else `red([k·v])`, `T∈{6,8,10,12,16}`, `k∈{-3,-2,-1,2,3}` | 100 |

Ambiguity is **natural, not injected**: every `LEN_SCALE` with `T` above the longest visible
list is behaviourally identical to `IDENTITY` on the visible data.

Tasks: true `LEN_SCALE(T*,k*,red*)`, `T*∈{8,10,12}`, `k*∈{2,−2}`, four reducers.
- **AMBIGUOUS** — visible lists all shorter than `T*`, so the gate is never exercised.
- **IDENTIFIABLE** — visible lists span `T*`.
- Hidden lists are always `≥ T*`. Probes are unlabeled inputs over lengths 1…2T*+6.

Arms: `COMMIT_OCCAM` (simplest consistent), `COMMIT_VAL` (best on a labelled val split from
the *same short distribution*), `ABSTAIN` (abstain iff >1 behaviour on probes),
`ABSTAIN_SYN` (abstain iff >1 consistent candidate), `MAJORITY` (modal behaviour across
consistent programs), `QUERY_1` (reveal one label at the most-disagreeing probe), `ORACLE`.

## 3. Result — 8 fresh drand seeds × 48 tasks = 384 tasks

| arm | coverage | selective error | unsafe commits |
|---|---:|---:|---:|
| COMMIT_OCCAM | 1.000 | **0.510** | **196** |
| COMMIT_VAL | 1.000 | 0.508 | 195 |
| **ABSTAIN** | **0.346** | **0.000** | **0** |
| ABSTAIN_SYN | 0.263 | 0.000 | 0 |
| MAJORITY | 1.000 | 0.510 | 196 |
| QUERY_1 | 1.000 | 0.073 | 28 |
| ORACLE | 1.000 | 0.000 | 0 |

Split by task class:

| class | COMMIT_OCCAM err | COMMIT_VAL err | ABSTAIN cov / err |
|---|---:|---:|---:|
| AMBIGUOUS (n=192) | **1.000** | **1.000** | 0.000 / 0.000 |
| IDENTIFIABLE (n=192) | 0.021 | 0.016 | 0.693 / 0.000 |

- **H1 ✅** under Occam, every ambiguous task is a silent error (1.000).
- **H2 ✅** `ABSTAIN` has **0.000** selective error at 0.346 coverage (per-seed coverage
  0.333–0.375).
- **H3 ✅** irregular accuracy is *not* a safety signal: `COMMIT_VAL` still makes 195 unsafe
  commits; `ABSTAIN` makes 0.
- **H4 ✅** **error recall 1.000** — every one of the 196 commit errors is abstained on.
- **H5 ✅** `MAJORITY` (voting among consistent programs) makes 1.000 error on ambiguous tasks:
  disagreement tells you *that* you are unsure, not *which* program is right.
- **H6 ✅** one labelled longer example resolves 59.9 % of ambiguous tasks (error 0.146); a
  single query is insufficient.

Charged: **207,816** primitive applications. `hidden_eval` is never read by fitting, committing
or abstaining.

## 4. Interpretation

1. **The failure is real and fully silent.** Occam and validation-split commitment fail on
   *every* underdetermined task while reporting confidence. This is the same class of failure
   as the 1.06 % false accepts in OOS-2, but at the scale where underdetermination is total.
2. **Agreement is a better safety statistic than accuracy.** Validation accuracy on the visible
   distribution cannot separate hypotheses that agree there by construction; behaviour on
   unlabeled probes can. That is a genuinely different acceptance criterion from every
   threshold rule in PRIM-5/6.
3. **Disagreement supports abstention, not selection.** The majority vote is as wrong as
   Occam. The correct use of a version space under ambiguity is to decline, not to pick.
4. **The safety is bought with coverage, not accuracy.** Abstention commits on 34.6 % of tasks
   with zero error; the remaining 65.4 % include all genuinely underdetermined tasks plus some
   over-conservative ones (probe lengths far outside deployment). A deployment-restricted probe
   range would raise coverage — the honest open direction.

## 5. Honest limits

Constructed distribution with two regimes; one 104-program space; probes are random inputs at
each length, not a curated query set; 8 seeds; one host, one team; **0 external replications**.
The mechanism is a decision to abstain, not a solution method, and it does not create
information. It does not address *how* to obtain longer examples; `QUERY_1` only quantifies
their value. Coverage is low by construction and the probe range is deliberately wide.

## 6. What this changes in the architecture

A synthesis result is no longer a bare program. It is now a pair *(program or abstention,
version-space certificate)*. Every downstream consumer — selector, gate, meta-level — can
distinguish "solved" from "cannot decide", which no prior V8 study could. This is a
prerequisite for trustworthy autonomous experimentation: a system that cannot say "unknown"
will silently bank false discoveries.

## 7. Gates

| gate | status |
|---|---|
| D. Composition-preserving selection | unchanged |
| E. Superior selection | **PASS (bounded)** — 0 unsafe commits vs 196, at 0.346 coverage |
| G. Capability per compute | **PARTIAL** — abstention is cheap, coverage is the cost |
| I. Third-order | unchanged (FAIL/PARTIAL) |
| O. External replication | **FAIL (0)** |

## 8. Exact next objective

**Raise coverage without losing safety.** Preregister a deployment-aware probe policy: probe
only lengths inside a declared operating range inferred from the visible length distribution
(e.g. `[0, 3·max_visible_len]`), and test whether coverage rises above 0.60 while selective
error stays ≤ 0.02 on fresh seeds. If coverage cannot rise without errors, the wide-range
probe is the price of safety and that is the reported bound.

## Evidence

`cain/meta_evo_v10/abstain_version_space.py` (mechanism) · `run_abstain1.py` (prereg + run) ·
`ABSTAIN1_PREREGISTRATION.json` / `.tsq` / `.tsr` · `ABSTAIN1_RESULTS.json` (384 rows) ·
`verify_abstain1_offline.py` → **ABSTAIN1 VERIFIED** (zero-CAIN re-implementation).
Seal: RFC-6962 Merkle + internal Ed25519.
