# RSI-PREFLIGHT-1 — a preflight validity gate catches the invalidation types that have actually occurred

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PREFLIGHT-1-MUTATION-GATE` · **Prereg SHA-256:** `…` (RFC-3161 frozen before the mutants were generated)
**Verdict:** **`PREFLIGHT_GATE_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications: 0 · Model calls: 0 · Auditor calls: 80 (+2 controls)**

---

## 1. Why this study

The recent research line produced four invalid confirmatory attempts in eight cycles:

| cycle | invalidating bug |
|---|---|
| OBS-1 attempt 1 | gate RNG not task-indexed (non-independent probes) |
| POL-1 attempt 1 | detection averaged over no-error tasks (impossible floor) |
| AUDIT-1 attempt 1 | belief-state width taken from the horizon list, not the state table |
| AUDIT-2 | summary arm key mismatch (`HELD_LEN` vs `BAND_LEN`) |

Each was caught only **after** the run, by the verifier or the calibration endpoint. The bottleneck
is not a missing task variant; it is the reliability of the research pipeline. This cycle builds
and tests a **preflight validity gate** — a self-diagnosis mechanism for experiment code.

## 2. Mechanism

`cain/meta_evo_v10/preflight_audit.py` loads a candidate experiment module from source and runs
eight generic checks:

| check | failure mode |
|---|---|
| `RNG_INDEPENDENCE` | two tasks with the same run seed produce identical random probes |
| `STATE_WIDTH` | belief-state table width ≠ 2^n_cand |
| `METRIC_DENOMINATOR` | divergent detection uses the full-mixture denominator |
| `ARM_KEY` | a summary arm is missing from the rows |
| `HIDDEN_READ` | `task["hidden"]` is read outside the correctness check |
| `OPS_UNDERCHARGE` | `ops < base_ops + 2*labels` |
| `SEED_COLLISION` | test and dev seed sets intersect |
| `NONDETERMINISM` | two runs produce different probes |

The auditor is tested by **mutation testing** on a clean reference experiment
(`preflight_reference.py`) with the same bug-prone patterns: per-task RNG, state table, divergent
vs full metrics, arm dict, hidden check, ops accounting, seed sets, determinism.

## 3. Design

- **8 bug types × 5 variants = 40 mutants**; **40 clean variants** (VARIANT 1..40).
- **Design types** (the historical four): RNG, STATE, METRIC, ARM.
- **Held-out types** (generated after freeze): HIDDEN, OPS, SEED, NONDET.
- Primary: design detection ≥ 0.90; held-out detection ≥ 0.50; false alarms ≤ 0.10.
- Controls: `FLAG_ALL` (always flags) and `FLAG_NONE` (never flags).

## 4. Results

| bug type | held-out? | detected | findings |
|---|---:|---:|---|
| `RNG_INDEPENDENCE` | no | **5/5** | `RNG_INDEPENDENCE` |
| `STATE_WIDTH` | no | **5/5** | `STATE_WIDTH` |
| `METRIC_DENOMINATOR` | no | **5/5** | `METRIC_DENOMINATOR` |
| `ARM_KEY` | no | **5/5** | `ARM_KEY` |
| `HIDDEN_READ` | yes | **5/5** | `HIDDEN_READ` |
| `OPS_UNDERCHARGE` | yes | **5/5** | `OPS_UNDERCHARGE` |
| `SEED_COLLISION` | yes | **5/5** | `SEED_COLLISION` |
| `NONDETERMINISM` | yes | **5/5** | `NONDETERMINISM` |

* Design detection **1.000** (20/20); held-out detection **1.000** (20/20).
* False alarms **0/40** (0.000).
* Each mutation is caught by its **intended** check, not merely by an import failure.
* Controls: `FLAG_ALL` detection 1.0 / false 1.0; `FLAG_NONE` 0.0 / 0.0. The real auditor is not
  either trivial extreme.

**Verdict: `PREFLIGHT_GATE_SUPPORTED`.**

## 5. What this changes

1. The four historical invalidation types are now detectable **before** a run, by a generic
   preflight call.
2. Four additional generic bug types (hidden reads, ops undercharge, seed collision,
   nondeterminism) are also caught on this reference.
3. The gate is cheap: 80 auditor calls, no model calls, no task execution.
4. It is a **research-integrity capability**, not a task capability; it does not change the
   scientific status.

## 6. Honest limits

* **This is a feasibility benchmark, not a powered generalization claim.** The 5 variants per
  type differ only in an unused `VARIANT` constant; they are near-duplicates, and the 40 clean
  variants are likewise near-duplicates.
* The “held-out” label is conceptual: the auditor's checks are generic, and the specific held-out
  mutations were generated after freeze, but the same author designed both.
* One reference experiment; single-line mutations; no real historical buggy package was re-run.
* The gate cannot catch semantic errors that still import and run (e.g., a wrong prior, a
  mis-specified hypothesis). It catches code-level validity defects only.
* 0 external replications.

## 7. Exact next objective

Apply the gate to **real historical invalid packages** and to **independent experiment codebases**,
not just the reference:

1. Reconstruct the buggy code from `ATTEMPT1_INVALID/WHY_INVALID.md` for OBS-1, POL-1 and AUDIT-1,
   and re-audit it; require 4/4 historical detection with 0 false alarms on the sealed valid
   packages.
2. Run the gate on the drivers/modules of 3–5 independent recent studies; measure false alarms on
   code that passed external verification.
3. Preregister a **gate-before-freeze** workflow: every new study must include the auditor output
   in its prereg; a failed gate blocks the run.
4. Primary endpoint: ≥ 4/4 historical invalid packages flagged, ≤ 1/5 valid packages flagged,
   with the exact finding mapped to the known bug.

This is a verification-infrastructure cycle, not another task study; it directly targets the
failure mode that cost four confirmatory attempts.

## 8. Evidence

`PREFLIGHT1_PREREGISTRATION.json/.tsq/.tsr` · `PREFLIGHT1_RESULTS.json` (40 mutants + 40 clean) ·
`PREFLIGHT1_STATS.json` · `run_preflight1.py` · `verify_preflight1_offline.py` + `VERIFY_LOG.txt` ·
`MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/preflight_audit.py`, `cain/meta_evo_v10/preflight_mutants.py`,
`cain/meta_evo_v10/preflight_reference.py`.
