# RSI-HO-37B — CALIBRATION DIAL: SELECTION STRICTNESS DRIVES THE RECALL DEFECT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-37B-CALIBRATION-DIAL`
**Verdict:** **`CALIBRATION_DIAL_CONFIRMED`**
**Evidence:** `CALIB_DIAL_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho37b_calibration_dial`

## 1. Question

HO-36 falsified "defect scales with depth" and hypothesised that **task
selection** is the real driver (same depth-5 family: 5 % random vs 42.5 %
calibrated). This isolates selection at **fixed depth 5** by dialing only the
calibration strictness.

## 2. Design

Depth held at 5; identical 8 seeds; 40 tasks per regime. Only the selection
filter changes:

- **RANDOM** — random 5-op compositions;
- **CALIB_3** — visible data not fit by the **depth-3** catalog;
- **CALIB_4** — visible data not fit by the **depth-4** catalog (HO-35 generator).

Solver catalogs: depth-5 P4 (11,620) and P32 (14,878). Recall defect = truth
absent from the solver catalog.

## 3. Result — monotone in strictness

| regime | filter | defects P4 | **rate P4** | defects P32 | rate P32 |
|---|---|---:|---:|---:|---:|
| RANDOM | none | 4/40 | **10.0 %** | 1/40 | 2.5 % |
| CALIB_3 | not fit by depth-3 | 7/40 | **17.5 %** | 0/40 | 0.0 % |
| CALIB_4 | not fit by depth-4 | 17/40 | **42.5 %** | 1/40 | 2.5 % |

* **Prediction PASS:** `10.0 ≤ 17.5 ≤ 42.5` — monotone increasing in selection
  strictness at fixed depth.
* **P32 reduces every regime** (10→2.5, 17.5→0, 42.5→2.5 %).
* CALIB_4 reproduces HO-35's 42.5 % exactly (same generator) — a consistency check.

**Verdict `CALIBRATION_DIAL_CONFIRMED`.**

## 4. What this establishes

| Claim | Status |
|---|---|
| Recall defect scales with **depth** | **NO** (HO-36) |
| Recall defect scales with **selection strictness** at fixed depth | **YES** (10→17.5→42.5 %) |
| P32 lowers defects in every regime | **YES** |
| Precheck remains the only guaranteed zero-defect gate | **YES** |

The recall defect is a **construct-validity property of hard-task selection**: the
more a task is chosen to be "genuinely deep," the more likely its true behaviour
was collapsed by `_PROBES` dedupe into a look-alike. This is the correct causal
model and redirects the fix to selection/catalog, not depth.

## 5. Compute (honest)

Depth-3/4/5 catalogs built (440 / 2,411 / 11,620–14,878); 120 tasks × 2 catalogs
defect checks. Single core, minutes. All charged.

## 6. Honest limits

- 40 tasks/regime; defect counts 4/7/17 ⇒ CIs are wide, but the 10→42.5 % gradient
  is large and reproduces HO-35's 42.5 %.
- RANDOM here is 10 % vs 5 % in HO-36 (different seeds/sample; within noise).
- One DSL family; internal; **external replication = 0**.

## 7. Exact next objective — HO-38

**Practical precheck: false-negative rate vs validation-set size.** In deployment
the precheck can only test the truth on a finite validation set V, not the full
ground set G. Measure how often a V-based truth-fit precheck **misses** a recall
defect (`V` says present, `G` says absent) as |V| grows. Prediction: false negatives
fall with |V|; report the |V| needed to catch ≥95 % of defects. Falsifier: even
large V misses defects ⇒ the precheck cannot be trusted and P32 (or a truth-oracle
in generation) is required.
