# RSI-RGD-5 — the cap diagnosis is NOT_SUPPORTED: RGD-4's MIDBAND loss did not replicate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-RGD-5-REUSE-CAP` · **Prereg SHA-256:** `0de34c1e…` (RFC-3161, frozen before execution, fresh drand seeds, no pilot)
**Verdict:** **`NOT_SUPPORTED`** (F1 ❌ F2 ✅ F3 ✅ F4 ✅) · **External replications: 0** · **Model calls: 0**

## Question
RGD-4 diagnosed its MIDBAND loss (REUSE_C16 132 vs full 102) as a residual-cap effect and predicted that cap 48 would close it.

## Result (200 tasks/regime × 4 orders; wrong accepts; mean selection ops)
| arm | MIXED | MIDBAND | LONGBAND | ops MIXED / MIDBAND |
|---|---:|---:|---:|---:|
| S8 + RAND8 | 436 | 258 | 614 | 16 |
| S8 + RAND24 (32 labels) | 308 | 127 | 550 | 32 |
| RESID_B3200_C48 (full) | 264 | 120 | 457 | 5,735 / 7,863 |
| REUSE_C16 | 264 | 121 | 435 | 1,258 / 1,690 |
| REUSE_C48 | 260 | 114 | 432 | 2,272 / 4,042 |

* **F1 ❌** MIDBAND C48 vs C16: 23/19, Holm p = 0.32. There was **no gap to close**: on fresh seeds REUSE_C16 ties the full selector in MIDBAND (121 vs 120; 24/29).
* F2 ✅, F3 ✅ (MIXED C48 vs RAND8 95/13, Holm p = 1.5e-16), F4 ✅.
* **Replication of RGD-4's main claim:** reuse at cap 16 matches the full selector on fresh seeds in every regime (264 = 264; 121 vs 120; 435 vs 457, better 66/47) at **22% of the ops**. LONGBAND reuse beats the full selector (C48 65/45, p = 0.035).

## What this means
* RGD-4's MIDBAND loss was **sample-specific**, not caused by the cap. My mechanistic diagnosis was wrong, and the preregistered test says so.
* The amortized-reuse result itself **replicates on independent seeds**. That makes it the strongest finding of the RGD line: residual selection at about a fifth of RGD-3's compute, with no measurable loss.
* Cap 48 buys nothing measurable and costs 1.8–2.4× the ops of cap 16. Cap 16 is the operating point.

## Disclosures
Constructed family-C table (HO-62 precompute); one host, one team; wall 329 s. Record-level verifier (`VERIFY_LOG.txt` ALL PASS). REUSE ops are marginal (they exclude the reused search). 0 external replications.

## Next objective
REUSE_C16 on natural family A (RGT-1's real-synthesizer setting), plus an explicit label-vs-op exchange-rate control.
