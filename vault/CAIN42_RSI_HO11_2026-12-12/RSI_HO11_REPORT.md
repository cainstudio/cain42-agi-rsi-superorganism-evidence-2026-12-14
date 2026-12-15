# RSI-HO-11 — ALLOCATION AND EFFICIENCY ON A THIRD HOLDOUT ARCHITECTURE POOL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-11-ALLOCATION-HOLDOUT`
**Preregistration SHA-256:** `c18fb883d206386e…` (full value in `RSI_HO11_PREREGISTRATION.json`)
**RFC-3161 timestamp:** verified
**Verdict:** `RACING_INCONCLUSIVE_TARGET_DEGENERATE · SUBSTRATE_HAS_NO_SELECTION_SIGNAL · EFT_SUPPORTED · PORTFOLIO_NOT_SUPPORTED`
**Integrity:** independent offline verifier **PASS** (all checks including full replay + tamper test)

---

## 1. Question

HO-10P showed the offline selection *target* is unreliable. This study tests, on
a **third architecture distribution never used before (P_C, 10 architectures)**
and **fresh task draws (192)**, whether two different paradigms recover usable
signal:

1. **Racing** — successive halving at matched total evaluation runs.
2. **Online portfolio** — UCB1 / fractional Thompson / ε-greedy bandit over
   architectures during the deployment stream, removing the need to commit.
3. **EFT** — efficiency-aware tie-break: inside the board's δ-equivalence tier,
   pick the **measured-cheapest** architecture instead of the argmax.

Reference target: 96 draws define the top tier at δ=0.03; the other 96 draws
drive every selector. Streams are 64-task subsets. All decisions were frozen
before data collection.

## 2. The holdout independently replicates the degeneracy

| Quantity | Value |
|---|---:|
| Reference top-tier size | **7 / 10** |
| Chance tier hit | **0.700** |
| Median pairwise reference difference | **0.026** |
| Fraction of architecture pairs within δ=0.03 | **53.3 %** |
| Effective architecture diversity (identical trajectories) | 10 / 10 |

So on a third, independent pool the same picture appears: **most of the
"candidate set" is one statistical equivalence class.** The preregistered
`no_signal` gate fires.

## 3. Racing — a real but small gain, below the promised regime

| Arm | runs | P(tier hit) | 95% CI |
|---|---:|---:|---|
| uniform m=5 | 50 | 0.883 | 0.869–0.897 |
| SH 3/round | 51 | 0.912 | 0.900–0.924 |
| uniform m=7 | 70 | 0.886 | 0.872–0.900 |
| SH 4/round | 68 | **0.929** | 0.918–0.940 |

| Contrast | Δ | 95% CI | Holm p | Prereg threshold |
|---|---:|---|---:|---:|
| SH3 − uniform5 | **+0.029** | +0.012 to +0.047 | 8.1e-4 | +0.10 |
| SH4 − uniform7 | **+0.044** | +0.026 to +0.062 | 1.2e-6 | +0.10 |

Both effects are statistically real and *small*. They are far short of the
"+0.10 / order-of-magnitude board-cost reduction" the amortization analysis
needed, and because the target is degenerate the verdict is **inconclusive, not
confirmed**. Honest reading: racing buys ~3–4 percentage points of tier-hit
probability, not a change of regime.

## 4. Online portfolio — falsified as a capability strategy

| Policy | Stream mean | 95% CI | total measured ops | cap / 10k ops |
|---|---:|---|---:|---:|
| UCB1 | 0.3082 | 0.3078–0.3085 | 2,152,298 | **0.00143** |
| Thompson (fractional) | 0.3122 | 0.3118–0.3126 | 2,192,224 | 0.00142 |
| ε-greedy 0.1 | **0.3260** | 0.3257–0.3263 | 2,468,959 | 0.00132 |
| random | 0.2971 | 0.2964–0.2977 | 2,057,865 | 0.00144 |
| offline board m=5 → commit | **0.3342** | 0.3335–0.3347 | 4,093,846 | 0.00082 |
| offline board m=20 → commit | 0.3385 | 0.3381–0.3388 | 9,092,079 | 0.00037 |
| best fixed in hindsight (bound) | 0.3411 | — | 0 | — |

* A1 (UCB1 − random = **+0.011**) passes only because the CI is infinitesimally
  narrow with 2,000 paired replicates; the effect is practically negligible.
* A2 (UCB1 − offline m=5 = **−0.026**) **fails**: online adaptation is *worse*
  than paying for a board and committing.
* A3 fails: UCB1 is 0.033 below the hindsight bound.

**The portfolio hypothesis is rejected for raw capability.** There is one real
compensation: UCB1 reaches its capability with ~half the total ops of the
offline m=5 pipeline, so its capability per op is ~1.7× higher. That is an
efficiency result, not a capability result, and it is recorded as such.

## 5. EFT — the one supported mechanism

Within the board's δ-tier, selecting the measured-cheapest architecture:

