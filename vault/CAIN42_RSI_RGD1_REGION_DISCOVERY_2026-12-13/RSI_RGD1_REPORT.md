# RSI-RGD-1 — region discovery: the evaluator learns where its residual errors live

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-RGD-1-REGION-DISCOVERY` · **Prereg SHA-256:** `73f4b5162c6cbb14…` (RFC-3161 verified, frozen before execution, fresh drand seed bases)
**Verdict:** **`PARTIAL`** — GATE ✅ H1 ✅ H2 ❌ (missed by 0.008 in one regime) H3 ✅ H4 ✅ · **External replications: 0** · **Model calls: 0**

## Why
HO-62 showed that on a short-insufficient family the *band* of input lengths decides whether an
acceptance battery works (random MID 88.5 %, SHORT 0 %), that a length-blind disagreement
selector fails (1.8 %), and named the missing capability: **region discovery** — finding where the
errors live without being told. RGD-1 tests a meta-learner for exactly that.

## Design
HO-62's precomputed behaviour table is reused unchanged. Two hidden regimes:
* **MIDBAND** — HO-62's construction (near-misses agree with the target on every short input).
* **LONGBAND** — near-misses also agree on every mid input, so a MID battery rejects none of them.
No fixed designed band can be best in both.

**Learner (REGION).** On 8 training tasks per regime (disjoint seeds) it runs the search with the
battery it actually deploys (the designed SHORT prior) under 4 search orders, receives delayed
truth labels only for programs it wrongly accepted, bins those counterexamples by log₂ length
(1, 2–3, 4–7, 8–15, 16–31, 32–63, 64+ — boundaries that do not match the designer's bands), prunes
bins below ¼ of the top weight, and samples a 16-input battery for unseen test tasks. It is never
told a band. Controls: SHORT, MID, LONG, RAND, REGION_SHUF (same weights, permuted bins),
ORACLE_BAND (told the band), ORACLE (greedy upper bound using the near-miss set).

## Result (200 test tasks per regime; mean fraction of the near-miss set rejected)
| arm | MIDBAND | LONGBAND | worst case |
|---|---:|---:|---:|
| SHORT | 0.000 | 0.000 | 0.000 |
| MID | 0.911 | **0.000** | 0.000 |
| LONG | 0.177 | 0.347 | 0.177 |
| RAND | 0.766 | 0.100 | 0.100 |
| **REGION (learned)** | **0.893** | **0.328** | **0.328** |
| REGION_SHUF | 0.766 | 0.114 | 0.114 |
| ORACLE_BAND (told) | 0.920 | 0.373 | — |
| ORACLE (upper bound) | 0.986 | 0.645 | — |

* **H1 ✅** REGION vs RAND: MIDBAND 130/11 (p = 2.9e-27), LONGBAND 55/9 (p = 1.8e-9).
* **H2 ❌** REGION ≥ 0.9 × ORACLE_BAND: MIDBAND ✅ (0.893 ≥ 0.828), LONGBAND ❌ (0.328 < 0.336, by 0.008).
  In LONGBAND both arms are 16/16 long inputs (identical composition); the gap is between two random
  long draws. Applied as written.
* **H3 ✅** worst-case REGION 0.328 > best fixed worst-case 0.177 (LONG).
* **H4 ✅** REGION vs its own permuted weights: 127/10 (p = 2.9e-27) and 54/11 (p = 3.0e-8).
* **Learned regions (pruned weights):** MIDBAND → bins 4–7, 8–15 (+ some 32–63); LONGBAND → 32–63, 64+.
  Battery composition: MIDBAND 12.5 mid / 3.5 long; LONGBAND 16 long.
* **Learning curve (n training tasks 1/2/4/8):** MIDBAND 0.746 / 0.918 / 0.886 / 0.893;
  LONGBAND 0.223 / 0.224 / 0.304 / 0.328 — the long band needs more evidence.

## What this means
1. **Region discovery works in this family.** From its own residual errors, without a band hint, the
   evaluator lands on the right band in both regimes, beats random and every fixed designed band in
   the worst case, and the content of what it learned is causal (H4).
2. **The key design choice is to learn from *residual* errors.** A pilot that harvested under a random
   battery learned short bins and failed (REGION = RAND): it learned where *all* its errors are, not
   where the errors that survive its current defence are.
3. **Limits on the deployment endpoint:** on the replay wrong-accept count, REGION alone equals RAND
   in MIDBAND (48 vs 47) and matches LONG in LONGBAND (117 vs 116; RAND 149), because it drops the
   short probes that catch non-short-consistent errors. The learned region should be **added to** the
   deployed battery, not replace it — the next test.

## Disclosures
* **Feature space is declared:** the learner discovers *which region* of input length, not that
  length is the right feature. Constructed table and regimes; tasks kept only if the near-miss set ≥ 8
  (LONGBAND yield 200 / 483,343 scanned). The pruning rule (0.25) and n = 200 were set after two
  pilots on non-sealed seeds (disclosed in the prereg). Delayed truth labels: 800–2,100 labels per
  regime for the learner.
* The verifier is record-level: it recomputes every mean, sign test, flag, the gate and the verdict
  from 6,400 exported rows, plus the learned weights, the pruning rule and the permutation; it cannot
  regenerate the behaviour table without the engine.
* One host, one team, wall 248.7 s (+ ~100 s precompute); external replications: 0.

## Next objective
**Additive region battery:** deployed SHORT battery + learned-region probes, at equal total probe
count, vs SHORT + random and SHORT + told-band, on the replay wrong-accept endpoint; plus a
three-regime test (including one where errors are spread across bands) to check that pruning does
not over-commit.

## Evidence
`RSI_RGD1_PREREGISTRATION.json/.tsq/.tsr` · `RSI_RGD1_RESULTS.json` · `verify_rgd1_offline.py`
(zero CAIN imports; `VERIFY_LOG.txt` ALL PASS) · code `cain/rgd1/run.py`.
