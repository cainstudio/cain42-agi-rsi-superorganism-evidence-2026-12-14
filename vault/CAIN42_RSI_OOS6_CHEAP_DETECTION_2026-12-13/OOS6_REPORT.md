# RSI-OOS-6 — neither free provenance nor staged probing captures the pruning headroom

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-6` · **Prereg SHA-256:** `762fdf6f…` (RFC-3161 frozen after pilot calibration, before held seeds)
**Verdict:** **`NOT_SUPPORTED`** — H1 ✅ H2–H7 ❌
**External replications: 0 · Model calls: 0**

## 1. Question

OOS-5 verified that two unused promoted composites tax a stream by 21.9% and that the oracle
alphabet saves 18%, but a uniform 2-example probe consumed the saving. PRIM-18 concurrently
found verification cost is the bottleneck of structure exploitation. Can a better detector
capture the headroom?

* **PROV** — free in-search provenance: during the ordinary search, mark a composite used when
  any composite-containing candidate matches the training data. Zero extra evaluations.
* **STAGED** — 1 example to propose a composite, 4 held examples to confirm.

## 2. Design

Stream per seed (12): `C11, A1, C22, B1, U, bin, C11, C22, A2, B2, C11, C22`. Tasks 1–4 are
warm-up; pruning at task 5. Only C11/C22 are needed; C12/C21 are promoted distractors.
Arms: BASE, KEEP_ALL, ORACLE (A+B+{C11,C22}), PROV, STAGED. 12 fresh seeds.

**Pilot-to-confirmatory reversal (disclosed):** on 3 pilot seeds PROV pruned perfectly
(post = ORACLE), so the prereg was frozen with PROV primary and STAGED the charged control.
On the 12 held seeds PROV over-pruned in several seeds. The reversal is reported, not hidden.

## 3. Result

| window | BASE | KEEP_ALL | ORACLE | PROV | STAGED |
|---|---:|---:|---:|---:|---:|
| post 5–12 solve | 0.452 | 1.000 | 1.000 | **0.952** | **1.000** |
| post 5–12 ops | 66,352 | 35,083 | **29,589** | 35,409 | 31,768 |
| C tasks solve | 0.056 | 1.000 | 1.000 | **0.944** | **1.000** |
| C tasks ops | 89,521 | 28,019 | 23,500 | 31,915 | 26,498 |
| overall ops | 57,574 | 31,045 | **25,846** | 29,966 | 28,517 |

* **H1 ✅** tax: KEEP_ALL 35,083 ≥ 1.10 × ORACLE 29,589 → **1.186×**.
* **H2 ❌** PROV post 35,409 > 0.90 × 35,083 = 31,575 (1.009×) and solve 0.952 < 1.000.
* **H3 ❌** PROV 1.197× ORACLE.
* **H4 ❌** C tasks PROV solve 0.944 < 0.95.
* **H5 ❌** PROV overall 0.965× KEEP_ALL (passes the 0.95 cost bar) but solve 0.972 < 1.000.
* **H6 ❌** PROV 1.115× STAGED post and lower solve.
* **H7 ❌** 13/648 accepted solutions hidden-wrong = **2.006%** > 2%.
* **Verdict: `NOT_SUPPORTED`.**

STAGED is accurate (C solve 1.000) and lands at **0.9055× KEEP_ALL** post — missing the 0.90
gate by 0.55 pp — while passing the ≤1.10× ORACLE bound (1.0736×).

## 4. What the failures teach

1. **Free provenance is incomplete.** Marking depends on search order: if a shortcut is found
   before the composite-containing candidate is ever evaluated, the composite is never marked
   and is pruned. Some seeds ended with vocabulary 17 instead of 18, and later C tasks failed
   (C solve 0.944). "Free" is not "sound".
2. **Staged probing is accurate but not cheap enough.** 1 propose + 4 confirm removes the
   distractor false positives (C solve 1.000) but its cost leaves 0.906×, just above the 0.90
   savings gate. The mechanism is directionally right and passes the oracle-relative bound.
3. **The global FP gate fails narrowly (2.006%).** The 13 hidden-wrong accepts are spread
   across **all** arms (BASE 2, KEEP_ALL 2, ORACLE 3, PROV 3, STAGED 3): this is a property of
   the search's train+val acceptance, not of pruning, but the preregistered global gate is the
   gate.
4. **Pilot-to-confirmatory reversal:** 3 dev seeds made PROV look perfect. The 12 held seeds
   exposed the hiding failure. The confirmatory sample was necessary.

## 5. Honest bounds

* Constructed 12-task stream; 12 seeds; one host; C12/C21 designed distractors.
* PROV's marking is a search-order artifact, not a learned usage model; STAGED is a 5-example
  probe.
* The FP failures are generalization failures of the search on 14 visible + 9 hidden examples,
  not evidence of tampering.
* **External replications: 0.**

## 6. Verification and compute

`verify_oos6_offline.py` (zero CAIN imports) re-implements the DSL, the provenance search and
the staged probe, checks the prereg hash/status/external count/code hashes and the 12×12 task
table, **simulates both policies on the four warm-up tasks per seed and checks every recorded
vocabulary size**, replays all 648 accepted solutions (13 hidden-wrong, exactly as recorded),
and recomputes aggregates, the post window, flags and verdict: **OOS6 VERIFIED**.

Compute: **24,904,611** charged primitive applications (BASE 8.29M, KEEP_ALL 4.47M, ORACLE
3.72M, PROV 4.32M, STAGED 4.11M); 0 model calls.

## 7. Gate status

* **D/E:** negative evidence — neither detector is a net win under the frozen gates; STAGED is
  close (0.906× vs 0.90) and preserves capability.
* **G:** the 18% oracle headroom remains unrealised; the detection-cost diagnosis is now
  sharper (order-dependence, not just probe length).
* **C:** unchanged. **I:** FAIL/PARTIAL. **O:** FAIL (0 external).

## 8. Exact next objective — OOS-7: order-complete provenance

The failure names the fix: make marking **order-independent** without a full probe.

1. **Same-length composite-first ordering:** evaluate composite-containing chains before
   other chains of the same length. A same-length shortcut can then no longer preempt the
   marking candidate, while the extra cost is bounded (no cross-length reordering).
2. Compare against PROV, STAGED and ORACLE on the same stream, with a longer warm-up and a
   stream that switches families.
3. Prediction: order-complete provenance marks every needed composite at ≤1.05× PROV ops,
   achieves ≤0.88× KEEP_ALL post with C solve 1.000, and retains no distractor.
4. **Preregister per-arm FP bounds** rather than a global rate, since generalization failures
   are arm-independent; report both.
5. External stays 0; package OOS-1..6 as a reproduction kit.

## 9. Evidence

`OOS6_PREREGISTRATION.json/.tsq/.tsr` · `OOS6_RESULTS.json` (720 raw rows, vocab sizes) ·
`OOS6_TASKS.json` (run-dumped streams) · `verify_oos6_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos6_cheap_detection.py`.
