# RSI-HO-36 — RECALL DEFECTS DO NOT SCALE WITH DEPTH; SELECTION DOES (PREDICTION FALSIFIED)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-36-DEPTH-SCALING`
**Verdict:** **`DEPTH_SCALING_NOT_MONOTONE`** (my depth hypothesis is falsified)
**Evidence:** `DEPTH_SCALING_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho36_depth_scaling`

## 1. Pre-stated prediction (before running)

With generation held constant (random depth-d tasks), the P4 recall-defect rate
would **rise with depth** (bigger catalogs collapse more classes), P32 lowers it,
and the truth-fit precheck guarantees 0.

## 2. Result — prediction falsified

| depth | catalog P4 | catalog P32 | defects P4 | defects P32 |
|---:|---:|---:|---:|---:|
| 4 | 2,411 | 2,708 | 3/40 (**7.5 %**) | 0/40 (0 %) |
| 5 | 11,620 | 14,878 | 2/40 (**5.0 %**) | 1/40 (2.5 %) |
| 6 | 49,944 | 77,171 | 2/40 (**5.0 %**) | 0/40 (0 %) |

The P4 rate is **not** monotone in depth (7.5 → 5.0 → 5.0 %). The P32 residual is
0 / 2.5 / 0 %. **Verdict `DEPTH_SCALING_NOT_MONOTONE`.**

## 3. The real driver: task selection, not depth

The same depth-5 family gives **5 %** defects when tasks are random (this study)
but **42.5 %** when tasks are *calibrated to defeat the depth-4 catalog* (HO-35).
Likewise depth-4: **7.5 % random** (here) vs **16.7 % calibrated** (HO-31 audit).

So the recall defect is driven by **selecting hard, genuinely-deep compositions** —
exactly the cases whose true behaviour dedupe merges with a look-alike — **not by
depth per se**. Random tasks include many behaviourally shallow/duplicate
functions that dedupe represents faithfully, which masks the defect.

| family | depth | P4 defect rate |
|---|---:|---:|
| random | 4 | 7.5 % |
| random | 5 | 5.0 % |
| random | 6 | 5.0 % |
| **calibrated (defeat depth-4)** | 4 | 16.7 % |
| **calibrated (defeat depth-4)** | 5 | 42.5 % |

## 4. Cost of P32 grows with depth

| depth | P32/P4 size ratio |
|---:|---:|
| 4 | 1.12× |
| 5 | 1.28× |
| 6 | **1.55×** |

So P32's benefit is reliable but its catalog cost compounds with depth — depth 6
P32 is 77,171 atoms vs 49,944.

## 5. What this establishes

| Claim | Status |
|---|---|
| Recall defect grows with depth (random tasks) | **NO — falsified** |
| Defect is driven by hard-task selection | **YES** (5 % vs 42.5 % at depth 5) |
| P32 lowers defects at every depth | **YES** (7.5→0, 5→2.5, 5→0) |
| Precheck guarantees 0 defects | **YES** (by construction) |
| P32 cost ratio grows with depth | **YES** (1.12 → 1.28 → 1.55×) |

## 6. Compute (honest)

Three depth catalogs built (2,411/2,708; 11,620/14,878; 49,944/77,171); 120 tasks ×
2 catalogs defect checks (depth-6 over ~50–77 k atoms). Single core, a few
minutes. All charged.

## 7. Honest limits

- 40 tasks per depth; defect counts 0–3 ⇒ wide CIs. "Not monotone" is within noise;
  the robust finding is that **random-task defect rates are low at every depth**,
  contrasting sharply with the calibrated family.
- One DSL family; internal; **external replication = 0**.
- No capability arm here (defect-scaling study); HO-35 covered depth-5 capability.

## 8. Exact next objective — HO-37

**Calibration-dial at fixed depth 5.** Hold depth at 5 and vary the calibration
strictness (random → calibrated against depth-4 → calibrated against depth-4 with
an adversarial visible set), measuring the P4 recall-defect rate. Prediction: the
defect rate rises monotonically with selection strictness, confirming selection —
not depth — as the causal driver. Falsifier: defect rate stays ~5 % under the
strictest calibration (then the effect is depth×selection interaction, not
selection alone).
