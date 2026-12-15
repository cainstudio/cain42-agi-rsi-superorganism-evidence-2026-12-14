# HO7-M2 REPAIR — +0.43 VS COMPUTE-MATCHED CM AT 0.97× OPS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Frozen failure

The frozen HO7-M2 study reported the strongest capability selector so far:

- M2 − compute-matched CM = **+0.4182**
- Ops ratio = **1.1206×**
- Gate: `sesoi ≥ 0.03`, `max_ops_ratio ≤ 1.10`, `0 FP`
- **Verdict: `HO7_M2_BEATS_CM_NOT_SUPPORTED`** — missed by 2.1%.

That result is preserved unchanged. This report is a **new variant**.

## 2. Mechanism

The adaptive per-task budget (validated on HO5-E4) was swept for M2.
Dev grid (seeds 7101–7108, meta 5200):

| Task budget | Solve | Ops ratio |
|---:|---:|---:|
| 850 | 0.7768 | 1.2753 |
| 720 | 0.8244 | 1.1196 |
| 650 | 0.8631 | 1.0334 |
| **600** | **0.8542** | **0.9904** |
| 500 | 0.8036 | 0.9917 |
| 450 | 0.7351 | 0.9889 |

Selection rule (preregistered before confirm): *the smallest task budget within
0.02 of the best dev solve and at or below 1.00× dev ops* → **600**.

## 3. Primary confirmation (48 fresh drand seeds)

| Arm | Unseen-5 mean | Meta ops | Eval ops | Full ops | Levers | FP |
|---|---:|---:|---:|---:|---:|---:|
| **M2_AB600** | **0.7882** | 15,845 | 9,396 | **25,241** | 5.46 | 0 |
| COMPUTE_MATCHED | 0.3527 | 0 | 26,236 | 26,236 | 0 | 0 |

- M2_AB600 − CM: **+0.4355** (95% CI +0.3874 to +0.4837).
- **46/48 wins**, 2 losses.
- Ops ratio: **0.9621×**.
- False positives: **0**.
- **Verdict: `HO7_M2_AB600_BEATS_CM_PASS`.**

## 4. Internal replication (48 disjoint seeds)

| Arm | Unseen-5 mean | Full ops | FP |
|---|---:|---:|---:|
| M2_AB600 | **0.8080** | 25,166 | 0 |
| COMPUTE_MATCHED | 0.3859 | 25,747 | 0 |

- **+0.4221** (95% CI +0.3824 to +0.4618).
- **46/48 wins**, 1 loss.
- Ops ratio: **0.9774×**, 0 FP.
- **Verdict: `HO7_M2_AB600_REPLICATED`.**

**Pooled 96 seeds: +0.4288 at 0.9698× ops, 92/96 wins, 0 false positives.**

## 5. Interpretation

| Claim | Status |
|---|---|
| Frozen M2@850 beats CM within 1.10× | **NO** (1.1206×, preserved) |
| **M2_AB600 beats CM within 1.10×** | **YES**, twice |
| M2_AB600 is the strongest capability result in the program | **YES** (+0.4288 pooled) |
| Adaptive per-task budget is a general efficiency primitive | **SUPPORTED** on HO5-E4 and HO7-M2 |
| Level 5 beats Level 4 | **NO** (robust plateau) |
| External replication | **0** |

The mechanism is consistent across both repairs: in lever-rich architectures,
the per-task cap permits search that the discovered levers have already made
redundant. Tightening it removes wasted operations and, in these runs, slightly
raises measured capability.

**Disclosure:** task budget 600 was chosen on development seeds by the stated
rule, then confirmed on 48 fresh seeds and replicated on 48 more. The frozen
850 protocol and its failure stand.

## 6. Evidence

- `RSI_HO7_M2_AB600_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_M2_AB600_RESULTS.json`
- `RSI_HO7_M2_AB600_REPLICATION_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO7_M2_AB600_REPLICATION_RESULTS.json`
- `RSI_HO7_M2_TASKBUDGET_DEV.json`, `…_DEV_LOW.json`
- `verify_ho7_m2_adaptbudget.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v5/phase_rsi_ho7_m2_adaptbudget.py`
- External replication: **0**
