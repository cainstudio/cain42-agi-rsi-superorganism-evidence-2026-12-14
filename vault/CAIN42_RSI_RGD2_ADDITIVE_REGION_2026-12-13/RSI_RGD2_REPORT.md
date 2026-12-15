# RSI-RGD-2 — a learned region added to the deployed battery cuts real wrong accepts; per-task region is the next gap

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-RGD-2-ADDITIVE-REGION` · **Prereg SHA-256:** `267fce88dc26b65b…` (RFC-3161 verified, frozen before execution, fresh drand seeds)
**Verdict:** **`PARTIAL`** — GATE ✅ A1 ✅ A2 ✅ A3 ❌ (p = 0.067), as predicted ("A3 uncertain") · **External replications: 0** · **Model calls: 0**

## Why
RGD-1 showed the evaluator learns the band where its residual errors live, but a battery made only
of learned-region probes did not reduce **real** wrong accepts vs random in MIDBAND, because it dropped
the short probes. RGD-2 keeps the deployed 8 short probes and adds 8 more, at equal total (16).

## Result (200 test tasks per regime × 4 search orders; total wrong accepts, lower is better)
| arm | MIDBAND | LONGBAND | MIXED |
|---|---:|---:|---:|
| SHORT16 | 403 | 629 | 558 |
| S8 + RAND8 | 238 | 601 | 447 |
| **S8 + REGION8 (learned)** | **129** | **544** | **411** |
| S8 + NOPRUNE8 | 148 | 559 | 401 |
| S8 + BAND8 (told per-task band) | 127 | 508 | 340 |
| MID16 | 127 | 636 | 404 |
| LONG16 | 552 | 470 | 481 |

* **A1 ✅** S8+REGION8 < S8+RAND8: MIDBAND 64/14 (p = 4.3e-9), LONGBAND 33/13 (p = 0.0023).
* **A2 ✅** S8+REGION8 < SHORT16: 119/5, 35/5, 64/7 (p ≤ 6.9e-7 in every regime).
* **A3 ❌** MIXED S8+REGION8 vs S8+RAND8: 33/21, p = 0.067.
* Secondary: pruning is not the cause (MIXED REGION vs NOPRUNE 15/21, p = 0.88); the told per-task
  band beats REGION by 71 wrong accepts in MIXED (49/17, p = 5.1e-5) and by 36 in LONGBAND (30/16, p = 0.027).

## What this means
1. **The learned region is a real deployment improvement** when the error band is shared across tasks:
   in MIDBAND it matches the told band (129 vs 127) and roughly halves wrong accepts vs a random
   addition (238). This fixes RGD-1's replay limitation.
2. **It learns a population-level region, not a per-task one.** In MIXED the learner correctly puts
   weight on both bands (8–15 and 32–63) but cannot tell which one a given task needs, so it spends
   probes on the wrong band half the time and is only marginally better than random.
3. **The next capability is per-task region inference:** predicting, from observable task features
   (e.g. the check set, the fits' disagreement), which band this task's errors will live in.

## Disclosures
Constructed family-C table and regimes (HO-62 precompute reused); length is a declared feature; the
learner is unchanged from RGD-1; MIXED is a 50/50 composition; one host, one team; wall 321.9 s +
precompute. The verifier is record-level (recomputes every total, test, flag and the verdict from
4,200 rows; checks battery composition and learned weights). External replications: 0.

## Next objective
**RGD-3 — per-task region inference:** learn a map from observable task features to band (from the
same residual counterexamples on training tasks) and test S8 + predicted-band8 against S8 + REGION8
and S8 + BAND8 in MIXED, at equal probe count.

## Evidence
`RSI_RGD2_PREREGISTRATION.json/.tsq/.tsr` · `RSI_RGD2_RESULTS.json` · `verify_rgd2_offline.py` (zero
CAIN imports; `VERIFY_LOG.txt` ALL PASS) · code `cain/rgd2/run.py` (+ `cain/rgd1/run.py`).
