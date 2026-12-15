# RSI-RGD-4 — residual probe selection at a fraction of its compute

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-RGD-4-SELECTION-COST` · **Prereg SHA-256:** `ac1c377b74619d7f…` (RFC-3161 verified, frozen before execution, fresh drand seeds)
**Verdict:** **`AMORTIZED_SELECTION_SUPPORTED`** (E1 ✅ E2 ✅ E3 ✅ E4 ✅, Holm over E1/E3) · **External replications: 0** · **Model calls: 0**

## Why
RGD-3 (83b02eeb7) showed that ranking unlabelled inputs by disagreement among the version-space fits
that survive the deployed 8 short probes cuts wrong accepts sharply (MIXED 251 vs 389 random), but at
4–8k selection ops per task against 16–32 for a fixed battery. RGD-4 asks what that gain actually costs.

## Mechanisms tested (all 16 labels except RAND24 = 32)
* **RESID_B3200_C48** — the RGD-3 selector (full search budget, 48 residual fits).
* **RESID_B800_C8** — the same with a quarter of the search budget.
* **ES_C16** (new) — the fit search filters each fit by the short probes as it goes and **stops at 16 residual fits**.
* **REUSE_C16** (new) — **no new search**: residual fits come from a search run the deploying
  synthesizer already executed (a different restart/order). It is charged only the short-probe filter
  and the scoring. Order *o* is always evaluated with a battery built from run *(o+1) mod 4*, never its own.
* **REUSE_SAME_C16** — leak control: the battery is built from the same run it then judges.
* **SEQ_B3200_C48** — pick one probe, filter the residual fits by its label, re-rank (descriptive; refuted in the pilots).

## Result (200 tasks per regime × 4 search orders; total wrong accepts, lower is better; mean selection ops per task)
| arm | MIXED | MIDBAND | LONGBAND | ops (MIXED) |
|---|---:|---:|---:|---:|
| S8 + RAND8 | 422 | 222 | 592 | 16 |
| S8 + RAND24 (32 labels) | 336 | **78** | 523 | 32 |
| RESID_B3200_C48 (RGD-3) | 297 | 102 | 423 | 6,196 |
| RESID_B800_C8 | 381 | 168 | 556 | 1,426 |
| ES_C16 | 295 | 126 | 443 | 3,393 |
| SEQ_B3200_C48 | 308 | 134 | 457 | 16,661 |
| **REUSE_C16** | **277** | 132 | **404** | **1,285** |
| REUSE_SAME_C16 (leak control) | 273 | 108 | 424 | 1,285 |

* **E1 ✅** MIXED ES_C16 < RAND8: 61/11, Holm p = 7.7e-10. **E2 ✅** 295 ≤ 1.10 × 297, at 55% of the ops.
* **E3 ✅** MIXED REUSE_C16 < RAND8: 92/15, Holm p = 1.1e-14. **E4 ✅** 277 ≤ 1.15 × 297, at **21% of the ops** (1,285 vs 6,196).
* REUSE vs the full selector: MIXED 45/37 (p = 0.22), LONGBAND 57/50 (p = 0.28): **no measurable loss** at about a fifth of the compute. LONGBAND ops: 796 vs 4,029 (20%).
* Both cheap selectors beat 32 random labels in MIXED (ES 42/21, p = 0.0056; REUSE 64/31, p = 4.6e-4) and LONGBAND, at 16 labels.

## Where it fails (registered as descriptive, reported in full)
1. **MIDBAND:** REUSE_C16 (132) and ES_C16 (126) lose to the full selector (102; 18/43 discordant) and
   to RAND24 (78). **Cause:** the 16-fit cap, not reuse. Cap-16 batteries place ~5.8 mid-length probes
   against 6.6 for cap-48, and inside MIXED the mid-band tasks tie exactly (REUSE 58 = FULL 58).
   Prediction for the next cycle: REUSE with cap 48 recovers MIDBAND at roughly the same marginal cost,
   because scoring, not search, is REUSE's whole cost.
2. **Leak:** in MIDBAND, the same-run control is better than reuse (108 vs 132; 37/17, p = 0.0045). Building
   the battery from the exact run it judges gives an advantage there, which is why the confirmatory arm
   never does so. MIXED shows no leak advantage (35/32); LONGBAND shows the opposite (15/36).
3. **Sequential conditioning is refuted** (MIXED 16/22 against batch; 2.7× the ops). The mechanism:
   re-ranking after each label pulls probes back onto short inputs (10.0–10.2 of 16 shorts vs 8.7–10.1 for
   batch), which reproduces HO-62's collapse. Conditioning on the deployed battery helps once; repeating it
   per probe does not.
4. **Fixed-budget cheapening does not work:** a quarter of the search budget loses most of the gain
   (MIXED 381). What matters is the number of residual fits, not the size of the search.

## What this means
* RGD-3's selector cost was almost entirely the **search for rare residual fits**. A deployed synthesizer
  already pays for that search, so selection can **reuse its by-product** and add only ~1.3k ops per task,
  without a measurable loss in MIXED/LONGBAND. The ~250–500× compute premium over a fixed battery shrinks to ~40–80×.
* That is still more compute than a fixed battery. The study shows a better **capability per selection op**,
  not free selection. Whether it pays still depends on the price of a label and of a wrong accept.
* The amortization assumption is explicit: if the deployer does not run multiple searches, REUSE does not
  exist and ES_C16 (55% of the ops) is the honest cheap option.

## Disclosures
* Constructed family-C behaviour table and regimes (HO-62 precompute); one host, one team; wall 315 s.
* Three pilots on non-sealed seeds changed the design before the freeze: scored-sample variants and the
  fixed-budget grid were dropped or kept descriptive, and REUSE was added after pilot 2. All disclosed in the prereg.
* "Ops" count comparisons and lookups as in RGD-3. REUSE's ops are **marginal**: they exclude the search it reuses.
* The verifier is record-level: it recomputes every total, mean op count, sign test, Holm adjustment, flag
  and the verdict from 4,800 rows and checks label counts and op accounting. It cannot regenerate the behaviour table.
* A peer session ran RGT-1 (natural family A transfer) in parallel. RGD-4 does not repeat it.

## Next objective
**RGD-5:** (a) REUSE with cap 48 to test the MIDBAND diagnosis (predicted: recovers ~102 at about the same
marginal cost); (b) REUSE on natural family A (RGT-1's setting), where search runs are real synthesizer restarts.

## Evidence
`RSI_RGD4_PREREGISTRATION.json/.tsq/.tsr` · `RSI_RGD4_RESULTS.json` · `RUN_STDOUT.txt` · `verify_rgd4_offline.py`
(zero CAIN imports; `VERIFY_LOG.txt` ALL PASS) · code `cain/rgd4/run.py` (+ `cain/rgd3`, `cain/rgd2`, `cain/rgd1`).
