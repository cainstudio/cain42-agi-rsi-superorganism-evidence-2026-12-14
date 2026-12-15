# RSI-OOS-1 — construction outside the catalog, and primitives invented by compression

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-1` · **Prereg SHA-256:** `01d2599f…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`CONSTRUCTION_AND_LIBRARY_SUPPORTED`** — M1, H1–H5 pass
**Condition:** library transfer is **conditional on a represented motif**; unconditional use costs more overall (reported in §5)
**External replications: 0 · Model calls: 0**

## 1. Why this study

Every "invented" primitive in the prior line (INV-1..6, PRIM-2..7, CROSS-INV-1,
CROSS-DOM-1) was either selected from, or fitted inside, a finite candidate catalog supplied
by the experimenter. That is selection, not construction. Two questions had never been asked:

* **Q1** Can the process return a program that is in no supplied candidate list?
* **Q2** After solving development tasks, can it compress recurring sub-programs into a
  reusable vocabulary and search cheaper on fresh tasks — versus a random vocabulary of the
  same size, and without harming a task from an unseen motif?

## 2. Design

Typed DSL `list[int] -> int`: 13 atoms, 12 unary list transforms, 5 binary operators over a
6-atom subset. Target space 4,201 expressions; depth-1 catalog 169 expressions.

Latent motif families (fixed 2-stage chains):

| motif | chain | role |
|---|---|---|
| M1 | `win3_sum ∘ diff1` | development |
| M2 | `sign ∘ abs_diff1` | development |
| M3 | `mod3 ∘ prefix_sum` | development |
| M4 | `parity_mask ∘ sort_asc` | **unseen in development** |

Targets are `A(motif(x))` or `B(A1(x), A2(u(x)))`. Targets were filtered at construction time
so **no depth-1 expression matches the visible examples** (`OOS1_TASKS.json`; re-checked by
the verifier on all 96 tasks).

Search (sound, no approximate dedup): meet-in-the-middle over unary chains; each chain is
evaluated once per example and shared across all atoms. Ops are charged per primitive
application per example. MDL order: shorter chains first, then declared name order.

Arms: `CATALOG` (depth-1 only), `SYNTH` (depth-3 grammar), `SYNTH_LIB` (plus motifs learned
from solved dev tasks: frequency ≥3, top 3), `SYNTH_RLIB` (plus a random 2-stage library of
equal size), `RANDOM_SEARCH` (uniform sampling at SYNTH-matched ops), `ENGINE` (v4 engine,
all 10 levers, 500 ops). Dev: 6 seeds. Held: **16 fresh drand seeds, 96 tasks**.

## 3. Result

| arm | solve | mean ops | vs SYNTH |
|---|---:|---:|---:|
| CATALOG | **0.000** | 2,366 | — |
| ENGINE (all levers, 500 ops) | **0.010** | 412 | — |
| RANDOM_SEARCH (matched ops) | 0.198 | 26,053 | 0.93× |
| **SYNTH** | **1.000** | **27,960** | 1.00× |
| SYNTH_LIB | 1.000 | 34,756 | 1.24× |
| SYNTH_RLIB | 1.000 | 39,734 | 1.42× |

Per-motif ops:

| motif | SYNTH | SYNTH_LIB | SYNTH_RLIB | LIB/SYNTH |
|---|---:|---:|---:|---:|
| M1 (promoted) | 7,190 | **897** | 11,716 | **0.125** |
| M2 (promoted) | 4,380 | **530** | 5,178 | **0.121** |
| M3 (promoted) | 14,494 | **2,053** | 20,883 | **0.142** |
| M4 (unseen) | 26,407 | 42,535 | 39,175 | 1.611 |

The learned library, from solved dev tasks only: `diff1+win3_sum` (9), `abs_diff1+sign` (7),
`prefix_sum+mod3` (4). It recovered exactly the three represented motifs. M4 was never
promoted.

* **M1 ✅** CATALOG solve 0/96: targets lie outside the depth-1 primitive space.
* **H1 ✅** SYNTH 96/96 (1.000 ≥ 0.95).
* **H2 ✅** on promoted motifs, LIB solve 1.000 = SYNTH and LIB 1,160 ≤ 0.75 × 8,688 ops →
  **0.134×**.
* **H3 ✅** on promoted motifs, LIB 1,160 < RLIB 12,592 ops (**0.092×**): the saving is due to
  the learned content, not to carrying any library.
* **H4 ✅** on unseen M4, LIB solve 1.000 = RLIB and LIB 42,535 ≤ 1.10 × 39,175 (**1.086×**).
* **H5 ✅** 308 accepted solutions, **0** hidden-wrong (FP 0.000).
* **Verdict: `CONSTRUCTION_AND_LIBRARY_SUPPORTED`.**

## 4. What the data establish

