# ERRATUM — RSI-SEQ-2 (2026-12-13)

**Reference:** `CAIN42_RSI_SEQ3_REPLAY_VALIDATION_2026-12-13` (commit follows).

SEQ-2's report stated that SEQ16 made **26 % fewer wrong accepts than the band-hinted MID
battery (68 vs 92 over 480 tasks)** and called it "the best arm". RSI-SEQ-3 re-ran the same
five arms on **96 fresh family-C tasks with the real `attempt_dsl` search** (the replay
endpoint was verified exact, agreement 1.000):

| arm | SEQ-3 wrong accepts (96 tasks) |
|---|---:|
| MID (band hint) | 16 |
| **SEQ16** | **15** |
| DSB (one-shot) | 57 |

* SEQ16 vs MID: **b/c = 7/6, p = 0.50** — the 26 % advantage **does not replicate**; the
  surviving relation is **parity** (length-blind sequential ≈ designed band).
* SEQ16 vs DSB: **42/0, p = 2.3e-13** — this contrast replicates strongly.
* Cost: SEQ16 is **7.3×** the total ops of MID (9,913 vs 1,359), 1.20× DSB.

**Corrected interpretation.** Sequential pruning recovers the performance of the best
designed band prior *without a length hint*, and decisively beats one-shot length-blind
selection. It does **not** beat the designed prior, and it is not compute-competitive with it.
The stored SEQ-2 verdict (`SEQUENTIAL_FAMILY_C_NOT_SUPPORTED`) and its preregistration are
unchanged; this erratum corrects the report's effect-size and "best arm" claim.

— FIRME AI CORPORATION, internal record. External replications: 0.
