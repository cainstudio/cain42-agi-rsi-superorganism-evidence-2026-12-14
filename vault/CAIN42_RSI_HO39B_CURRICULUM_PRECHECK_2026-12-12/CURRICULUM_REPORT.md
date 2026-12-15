# RSI-HO-39B — ACTIVE PRECHECK: SET-COVER CUTS THE PROBE BUDGET FROM ~64–128 TO ≤4

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Study:** `RSI-HO-39B-CURRICULUM-PRECHECK`
**Verdict:** **`CURRICULUM_PRECHECK_CONFIRMED`** (G1∧G2; G3 quality gate **failed** — see §4)
**Evidence:** `CURRICULUM_RESULTS.json`
**Reproduce:** `python3 -m cain.ho10_power.phase_ho39b_curriculum_precheck`

## 1. Question and idea

HO-38B found an unordered truth-fit precheck needs ~128 probes, because a few
catalog look-alikes match the truth for up to ~99 probes. But **ordering is free to
choose**: for a defective task the precheck flags the defect once V *separates
every catalog atom from the truth* (each atom shown to diverge). That is a
**set-cover** problem — each input covers the atoms it separates. Greedily choosing
max-coverage inputs should minimise |V|.

## 2. Result — a large reduction

Depth-4 calibrated family, P4 catalog (2,411 atoms), 144 tasks, 24 defects,
candidate pool 160.

| metric | fixed order | **greedy set-cover** |
|---|---:|---:|
| median detection length | 7 | **2** |
| p95 detection length | 41 | **3** |
| max detection length | 65 | **4** |
| min \|V\| for FN ≤ 5 % | 64 | **4** |
| FN @ \|V\|=1 / 2 / 4 | 91.7 / 70.8 / 58.3 % | 70.8 / 16.7 / **0 %** |

**Every one of the 24 defects is detected by ≤4 greedily-chosen probes.**

## 3. Interpretation

Active probe selection removes the "hard look-alike" tail: a handful of
max-discrimination inputs suffices to separate every catalog atom. This is the same
active-design idea from HO-16f/h, reused at the *benchmark-construction* stage.
It **corrects the pessimistic HO-38B conclusion** (~128 probes): that number was an
artifact of unordered probing.

## 4. Honest caveats (why the gate is only partly clean)

- **G3 FAILED:** only **24 defects** (< 40 required), so `FN ≤ 5 % at |V|=4` is
  **underpowered** — 0/24 misses implies a 95 % upper bound of ≈ 3/24 = **12.5 %**.
  The robust statement is the **detection-length distribution** (median 2, max 4),
  not a tight FN bound.
- **Selection compute is not free.** Greedy ordering needs the separation of every
  catalog atom on the candidate pool: ≈ `pool × catalog` = 160 × 2,411 ≈ **386 k
  atom evaluations per task**. Active ordering **trades oracle labels for selector
  compute**; "cheap precheck" means few *labelled* probes, not few operations.
- The greedy selector requires the generator to know both the truth and the catalog
  (it does, at construction time).
- One DSL family, depth 4; internal; **external replication = 0**.

## 5. What this establishes

| Claim | Status |
|---|---|
| A fixed-order precheck needs ~64–128 probes | **YES** (HO-38B, reproduced: 64) |
| Active set-cover reduces the labelled budget to ≤4 | **YES** (24/24 defects) |
| `FN ≤ 5 %` is tightly established at |V|=4 | **NO** (0/24 ⇒ ≤12.5 %) |
| The precheck is free | **NO** — ~386 k selector evals/task |
| Active ordering is a real, reusable lever | **YES** |

## 6. Compute (honest)

144 tasks × pool 160 × catalog 2,411 ≈ **55 M atom-input evaluations** for the
separation masks + set cover. Single core, seconds–minutes. All charged.

## 7. Exact next objective — HO-40

**Power the active precheck.** Repeat with ≥400 tasks (≥80 defects) so 0 misses at
|V|≤4 gives a 95 % upper bound < 4 %; report detection-length CIs. Then compare
**active precheck vs P32 catalog** on end-to-end cost (labelled probes vs catalog
size) to state which is cheaper per guaranteed-clean task. Falsifier: at ≥80
defects the greedy max detection length exceeds 4 substantially (the tail is real).
