# WHERE THE SELECTION NOISE LIVES — META-PHASE VARIANCE, NOT EVALUATION SAMPLING

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

The SBAB study showed cheap selection fails because the across-seed SD of solve
(≈0.18) dwarfs the gaps between architectures (0.02–0.08). The proposed fix was
to enlarge the per-evaluation task suite: if the noise were Bernoulli/instance
sampling, 4× more tasks should halve the SD.

This study tests that directly, holding the architecture pool and seeds fixed
and varying the number of independent instance draws per domain:

- M=1 → 42 tasks per run
- M=2 → 84 tasks per run
- M=4 → 168 tasks per run

Arms: V_A, V_F, V_K, V_B; 8 seeds each; meta 2400, task budget 600.

## 2. Result — the SD does not move

| Tasks/run | Pooled within-arm SD | Mean paired diff SD | Mean full ops |
|---:|---:|---:|---:|
| 42 | **0.2266** | 0.263 | 19,339 |
| 84 | **0.2211** | 0.253 | 29,121 |
| 168 | **0.2255** | 0.266 | 48,036 |

- SD ratio M=4 / M=1 = **0.995** → fitted exponent **≈ −0.004** (flat).
- **4× evaluation compute buys ~0.5% variance reduction.**

If the noise were sampling, the exponent would be ≈ −0.5. It is ≈ 0.

## 3. Where the noise actually is

Each seed runs its own meta phase, which discovers a seed-dependent lever map.
The across-seed capability spread is dominated by **which levers the discovery
process happens to find**, not by how many tasks are used to score it.

This is confirmed by the round-7 board: arms with nearly identical
architecture settings can land at 0.45–0.57 depending on the meta trajectory,
and the placebo control shows that lever *identity* drives capability (+0.351
vs a count-matched random set).

## 4. Attempted fix — equal-budget meta-ensembling (negative)

Consensus over K=3 meta runs at 800 ops each (same total budget as one 2400 run):

| Arm | Mean solve | SD | Levers |
|---|---:|---:|---:|
| V_A ensemble | 0.119 | 0.081 | 0.38 |
| V_K ensemble | 0.131 | 0.093 | 0.38 |

The per-run budget of 800 is below the threshold at which the meta search
discovers levers (0.38 levers on average), so the consensus map is nearly empty
and capability collapses. **Equal-budget ensembling is not viable**; the search
needs ~2400 ops per run.

The SD is low here only because every run scores near the floor. That is not a
useful variance reduction.

## 5. Consequence for selection

This closes the previous cycle's proposed escape route:

> Enlarging the evaluation suite does **not** reduce selection variance, because
> the variance is generated during discovery, not during scoring.

Therefore cheap selection remains blocked by the **intrinsic run-to-run variance
of the meta search**, not by benchmark resolution. The remaining honest options:

1. average over many meta runs (costs seeds, i.e. compute — the known wall);
2. reduce discovery stochasticity directly (deterministic or warm-started meta);
3. avoid ranking: portfolio allocation or per-domain routing;
4. accept that selection is compute-bound at this architecture.

## 6. Fixed-discovery-set (CRN) experiment — low variance, zero rank transfer

If the noise is discovery-set variance, holding the meta probe set fixed across
evaluation seeds should remove it. Tested with two different fixed probe seeds:

| Probe set | Pooled within-arm SD | V_A | V_F | V_K | V_B |
|---|---:|---:|---:|---:|---:|
| varying (seed-drawn) | 0.2266 | 0.556 | 0.455 | 0.482 | 0.554 |
| fixed 12345 | **0.0260** | 0.5565 | 0.7530 | 0.8304 | 0.8542 |
| fixed 54321 | **0.0465** | 0.5565 | 0.3690 | 0.7202 | 0.4464 |

- Fixing the discovery set cuts the SD by **~8.7×**.
- But the **ranking does not transfer** across discovery sets:
  - 12345: V_B > V_K > V_F > V_A
  - 54321: V_K > V_A > V_B > V_F
  - Spearman between the two rankings: **0.0**.
- V_F moves from 0.753 to 0.369; V_B from 0.854 to 0.446.

So CRN makes *within-set* ranking precise but not *valid*: the winner depends on
the discovery set. A selector that fixes the probes would confidently pick a
successor that does not generalize to another discovery set.

**Limitation (added after a third probe set was run):** probe seed 67890
produced the *same* lever maps as 54321 (V_A 9, V_F 4, V_K 4, V_B 2) and therefore
the same eval scores; it is not an independent discovery set. The rank-transfer
claim therefore rests on **two** genuinely distinct discovery sets (12345 and
54321), which is enough to show a large flip (V_F 0.753→0.369, V_B 0.854→0.446)
but not enough to estimate a cross-set rank correlation precisely.

## 7. What this means

The observed pattern is consistent with a large **architecture × discovery-set
interaction**. It cannot be removed by more evaluation tasks (exponent ≈ 0) or
by fixing the discovery set (the two distinct sets tested gave opposite
rankings). It can only be averaged out by running many independent discovery
sets — which is exactly the compute cost that the 1.10×
gate forbids.

This is a stronger statement than the earlier "measurement-power" result:
cheap selection is not merely underpowered, it is **target-ambiguous**. The
quantity a cheap selector would estimate (performance under one discovery set)
is not the quantity that matters (expected performance across discovery sets).

## 8. Status

| Claim | Status |
|---|---|
| 4× task suite reduces across-seed SD | **NO** (exponent ≈ 0) |
| Variance is meta-phase discovery noise | **SUPPORTED** |
| Equal-budget meta-ensembling fixes it | **NO** (capability collapse) |
| Fixed discovery set reduces SD | **YES** (8.7×) |
| Fixed-set ranking transfers across discovery sets | **NO** (Spearman 0.0) |
| Cheap selection | **FAIL**, and now shown to be target-ambiguous |
| External replication | **0** |

## 7. Evidence

- `RSI_HO7_VARIANCE_M1.json`, `…_M2.json`, `…_M4.json`
- `RSI_HO7_FIXEDPROBE_DEV.json`, `RSI_HO7_FIXEDPROBE_DEV_54321.json`
- `RSI_HO7_ENSEMBLE_DEV.json`
- Code: `cain/meta_evo_v5/ho7_variance_study.py`,
  `cain/meta_evo_v5/ho7_meta_ensemble_dev.py`
- External replication: **0**