1. **Construction outside the catalog is real here.** The synthesizer returned a 2–3 node
   program for 96/96 targets that no depth-1 catalog expression (and almost no engine run:
   1/96) can express. Random sampling at matched compute solved 19.8%.
2. **Primitives can be invented by compression.** From 18 solved dev tasks, frequency
   counting over winning sub-programs recovered the three shared 2-stage motifs and made
   fresh tasks from those motifs **7.5× cheaper** (0.134×), with equal solve.
3. **The effect is specific.** A random library of equal size does not reproduce it
   (0.092× relative), and the unseen motif is not promoted.

## 5. The honest bound: unconditional libraries are a net cost

The preregistered H4 compares LIB to the equal-size random library, which isolates *content*.
It does **not** show the library is free. Absolute costs:

* **Unseen motif M4: 42,535 vs 26,407 ops = 1.61× SYNTH.** Carrying a vocabulary that does not
  contain the current motif enlarges the unary alphabet and delays the match. The 1.086× gap
  vs RLIB is search-order noise (name ordering), not a capability difference: solve is equal.
* **Binary tasks: 81,262 vs 57,643 ops = 1.41×.** The learned motifs are useless there, so the
  larger alphabet is pure overhead.
* **Overall: 34,756 vs 27,960 = 1.24× SYNTH.** The unconditional library is *more* expensive
  in aggregate.

So the correct statement is: **compression-derived primitives pay only when the current task
actually instantiates a learned motif.** Unconditional invocation fails the cost gate (E).
This is the same boundary INH-3 found for inherited primitives, now reproduced for invented
ones; the natural next test is conditional invocation (OOS-2).

## 6. What this does not show

* Not open-ended algorithm invention: the grammar is bounded (4,201 expressions) and targets
  are sampled from the same grammar.
* Not discovery of a new *class* of computation: the recovered vocabulary is a composition of
  supplied base operations.
* Not transfer to a different data type or a different grammar.
* **External replications: 0.** Everything here is one host, internal verification only.

## 7. Verification and compute

`verify_oos1_offline.py` (zero CAIN imports) re-implements the DSL and:
* checks the prereg hash, status line, external count and code hashes;
* re-checks the depth-1 exclusion on **all 96** stored tasks;
* **replays all 307 claimed solutions** (96 SYNTH, 96 LIB, 96 RLIB, 19 RANDOM) against the
  stored train/test/hidden examples — every one reproduces exactly;
* recomputes all aggregates, per-motif contrasts, flags and verdict;
* checks the promotion rule and that M4 was not promoted.

`VERIFY_LOG.txt`: **OOS1 VERIFIED**. The 1 ENGINE solve carries no program string and is
reported as non-replayable. Internal Ed25519 + RFC-6962 seal (integrity only).

Compute: 12,602,934 primitive applications on held tasks (CATALOG 227k, SYNTH 2.68M,
SYNTH_LIB 3.34M, SYNTH_RLIB 3.81M, RANDOM_SEARCH 2.50M, ENGINE 40k), plus 18 dev tasks for
library learning. 0 model calls.

## 8. Gate status

* **B (new primitives): PASS, bounded** — first vocabulary learned from solved experience
  rather than supplied by the experimenter.
* **C (compositional discovery): PASS, bounded** — unchanged from prior cycle.
* **D (composition-preserving selection): PARTIAL** — library is retained and reused, but only
  when the motif is represented; no conditional gate yet.
* **E (superior selection): FAIL** — unconditional library 1.24× base overall; 1.61× on
  unrepresented motifs.
* **G (capability per compute): PARTIAL/POSITIVE** — 0.134× on represented motifs vs 1.61× on
  unrepresented.
* **I (third-order): FAIL/PARTIAL** — unchanged (PRIM-5/7 null, PRIM-6 partial).
* **O (external replication): FAIL** — 0.

## 9. Exact next objective — OOS-2: conditional library invocation

The failure mode is precise: the library is valuable only when the current task instantiates a
learned motif, and expensive otherwise. OOS-2 should:

1. Add a **motif-recognition gate**: a cheap probe signature (a handful of inputs) that
   decides whether to engage the library, compared against always-on and always-off.
   Prediction: recover ≥80% of the 7.5× saving on promoted motifs while bounding the
   unrepresented-motif tax to ≤1.10× base.
2. **Library composition**: chain a learned primitive with a fresh one, and test whether
   depth-4 programs become reachable at depth-3 cost.
3. Keep the external reproduction count at 0; publish the OOS-1 task table and verifier as a
   self-contained package.

## 10. Evidence

`OOS1_PREREGISTRATION.json/.tsq/.tsr` · `OOS1_RESULTS.json` (576 raw rows) ·
`OOS1_TASKS.json` (96 tasks, deterministically regenerated from frozen seeds; no search) ·
`verify_oos1_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos1_open_synth.py`.
