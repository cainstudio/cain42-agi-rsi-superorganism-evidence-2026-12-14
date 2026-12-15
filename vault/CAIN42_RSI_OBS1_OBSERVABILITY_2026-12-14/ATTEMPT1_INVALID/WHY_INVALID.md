# Attempt 1 — INVALID (preserved, not evidence)

The gate RNG in `cain/meta_evo_v10/observability_limit.py` was seeded by
`(arm, seed, family)` but **not by task index**.  Within one seed/family, all 16 tasks reused the
same random probe(s), so the 192 "independent" samples per family were only 12 distinct draws.

Symptom: H3 (support-mass calibration) failed with deviations up to +0.176 (TAIL_MAG_9 R1:
observed 0.750 vs predicted 0.574) that are impossible for independent uniform draws.

Fix: `build_task` now records `task_seed` (seed*100+i), and `_gate_inputs` seeds on
`(arm, task_seed)`.  Attempt 2 re-freezes on fresh seeds excluding every attempt-1 seed.  The
attempt-1 prereg, rows, results and stats are preserved here and must not be cited.
