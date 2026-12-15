# RSI-HO-66 — powered replication: the 16-label win replicates; the 8-label win does not, by the preregistered test

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-66-POWERED-REPLICATION` · **Prereg SHA-256:** `7b431d7d3921c71d…` (RFC-3161 verified, frozen before execution)
**Verdict:** **`REPLICATED_16_ONLY`** (R1 ❌, R2 ✅)
**External replications: 0** (this is an internal replication on fresh seeds, same team, same host)

## Why this study
HO-65 (07760a5c5) found that sequential pruning over catalog-wide check-consistent candidates (SEQCAT) beats a length-hinted mid battery at equal labels:
* at 8 labels: 187/155 tasks, p = 0.047;
* at 16 labels: 157/132, p = 0.079.

The 8-label hypothesis (H6) was added after a non-sealed smoke run, so the result might be partly luck. This study re-runs the **unchanged HO-65 code** (hash in the preregistration) on fresh drand seeds. The sample size was fixed in advance by a power simulation on HO-65's effects: **2,400 tasks** gives power 0.97 at 8 labels and 0.90 at 16. Each test is an exact one-sided sign test at α = 0.025 (Bonferroni over the two).

## Result (2,400 headroom tasks, 11,835 scanned; family C)
Values are mean rejection of near-miss programs.

| arm | 8 labels | 16 labels |
|---|---:|---:|
| MID (length hint) | 0.813 | 0.903 |
| RAND | 0.610 | 0.761 |
| PREFIX (one-shot, search prefix) | 0.772 | 0.877 |
| CAT (one-shot, catalog) | 0.789 | 0.888 |
| **SEQCAT** | **0.865** | **0.935** |
| SEQCTRL (same cost and mix, random) | 0.689 | 0.811 |

| primary | tasks better / worse | sign-test p | mean paired difference [95 % CI] | verdict |
|---|---:|---:|---|---|
| R1 SEQCAT_8 vs MID_8 | 848 / 787 | **0.069** | +0.052 [0.041, 0.062] | ❌ (not < 0.025) |
| R2 SEQCAT_16 vs MID_16 | 726 / 597 | **2.1e-4** | +0.032 [0.025, 0.039] | ✅ |

Secondary results (reported, not gated):
* SEQCAT_8 vs CAT_8: 1,147/475, p = 1.8e-64, +0.076. This replicates HO-65's H4.
* SEQCAT_8 vs SEQCTRL_8: 1,743/142, +0.176. This replicates H7.
* SEQCAT_8 vs MID_16: 277/1,125, −0.038. This replicates H5's failure: 8 sequential labels do not match 16 hinted labels.
* CAT_16 vs MID_16: 410/1,039, −0.015. One-shot selection stays slightly below the hint.

## What this establishes
1. **At 16 labels, a length-blind sequential selector beats the length-hinted battery**, replicated at power 0.90 (p = 2.1e-4, +3.2 points). This is the first replicated result in this line where discovery without a length hint beats the designed prior at equal labels.
2. **At 8 labels the preregistered test fails, but the effect is not absent.**
   * The sign test counts tasks won (848 vs 787), and that split is not significant.
   * The mean gain is +5.2 points with a CI that excludes zero.
   * So SEQCAT wins by large margins on some tasks and loses by small ones on more tasks than its advantage would suggest.
   * The preregistered rule decides, and HO-65's H6 is **not replicated**. The divergence between the two statistics is reported, not used to rescue the claim.
3. **The mechanism findings replicate at 5× the sample.** Sequential beats one-shot; the gain is the ranking, not the compute or the battery's composition; and sequential pruning does not halve the labels needed.

## Limits
* One constructed family (C); the endpoint is mechanistic rejection of N, not a search-level wrong-accept rate.
* The catalog set is fully enumerable here (10,956 programs).
* SEQCAT costs about 55–71 k selection ops per task against zero for the hint (HO-65 accounting, unchanged).
* The replication is internal: same team, same host, same code.
* **External replications: 0.** Status unchanged.

## Evidence
* `RSI_HO66_PREREGISTRATION.json/.tsq/.tsr`, including the power analysis.
* `RSI_HO66_RESULTS.json`: 33,600 rows.
* `verify_ho66_offline.py`: zero CAIN imports. It recomputes every mean, sign test, mean difference and CI, both flags and the verdict, and checks control cost and composition, headroom and disjointness. `VERIFY_LOG.txt` records PASS; 4/4 tamper mutations were rejected.
* Code: `cain/ho10_power/phase_ho66_powered_replication.py` plus the unchanged HO-65 code.
* Wall time: 88.4 s after precompute.

## Next objective
Take the replicated 16-label mechanism to a **search-level endpoint with sampled (not enumerated) candidates**:
* Draw check-consistent programs by rejection sampling.
* Run the real family-A and family-C searches.
* Count wrong accepts.
* Plot labels saved against compute on one cost curve, with the length-hinted battery and same-cost random controls as baselines.

A concurrent study, RSI-RGD-3 (83b02eeb7), reports a related residual-disagreement selector at a 250–500× compute cost. The two should be compared on the same tasks before either is called the better mechanism.
