# RSI-INH-1 — a stale inherited prior self-corrects, but the best battery is the worst teacher

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-INH-1-INHERITANCE-SHIFT` · **Prereg SHA-256:** `b9bc3481a17a3ecf…` (RFC-3161 frozen before execution)
**Verdict:** **`STALE_PRIOR_SELF_CORRECTS`** (GATE, H1–H5 ✅; H5b ❌ descriptive)
**External replications: 0 · Model calls: 0**

## Why this study

PGI-2/3/4 showed that the length profile of the evaluator's own counterexamples induces a
battery prior: short on family A, mid on HO-62's short-insufficient family, long on PGI-4's
long-error family. Every one of those studies induced the prior **from scratch on the target
family**. The higher-order question is what a successor does with a prior inherited from a
*different* band when the environment shifts. Does the inherited prior help, trap the
successor, or get overwritten by its own errors?

This is the first test in the thread of **selective inheritance and strategic forgetting**:
the inherited object is the previous generation's discovery (a length prior), and the
endpoint is whether the successor recovers the new band from its own experience.

## Design (frozen)

PGI-4's long-band threshold family, reused unchanged (base behaviour table = HO-62's 10,956
family-C programs; hybrids are wrong only on long inputs). 120 training tasks, **480 fresh
test tasks**, K = 16 probes, endpoint = rejection of the long-band near-miss set N.

* **Inherited prior:** PGI-3's sealed mid-heavy LEN prior (mean length 14.1).
* **Defaults during the harvest:** `SHORT16` (cold), `INHERIT_MID` (stale prior), `LONG16`
  (oracle band).
* **N own tasks:** 0, 2, 8, 16, 32, 120.
* At each cell, the successor harvests the lengths of truth inputs on which its accepted
  program was wrong, re-induces a prior, and is tested on the 480 fresh tasks.

## Result — rejection of N (mean over 480 tasks)

| N own tasks | cold SHORT | **inherited MID** | oracle LONG |
|---:|---:|---:|---:|
| 0 | 0.000 | **0.155** | 0.525 |
| 2 | 0.000 | 0.000 | 0.000 |
| 8 | 0.461 | 0.468 | 0.266 |
| 16 | 0.457 | **0.536** | 0.335 |
| 32 | 0.531 | **0.587** | 0.358 |
| 120 | 0.539 | 0.494 | 0.334 |
| fixed reference battery | 0.000 | 0.000 (MID) | **0.580** (LONG) |

* **H1 ✅** N=0: inherited mid prior **0.155** vs cold short **0.000**; b/c **271/0,
  p = 2.6e-82**. The stale prior carries real information about the new band.
* **H2 ✅ (narrow)** N=16: inherited **0.536** ≥ fixed LONG 0.580 − 0.05 = 0.530, by
  **0.0059**. By N=32 it is 0.587, at/above the fixed long battery.
* **H3 ✅** N=16: inherited 0.536 ≥ cold 0.457 − 0.02. No persistent negative transfer
  against the cold lineage.
* **H4 ✅** Long fraction of the inherited prior: **0.15 at N=0 → 0.86 at N=16**. The
  successor's own errors move the prior to the new band.
* **H5 ✅ (error starvation)** At N=16 the inherited lineage harvested **28** counterexamples
  from **8** wrong accepts, versus **37** from **9** for the cold lineage. The better default
  battery suppresses the errors that drive learning.
* **H5b ❌** N=32: inherited 0.587 vs the *long-default* lineage 0.358, difference 0.229.
  This is the same mechanism from the other side: the oracle-band default is a **worse
  teacher** than the stale/cold defaults because it makes fewer mistakes.

## What the data actually say

1. **Inheritance is informative but not free.** A prior from a different band supplies a
   starting hypothesis worth 0.155 rejection (vs 0.000 cold), but the successor must still
   overwrite it.
2. **Self-correction takes ~16 own tasks, and the margin is narrow.** At 16 tasks the
   inherited lineage is within the preregistered 5 pp band of the fixed long battery by
   0.006; at 32 tasks it is at/above it. This is a positive but fragile result, not a
   comfortable equivalence.
3. **The best acceptance battery is the worst teacher.** The oracle LONG default learns
   slowly (0.335 at N=16) because it accepts fewer wrong programs; the stale/cold defaults
   generate more wrong accepts and more counterexamples. The mechanism that improves
   acceptance can starve the mechanism that improves learning. This is a genuine tension
   for any self-improving system that uses its own errors as the learning signal.
4. **Small harvests can learn the wrong band.** At N=2 all three lineages induce a
   short-heavy prior (long fraction 0.00) and reject 0.000 of the long-band N. The first
   two tasks' accepted wrong programs happen to be wrong on short inputs outside the
   16-probe battery. By N=8 the prior has moved to the long band (long fraction 0.78–0.79).
   Harvest size is a reliability parameter, not a monotone good.
5. **More history is not better.** At N=120 the inherited lineage falls to 0.494, below its
   N=32 value (0.587), and its long fraction drops from 0.86 to 0.61. A cumulative
   histogram dilutes as old, off-band errors accumulate. **Strategic forgetting** — a
   windowed or decayed harvest — is the obvious next mechanism.

## Honest scope

Constructed threshold family (PGI-4); 480 test tasks on one host, one team; the endpoint is
rejection of a constructed near-miss set, not end-to-end `attempt_dsl` wrong accepts. The
inherited prior is PGI-3's family-C prior, not a prior produced by a previous generation of
the same lineage. H2's margin is 0.006 and the N-curve is non-monotone; the positive verdict
should be read as "self-correction is possible within 16–32 tasks," not "inheritance is
robust." **External replications: 0.** Status unchanged.

## Evidence

`RSI_INH1_PREREGISTRATION.json/.tsq/.tsr` (frozen before execution) · `RSI_INH1_RESULTS.json`
(10,080 rows, 18 induced priors, harvest records) · `verify_inh1_offline.py` (zero CAIN
imports; recomputes row coverage, battery invariants, every mean, exact sign tests, prior/
harvest consistency, flags and verdict; `VERIFY_LOG.txt` PASS) · code
`cain/prior_induction/inh1.py` (hash matches prereg) · wall 10.0 s.

## Next objective — INH-2

**Windowed inheritance (strategic forgetting).** Re-run the N-curve with a prior built from
the last W counterexamples (W = 8, 16, 32) instead of the full history, and test whether the
N=120 dilution disappears and the recovery margin at N=16 widens. Preregister the
prediction that W≈16 matches the N=32 best (0.587) while using only recent errors. Then move
the endpoint from rejection of N to end-to-end `attempt_dsl` wrong accepts, so inheritance is
priced in the real search rather than a constructed near-miss set.
