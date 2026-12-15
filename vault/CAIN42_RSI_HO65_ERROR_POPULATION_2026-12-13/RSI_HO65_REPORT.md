# RSI-HO-65 — sequential pruning works once its candidates come from the error population

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-65-ERROR-POPULATION` · **Prereg SHA-256:** `d5e5df482e1f3fdb…` (RFC-3161 verified, frozen before the sealed run)
**Verdict A (one-shot, frozen before the smoke):** **`ERROR_POPULATION_NOT_SUPPORTED`** (H1 ❌ H2 ✅ H3 ✅)
**Verdict B (sequential, added after the non-sealed smoke, disclosed):** **`SEQUENTIAL_ERROR_POPULATION_NOT_SUPPORTED`** (H4 ✅ H5 ❌ H6 ✅ H7 ✅)
**External replications: 0**

## Why this study
HO-64 (0111b71fe) found that sequential version-space pruning saves no labels and stops after 1–6 labels. The diagnosis: its candidates came from the search's budgeted prefix (~153 programs), which rarely contains the near-miss programs that matter. This study changes **only the candidate source**: every catalog program that agrees with the visible checks (the "catalog set", ~1,166 programs, which contains **100 %** of the near-misses). Family C, HO-62 construction via HO-64's task code, 480 fresh headroom tasks (2,521 scanned), endpoint = fraction of near-miss programs rejected, exact paired sign tests over tasks.

**Disclosure.** H1–H3 were frozen before a non-sealed 48-task smoke run. That smoke showed the sequential selector beating the length hint, so H5–H7 and the `SEQCTRL` control were **added after the smoke**. The sealed run used fresh drand seeds. Both smoke files are hashed in the preregistration.

## Result (480 tasks; mean rejection of near-misses, higher is better)
| arm | B = 8 | B = 16 | selection ops / task |
|---|---:|---:|---:|
| MID (length hint) | 0.801 | 0.895 | 0 |
| RAND | 0.615 | 0.766 | 0 |
| PREFIX (HO-64 one-shot) | 0.763 | 0.878 | 7,972 |
| CAT (one-shot, catalog) | 0.789 | 0.888 | 26,456 |
| CATCTRL (same cost, no ranking) | 0.692 | 0.815 | 26,456 |
| **SEQCAT (sequential, catalog)** | **0.861** | **0.928** | 55,575 / 71,385 |
| SEQCTRL (same cost, no ranking) | 0.692 | 0.814 | 55,575 / 71,385 |

Paired sign tests:
* **H1 ❌** CAT_16 vs PREFIX_16: 159/140, p = 0.15. One-shot selection does not care where the candidates come from.
* **H2 ✅** CAT_16 0.888 vs MID_16 0.895, within the 0.01 margin. MID is still significantly better task by task (206/96).
* **H3 ✅** CAT_16 vs CATCTRL_16: 234/89, p = 1.8e-16.
* **H4 ✅** SEQCAT_8 vs CAT_8: **241/88, p = 6.7e-18**. At 16 labels: 217/59, p = 1.0e-22.
* **H5 ❌** SEQCAT_8 0.861 vs MID_16 0.895. Eight sequential labels do **not** match sixteen hinted labels.
* **H6 ✅** SEQCAT_8 vs MID_8: **187/155, p = 0.047**. It beats the hint at equal labels, narrowly.
* **H7 ✅** SEQCAT_8 vs SEQCTRL_8: **350/30, p = 1.3e-70**. The gain is the sequential ranking, not the candidate computation or the battery's mix.
* Descriptive: SEQCAT_16 0.928 vs MID_16 0.895 (157/132, p = 0.079). It is the highest arm at 16 labels, but not significantly above the hint.

## What this establishes
1. **HO-64's negative was a candidate-source failure, not a failure of sequential pruning.** The same sequential rule fed by the catalog set beats one-shot selection by 7 points at 8 labels (p = 6.7e-18). Fed by the search prefix (HO-64), it did not.
2. **The two selectors respond to different things.** One-shot ranking is insensitive to the candidate source (H1). Sequential pruning depends on it. It only improves when the surviving set still contains the programs that cause errors.
3. **A length-blind selector now equals or beats a length-hinted battery at equal labels**: 0.861 vs 0.801 at 8 labels, 0.928 vs 0.895 at 16. The win at 8 is narrow (p = 0.047) and the 16-label win is not significant. The preregistered label-halving claim (H5) failed.
4. **The price is compute.** SEQCAT costs 55–71 k selection ops per task against zero for the hinted battery: the catalog filter plus repeated re-ranking. This saves labels at a large compute cost, which only pays where an oracle label is expensive.

## Limits
* One constructed family (C); the endpoint is mechanistic rejection of N, not a search-level wrong-accept rate.
* The catalog set is enumerable here because the catalog has 10,956 programs. In larger program spaces it would have to be sampled, which is untested.
* H5–H7 were informed by a smoke run, though tested on fresh seeds.
* One host, one team. **External replications: 0.** Status unchanged.

## Evidence
`RSI_HO65_PREREGISTRATION.json/.tsq/.tsr` · `RSI_HO65_RESULTS.json` (6,720 rows) · `HO65_SMOKE_NOT_SEALED.json` · `verify_ho65_offline.py` (zero CAIN imports; recomputes every mean, paired test, flag and both verdicts, checks control cost and composition, headroom and disjointness; `VERIFY_LOG.txt` PASS; 4/4 tamper mutations rejected) · code `cain/ho10_power/phase_ho65_error_population.py` (hash in the preregistration) · wall 20.2 s after precompute.

## Next objective
1. **Replicate H6 and the 16-label comparison on fresh seeds at higher power.** H6 passed at p = 0.047, so it needs confirmation before it is relied on.
2. **Make the catalog set cheap and search-level.**
   * Sample check-consistent programs instead of enumerating them.
   * Measure wrong accepts in family A's real search, not only rejection of N.
   * Report label savings against compute on a single cost curve.
