# RSI-HO-11 TARGETED ACQUISITION — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`TARGETED_SCHEMA_ACQUISITION_WORKS`** (graph/dynamic; sequential pending hybrid)
**Evidence:** `ACQUISITION_PILOT.json`, `TARGETED_ACQUISITION_PILOT.json`

## 1. Question

The schemas are causally useful (HO-11 ablation: graph +16/24, dynamic +11/24).
But are they **acquired** by the meta-policy from failure? Two pilots:

- **Generic acquisition:** frozen V5 meta-policy (M2) on mixed
  sequential/graph/dynamic probes.
- **Targeted acquisition:** diagnose failed domains, test the matching schema
  lever directly, adopt only if that domain improves.

## 2. Result

| Arm | Mixed solve | Graph lever | Dynamic lever | Sequential | Graph | Dynamic |
|---|---:|---:|---:|---:|---:|---:|
| Generic meta-policy | 0.0833 | 0.0 | 0.0 | — | low | low |
| **Targeted acquisition** | **0.6667** | **1.0** | **1.0** | 0.0 | **1.0** | **1.0** |

3 seeds each, 0 false positives.

- The generic policy adopts **zero** levers on the mixed substrate.
- The targeted policy adopts **both** schema levers on **100%** of seeds and
  solves graph and dynamic perfectly.
- Sequential is 0.0 because the targeted step only covered the new domains; it
  has no sequential acquisition rule yet.

## 3. What this establishes

| Claim | Status |
|---|---|
| The new schemas are beneficial | **YES** (prior matched ablation) |
| The generic meta-policy acquires them | **NO** (0 levers) |
| Structure-targeted diagnosis acquires them | **YES** (1.0 adoption, 1.0 solve) |
| Targeted acquisition alone covers sequential | **NO** (0.0) |
| A hybrid generic+targeted policy would cover all three | **NOT YET TESTED** |

## 4. Why this matters

This is a **mechanism-level** result: generic bandit/UCB acquisition does not
find a new schema family when the probe mixture is dominated by other domains.
A domain-diagnosis step is required. That is a distinct improvement-acquisition
mechanism, not a parameter tweak.

## 5. Honest boundary

- 3 seeds, constructed tasks, development pilots (not confirmatory).
- The targeted rule is hand-specified (graph→BFS, dynamic→schema).
- Sequential coverage is missing; mixed solve is 0.667, not 1.0.
- No external replication.

## 6. Exact next experiment

**Hybrid generic + targeted acquisition, confirmatory.**
1. Run the generic meta-step to acquire known sequential levers.
2. Run the targeted diagnosis for graph/dynamic schemas.
3. Evaluate on a mixed held-out set; compare to:
   generic-only, targeted-only, compute-matched nonrecursive, and a
   frozen-mechanism control.
4. Preregister on fresh seeds; require mixed solve ≥ CM + 0.03 at ≤1.10× ops,
   all three domains non-zero, zero false positives.

Falsifier: the hybrid does not cover sequential, or the mixed gain is not
compute-matched.

## 7. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
