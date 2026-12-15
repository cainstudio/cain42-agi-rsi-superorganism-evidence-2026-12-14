# RSI-V8-GATE-K — the SO-4 successor does not transfer to unseen families

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-V8-GATE-K-UNSEEN-TRANSFER` · **Prereg SHA-256:** `a049fe328c206fb0…` (RFC-3161 verified, frozen before execution)
**Verdict:** **`FAMILY_SPECIFIC`** — GATE ✅, H1 ❌, H2 ❌, H3 ❌, H4 ✅, H5 ✅
**External replications:** 0

## Why this study

SO-4 reported that the successor improver (V5+V6) beats the predecessor from identical
empty starts: P1 **+0.2545 / +0.3045** on the 5-family held-out benchmark, with a
compositional gain (P3) of +0.0818/+0.1045. That benchmark is authored by the same team
and contains the **window/segment** families for which V5/V6 were invented. V8 Gate K asks
whether the advantage transfers to *unfamiliar* problem structures. If it does not, the
successor claim is bounded to the family that produced it.

## Frozen design

**Unseen set (deterministic rule, no outcome selection).** Exclude every ID used by SO-2
discovery, SO-2 probes, the newbench held-out set, and the newbench dev specs; then take
the first 3 lexicographic IDs in each of the domains graph, algebraic, dynamic,
sequential:

`grp_bfs_dist, grp_cc_max_val, grp_cc_min_id, alg_alt_sum, alg_horner_poly, alg_mod_prod,
dyn_cusum_pos, dyn_debounce_k, dyn_ewma_track, seq_count_cross_k, seq_kadane_max,
seq_longest_nondec`

**Arms (SO-4's, unchanged):** `FULL_RECURSIVE_META_V3` (successor), `FIRST_ORDER_STATIC_V3`
(predecessor), `NO_V5_EVOLUTION` (mechanism ablation), `COMPUTE_MATCHED_SEARCH_CONTROL`.
12 fresh beacon seeds; 5 generations; per-task budget **300 ops** (the standard 1200-op
budget puts every arm at ceiling; 300 preserves headroom). Zero false positives required.

A non-sealed smoke probe (2 seeds, 4 hand-picked unseen tasks) found the successor at
ceiling at 1200 ops and 0.667 vs predecessor 0.708 at 300; it is disclosed in the prereg.

## Result (12 seeds × 4 arms = 48 runs)

| arm | mean final solve on 12 unseen tasks | mean ops | FP |
|---|---:|---:|---:|
| **Successor (FULL)** | **0.7431** | 2,411.9 | 0 |
| Predecessor (FIRST_ORDER) | 0.7569 | 2,367.1 | 0 |
| NO_V5 (ablation) | 0.7431 | 2,369.3 | 0 |
| Compute-matched control | 0.7639 | 2,371.6 | 0 |

Paired over 12 seeds (successor minus comparison):

| contrast | mean Δ | W/L/T | one-sided p | 95% CI |
|---|---:|---:|---:|---:|
| Successor − Predecessor | **−0.0139** | 0/2/10 | 1.0 | [−0.0322, +0.0045] |
| Successor − NO_V5 | **0.0000** | 0/0/12 | 1.0 | [0, 0] |
| Successor − compute control | **−0.0208** | 0/3/9 | 1.0 | [−0.0422, +0.0005] |

* **GATE ✅** 48 runs, no errors, 0 FP, predecessor 0.7569 inside (0.05, 0.95).
* **H1 ❌** successor does not beat the predecessor; the point estimate is negative.
* **H2 ❌** the V5/V6 ablation is **exactly tied on 12/12 seeds** — the mechanisms that
  produced the SO-4 gain are **inert** on these families.
* **H3 ❌** the compute-matched control is at least as good.
* **H4 ✅** zero false positives. **H5 ✅** ops ratio 1.019 ≤ 1.10.
* **Verdict: `FAMILY_SPECIFIC`.**

## Interpretation

The SO-4 successor advantage is **family-specific**. On 12 task families outside the
window/segment/state set used to invent V5/V6, the successor is 1.4 points worse than the
predecessor (not significant; 10/12 ties), the V5/V6 mechanisms contribute **nothing**
(12/12 exact ties), and a compute-matched nonrecursive control is 2.1 points better. This
is consistent with the V4 unseen-domain result (0.192), the V7 Gate F/K failures, and the
campaign diagnosis that the bottleneck is search allocation and representation, not
primitive inventory.

It does **not** contradict SO-4's measured gain on its own benchmark. It bounds it: the
V5/V6 mechanisms solve window/segment tasks, and the successor architecture does not, by
itself, produce a general improvement.

## What this does not show

* It does not show the successor is worse in general; the unseen set is 12 constructed
  task families from the same generator library (`D`), not externally authored domains.
* Budget 300 was chosen to avoid the 1200-op ceiling; a different budget could change the
  ranking (at 600 the smoke probe tied; at 1200 all arms ceiling).
* Same host, same team, same day; **external replications: 0**. This is not an
  independent replication of SO-4 and does not replace one.

## Compute

48 runs × 5 generations × (6 discovery + 11 probe + 12 final evaluations) at 300 ops/task;
wall **154.5 s** on one host, 4 processes. No model calls. Cost is charged per run in the
raw rows.

## Next objective

The negative localises the missing capability: **the successor must be selected and
composed for the target structure, not inherited as a bundle**. The next experiment is
SO-6 (compositional schema synthesis from verified primitives on a genuinely unseen
family), preceded by an independent evaluator reimplementation (SO-7) so the compositional
endpoint is not scored only by the team's evaluator. A positive Gate-K result requires
externally authored families (Gate O), not another internal generator.

## Evidence

`RSI_V8_GATE_K_PREREGISTRATION.json/.tsq/.tsr` (frozen before execution; smoke disclosed) ·
`RSI_V8_GATE_K_RESULTS.json` (48 full run records) · `verify_gate_k_offline.py` (zero CAIN
imports; recomputes every mean, paired sign test, flag and verdict; checks the unseen-set
rule, seed/arm coverage, zero FP, and budget/generation constants; `VERIFY_LOG.txt` PASS) ·
code `cain/meta_evo_v3/phase_v8_unseen_transfer.py`.