| board | capability argmax | capability EFT | Δ capability (95% CI) | ops argmax | ops EFT | **ops ratio** | cap/10k argmax → EFT |
|---:|---:|---:|---|---:|---:|---:|---|
| m=5 | 0.3346 | 0.3283 | **−0.0063** (−0.0070, −0.0057) | 38,954 | 34,225 | **0.879** | 0.086 → **0.096** |
| m=8 | 0.3357 | 0.3296 | **−0.0061** (−0.0066, −0.0055) | 39,494 | 34,671 | **0.878** | 0.085 → **0.095** |
| m=20 | 0.3384 | 0.3302 | **−0.0082** (−0.0086, −0.0077) | 41,018 | 34,814 | **0.849** | 0.083 → **0.095** |

`EFT_SUPPORTED` under the frozen rule: capability loss ≤ 0.03 with CI low above
−0.03, and ops ratio < 0.90.

> **RETRACTED AS A DEPLOYMENT MECHANISM (2026-12-12, RSI-HO-12).** The EFT
> result above is a *within-family* observation. In an end-to-end deployment
> trial on 48 fresh seeds, the EFT-selected arm collapsed from 0.679 to 0.119
> capability (EFT − ARGMAX = −0.560, 0/45 wins) while saving 56 % of compute.
> Within-family δ-equivalence does **not** transfer to the deployment family.
> See `CAIN42_RSI_HO12_2026-12-12/RSI_HO12_REPORT.md`. The within-family
> numbers here stand; the deployment interpretation is withdrawn.

**Honest framing.** This is **not** free lunch. EFT is *reliably* ~0.006–0.008
worse in raw capability (the CI excludes zero) — but that loss is 4–5× smaller
than the lineage's practical-equivalence margin (0.03), while per-task compute
falls **12–15 %** and capability per 10k ops rises **11–15 %**. It is a
Pareto improvement only under the SESOI that this programme already uses; under
a strict "no capability loss" criterion it would not qualify.

The gain is also substrate-dependent: on the HO-10P P_B pool the same rule found
a **3× cheaper** equivalent (0.3255 vs 0.3340 at 14.6k vs 41.8k ops). On P_C
the cheapest equivalent is only 12–15 % cheaper. EFT's value therefore depends
on whether a cheap equivalent exists — which is itself a *diversity* property of
the pool, not a property of the selector.

## 6. What the two studies jointly establish

1. The selection target is **degenerate on three independent pools**
   (P_A, P_B, P_C): 6–8 of 10 architectures inside a 0.03 band.
2. Exact Top-1 identification stays at chance (0.10–0.16) up to 1.13 M measured
   ops (HO-10P).
3. The board family is a **valid** proxy for the deployment family (ρ=0.84), so
   this is not a family artifact.
4. Neither racing nor online bandit allocation converts this into a capability
   gain that meets a meaningful threshold.
5. ~~The only surviving lever is **choosing more cheaply inside the equivalence
   class** (EFT), worth ~15 % compute here and up to 3× where a cheap
   equivalent exists.~~ **Withdrawn: HO-12 shows the cheap equivalent is not
   equivalent in deployment (−0.560 capability, 0/45 wins).**

> Updated after RSI-HO-12: item 5 is withdrawn as a deployment claim.

**Conclusion: the bottleneck is the architecture space, not the selector.**
Selection research on this substrate is information-limited. The next
experiment must be diversity-first.

## 7. Limitations

* Constructed microcosm; δ=0.03 and tier sizes are substrate-specific.
* EFT's capability loss, though ≪ SESOI, is statistically real.
* The bandit consumed a fixed architecture pool; a pool with real spread might
  change the portfolio result.
* Racing's small positive effect is measured on a degenerate target and is not
  a validated mechanism.
* External replication: **0**. Independent review: **not obtained**.

## 8. Measured compute

| Item | Runs | Measured ops |
|---|---:|---:|
| Board matrix (10 archs × 192 draws) | 1,920 | 61,708,417 |
| Stream/board simulations | 0 engine runs (replay of the matrix) | 0 |
| **Total engine compute** | **1,920** | **61,708,417** |

Wall time 167 s on 6 workers. Simulation cost is reported as simulation, never
as engine compute.

## 9. Evidence index

* `RSI_HO11_PREREGISTRATION.json` / `.tsr`
* `RSI_HO11_RESULTS.json` — full score/ops matrix, all replicates' summaries
* `verify_ho11_offline.py` — independent verifier (replays racing, portfolio and
  EFT step by step; tamper test)
* `cain/ho10_power/holdout_pool.py` — P_C definition
* `cain/ho10_power/phase_ho11_holdout.py` — collection + analysis

## 10. Evidence scope and co-tenancy

This directory also received files from other concurrently running research
loops (acquisition/transfer pilots). **Only the files listed in
`MERKLE_MANIFEST.json` are part of this study's sealed evidence**, and its
Merkle root and Ed25519 signature cover exactly that set.

Sealed set: preregistration + RFC-3161 tokens, results matrix, this report, and
the standalone verifier.
