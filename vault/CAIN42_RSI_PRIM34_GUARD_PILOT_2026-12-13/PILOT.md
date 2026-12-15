# RSI-PRIM-34 — Post-Detection Validation Guard: Refused-Registration Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** PRIM-33 (`cf3cfcd4a`, `fa64ef889`)
**Evidence:** `PILOT_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

PRIM-33 passed its preregistered adaptation hypotheses but had a measured soundness cost: the adaptive controller accepted roughly **10 hidden-wrong** programs across 36 streams, versus **5** for the default and **2** for global-128. The extra false accepts were isolated:

- **7 of 9** on the PRIM-33 hold streams were `LINEAR` spurious guarded-ratio fits on `NOISE`;
- **2 of 9** were `BRQ` wrong residual fits on `ADD`.

The pilot tested two post-detection guards:

1. **Blanket cross-strategy consensus.** Accept a program only if a second independent strategy produces a program that agrees with it on 12 fresh synthetic inputs in the same domain.
2. **Targeted model preference.** If `LINEAR` has a guarded ratio and `BRQ`/`EXACT_C1` also accepts, prefer the simpler model; if `BRQ` accepts and `LINEAR` also accepts, prefer `LINEAR`.

Both were evaluated on the 12 PRIM-33 confirm seeds × S1/S2 (1,342 tasks). These seeds are **development** for PRIM-34; no new confirmatory set was run.

---

## 2. Results

| arm | solve | hidden-wrong | regime false alarms | ops/task |
|---|---:|---:|---:|---:|
| PRIM-33 AW | **0.8636** | **9** | **0.234** | 17,632 |
| blanket consensus guard | 0.7332 | 6 | 0.319 | 21,566 |
| targeted model preference | 0.8659 | 6 | 0.362 | 18,568 |

Neither guard is a win:

- The **blanket guard** cuts false accepts `9 → 6` but destroys solve (`−13.0` points) and adds `22%` ops. It rejects correct programs because independent strategies frequently produce *different but correct* programs.
- The **targeted override** preserves solve (`+0.2` points) and cuts false accepts `9 → 6`, but **raises regime false alarms** (`0.234 → 0.362`) and adds `5.3%` ops. It trades one reliability metric for another.

**Pilot verdict:** both guards fail the pre-development bar (reduce hidden-wrong accepts without losing solve or regime reliability). The study was **refused registration**; no confirmatory run was performed.

---

## 3. What the failure teaches

The two guards assume that a second accepted program is an independent check. It is not:

- On the `NOISE` false accepts, both `LINEAR` and `BRQ` can fit the visible sample; they may agree on synthetic inputs inside the visible domain and still both be wrong outside it.
- On the `ADD` false accepts, `LINEAR` and `BRQ` can both accept different programs; preferring one does not recover the hidden target.

This is an **identifiability** problem, not a selection problem. When the visible sample does not distinguish two programs, no post-hoc guard can recover the hidden truth. Additional *information* is required.

The correct next mechanism is **active identifiability probing**: when two accepted programs disagree, synthesize additional inputs that separate them, query/observe the target on those inputs, and accept only the program that survives. If the task generator cannot be queried, increase the visible sample before acceptance and report the query cost.

---

## 4. Exact next objective — RSI-PRIM-35

**Active identifiability probes for accepted programs.**

1. **Disagreement search.** Given two visible-consistent programs, search a synthetic input space for a witness where their predictions differ.
2. **Probe acquisition.** If the environment permits, query the target on the witness; otherwise use a larger visible sample or a declared structural probe. Accept only the surviving program.
3. **Cost accounting.** Charge every synthetic witness, every queried label, and every verification. Compare against the PRIM-33 AW baseline and the two failed guards at matched cost.
4. **Identifiability audit.** Measure how many of the 9 known false accepts are distinguishable by a witness within a bounded search; if some are not, report them as **non-identifying on the visible domain**, not as solver failures.
5. **Separate confirmation.** New preregistration, new held-out seeds, and a named failure register containing the 9 PRIM-33 false accepts.

No confirmatory claim is made here. The pilot is retained as negative evidence: post-hoc consensus is not a substitute for identifiability.

---

## 5. Evidence

- `PILOT_RESULTS.json`: per-stream and aggregate results for AW, blanket guard, targeted override; 1,342 tasks.
- Code: `cain/meta_evo_v10/prim34_guard.py` (guard variants; not registered as a study).
- No preregistration, no Merkle seal, no confirmatory gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
