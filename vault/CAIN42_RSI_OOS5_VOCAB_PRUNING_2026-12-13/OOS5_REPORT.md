# RSI-OOS-5 — vocabulary pruning has 18% headroom, but correct usage detection consumes it

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-5` · **Prereg SHA-256:** `6941abd2…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`NOT_SUPPORTED`** — F1 ✅ F2 ❌ F3 ✅ F4 ❌ F5 ❌ F6 ✅
**External replications: 0 · Model calls: 0**

> Two earlier executions are preserved and **not counted**: attempt 1 used the winning program
> string as the usage signal and lost tasks solved by equivalent shortcuts; attempt 2's probe
> passed a name string where a function was required, so usage was noise. Both are documented
> under `ATTEMPT1_PROGRAM_STRING_USAGE/` and `ATTEMPT2_PROBE_BUG/`. This report is the corrected
> third execution with fresh drand seeds.

## 1. Question

OOS-4 made discovered compositions into primitives. Promotion is unbounded: every composite
stays in the alphabet and taxes searches where it is irrelevant. **Should never-used promoted
primitives be forgotten, and can a cheap usage signal recover the oracle alphabet without
losing capability?**

Concurrent PRIM-11/12/14/15 study forgetting of the *fitter order*; this study forgets whole
*library entries*.

## 2. Design

Libraries A (`win3_sum∘diff1`, `square∘prefix_sum`) and B (`mod3∘prefix_sum`, `diff1∘square`)
are learned from disjoint dev sets. Four composites are promoted from the 2×2 pairs:
`C11 = B1∘A1`, `C12 = B2∘A1`, `C21 = B1∘A2`, `C22 = B2∘A2`. The held stream needs only C11
and C22; C12/C21 are distractors.

Stream per seed (8 tasks): `C11, A1, C22, B1, U, bin, C11, C22`. Tasks 5–8 are post-warm-up.

Arms: `BASE`; `KEEP_ALL` (A+B+4 composites); `ORACLE` (A+B+{C11,C22} only); `USAGE` (all four,
then after the 4-task warm-up drop composites whose 2-example applicability probe
`A(c(x))`/`A(u(c(x)))` never matched).

## 3. Result

| window | BASE | KEEP_ALL | ORACLE | USAGE |
|---|---:|---:|---:|---:|
| post 5–8 solve | 0.521 | 1.000 | 1.000 | **1.000** |
| post 5–8 ops | 66,522 | 64,062 | **52,558** | **60,389** |
| C tasks solve | 0.021 | 1.000 | 1.000 | **1.000** |
| C tasks ops | 91,705 | 26,155 | 21,018 | 25,817 |
| overall solve | 0.510 | 1.000 | 1.000 | **1.000** |
| overall ops | 59,769 | 39,081 | **32,046** | **37,773** |

* **F1 ✅** KEEP_ALL post 64,062 ≥ 1.10 × ORACLE 52,558 → **1.219×**: the unused-composite tax
  is real.
* **F2 ❌** USAGE post 60,389 > 0.90 × 64,062 = 57,656 → **0.943×**.
* **F3 ✅** C tasks solve 1.000; USAGE 25,817 ≤ 1.10 × 26,155 → **0.987×**.
* **F4 ❌** USAGE post 60,389 > 1.10 × 52,558 = 57,814 → **1.149×**.
* **F5 ❌** USAGE overall 37,773 > 0.95 × 39,081 = 37,127 → **0.967×**.
* **F6 ✅** 0/337 accepted solutions hidden-wrong.
* **Verdict: `NOT_SUPPORTED`.**

## 4. Why it failed, precisely

The *oracle* alphabet saves **18%** (post 52,558 vs 64,062; overall 32,046 vs 39,081). The
failure is **detection**, not potential:

* A 2-example applicability probe costs roughly 0.5–1.3k ops per warm-up task (it exits early
  when a composite matches), and
* it still admits **false positives**: with small integer outputs, a distractor composite can
  match two examples by chance. Those seeds kept a distractor (post vocab 19–20 instead of
  18), which is what pushes USAGE 7.8k above ORACLE post-warm-up.

So the net is 0.943× post (gate 0.90) and 0.967× overall (gate 0.95): real but below the
preregistered savings. A stricter probe would remove the false positives but add more cost; at
this alphabet size the two effects trade off.

## 5. What the data establish

1. **The forgetting problem is real and quantified:** two unused composites tax the post-warm-up
   stream by 21.9%.
2. **The upper bound on pruning is 18%** (oracle), so the mechanism has headroom.
3. **Cheap applicability detection is the bottleneck.** Solving it with a 2-example probe
   captures only ~5.7% post and ~3.3% overall — and retains capability (C solve 1.000, ops
   0.987× KEEP_ALL).
4. **This mirrors the concurrent fitter-order results:** the optimal forgetting policy depends
   on how cheaply staleness can be detected, not on forgetting in the abstract.

## 6. Honest bounds

* Constructed 8-task stream; 12 seeds; one host; C12/C21 are designed distractors.
* The probe is a restricted applicability test, not a learned usage model.
* C tasks are not guaranteed composite-only: BASE solves 2.1% by coincidence, so the C
  measurement is a near-ceiling, not a strict necessity test.
* **External replications: 0.**

## 7. Verification and compute

`verify_oos5_offline.py` (zero CAIN imports) re-implements the DSL and the 2-example probe,
checks the prereg hash/status/external count/code hashes, the 12×8 task table, **simulates the
sequential USAGE policy and checks every recorded vocabulary size**, replays all 337 accepted
solutions (0 hidden-wrong), and recomputes aggregates, the post-warm-up window, flags and
verdict: **OOS5 VERIFIED**.

Compute: **16,192,188** charged primitive applications (BASE 5.74M, KEEP_ALL 3.75M, ORACLE
3.08M, USAGE 3.63M); 0 model calls.

## 8. Gate status

* **D/E (selection/efficiency): negative evidence** — vocabulary pruning is not a net win at
  this detection cost; capability is preserved.
* **C:** unchanged. **G:** the oracle bound (18%) remains unrealised.
* **I:** FAIL/PARTIAL (unchanged). **O:** FAIL (0 external).

## 9. Exact next objective — OOS-6: free provenance and amortised usage

The failure names the fix: usage must be observed **without a separate probe**.

1. **In-search provenance:** mark a composite as used when any composite-containing candidate
   matches the training data during the ordinary search (no extra evaluations), ordering
   composite chains first so shortcuts cannot hide them.
2. **Amortised decayed usage:** on a longer stream (≥32 tasks), decay usage rather than pruning
   at a fixed boundary, and test whether stale entries can be dropped with a bounded
   re-promotion cost.
3. Prediction: provenance+decay captures ≥15% net post-warm-up (≤0.88× KEEP_ALL) with no C-task
   loss and no retained distractors.
4. External stays 0; package OOS-1..5 as a reproduction kit.

## 10. Evidence

`OOS5_PREREGISTRATION.json/.tsq/.tsr` · `OOS5_RESULTS.json` (384 raw rows, per-row vocab sizes) ·
`OOS5_TASKS.json` (run-dumped streams) · `verify_oos5_offline.py` + `VERIFY_LOG.txt` ·
`ATTEMPT1_PROGRAM_STRING_USAGE/`, `ATTEMPT2_PROBE_BUG/` (not counted) · code
`cain/meta_evo_v10/oos5_vocabulary_pruning.py`.
