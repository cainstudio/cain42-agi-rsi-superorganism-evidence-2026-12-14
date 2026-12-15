# RSI-HO-19 — RECURSIVE REPRESENTATION CONSTRUCTION: CLOSURE YES, COMPOUNDING NO

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-19-RECURSIVE-CONSTRUCTION`
**Preregistration SHA-256:** `dc2b920ef0b1a3cc…`
**RFC-3161 timestamp:** verified
**Verdict:** **`RECURSIVE_CONSTRUCTION_NOT_SUPPORTED`** (preregistered budget)
**Structural finding (independent of the verdict):** self-extension reproduces
the **exact** depth-4 behaviour set of brute-force enumeration.

---

## 1. Question

A concurrent study showed the engine can construct depth-2 atoms from a 10-op
base DSL (0.000 → 0.892). That construction was enumerated directly from the
base. The recursive question: can the system **extend its own abstraction
hierarchy** — depth 3 from constructed depth-2 atoms, depth 4 from those — and
does that yield *more* than flat enumeration?

## 2. Structural result (measured before the capability test)

| Catalog | atoms | how built | candidate compositions |
|---|---:|---|---:|
| BASE | 10 | base DSL | — |
| L1 | 71 | base∘base | 90 |
| L2 | 440 | L1∘base (self-extension) | 1,420 |
| L3_SELF | **2,411** | L2∘base (self-extension) | **8,800** |
| S4_SCRATCH | **2,411** | base∘base∘base∘base | **9,999** |

* **Behaviour sets are exactly equal**: 2,411 = 2,411, set-equal on the probe
  battery (verified twice: in-run and by engine replay).
* Self-extension reaches the same closure with **12 % fewer candidate
  compositions**.

So the hierarchy *is* closed. The next question is whether closure buys
capability.

## 3. Capability test

Depth-4 targets calibrated so that **no depth-3 (L2) program fits** train+adv+test
(hidden never consulted). 12 fresh seeds × 8 tasks; solve rate by catalog and
budget:

| Arm (size) | 800 | 3,200 | 12,800 | 51,200 |
|---|---:|---:|---:|---:|
| BASE (10) | 0.010 | 0.010 | 0.010 | 0.010 |
| L1 (71) | 0.021 | 0.021 | 0.021 | 0.021 |
| L2 (440) | 0.010 | 0.052 | 0.062 | 0.062 |
| L3_SELF (2,411) | 0.062 | 0.125 | 0.427 | **0.812** |
| L3_DEEP (2,411, deepest-first) | 0.062 | 0.083 | 0.417 | **0.812** |
| S4_SCRATCH (2,411) | 0.021 | 0.146 | **0.448** | **0.833** |

Preregistered outcomes:

* **P1 FAIL** — `held(L3_DEEP @ 12,800) = 0.417 < 0.50`.
* **P2 PASS** — `|0.417 − 0.448| = 0.031 ≤ 0.10` (self-extension ≡ scratch).
* **P3 FAIL** — no search-order penalty: the deepest-first arm did **not** beat
  the insertion-order arm (0.417 vs 0.427). My ordering hypothesis is rejected.
* **P4 PASS** — budget compensates: L3_SELF rises 0.427 → 0.812 at 4× budget.

**Verdict: `RECURSIVE_CONSTRUCTION_NOT_SUPPORTED`** at the preregistered budget.
At 51,200 ops (exploratory, not a preregistered gate) self-extension reaches
0.812 versus scratch 0.833.

## 4. What this establishes

1. **Representation depth is necessary and sufficient for depth-4 tasks.**
   Shallow catalogs solve ≤ 0.06 at *any* budget; depth-4 catalogs reach 0.81+.
   This is a clean representation effect, not a compute effect.
2. **Recursive construction does not compound capability.** Self-extension and
   flat enumeration have *identical* behaviour sets; the only difference is a
   12 % build-cost saving. The hierarchy is organisationally neat and
   mathematically closed, but it is **not** a capability multiplier.
3. **The binding constraint is search, not representation.** With a complete
   depth-4 catalog, capability at 12,800 ops is only ~0.43; 4× more search is
   needed to reach 0.81. My two competing explanations were separated: the
   ordering hypothesis is falsified; the budget explanation survives.
4. **This directly answers the mission's warning**: more structure (depth,
   catalog size) is not recursive self-improvement. The measurable quantity that
   improves here is the *build cost*, not the capability per operation.

## 5. Honest limits

* Tasks are self-constructed from the same base DSL; this is a closed-world
  closure test, not an external benchmark.
* 12 seeds × 8 tasks; solve rates are coarse (1/8 granularity).
* The 51,200-op result is exploratory and reported as such, not as a gate.
* Catalog growth is super-linear; at depth 5 the table would be far larger and
  the search wall proportionally worse — untested.
* External replication: **0**.

## 6. Exact next objective — HO-20

The representation is complete; the search is the bottleneck. The next
experiment must make **depth-aware search** index the catalog from the task
instead of enumerating it:

1. **Abductive/backward search.** Infer the required reducer from the output
   statistics, then search only atoms consistent with the implied intermediate
   sequence, rather than scanning atom × reducer pairs.
2. Acceptance: depth-4 held-out ≥ 0.70 at **≤ 3,200 ops** (vs 0.125 today), on
   the same calibrated family, with a compute-matched flat-enumeration control.
3. Falsifiable prediction: if backward search reaches ≥0.70 at 3,200 ops, the
   representation work becomes usable at practical budgets and the earlier
   "search wall" is a policy artifact. If not, the wall is intrinsic and the next
   work is task decomposition rather than catalog search.

## 7. Evidence index

* `RSI_HO19_PREREGISTRATION.json` / `.tsr`
* `RSI_HO19_RESULTS.json` — all 288 arm-seed-budget cells
* `verify_ho19_offline.py` — independent statistical verifier
* `replay_ho19_structure.py` — engine-side structural + cell replay (PASS)
* `cain/ho10_power/depth_closure.py`, `phase_ho19_recursive_construction.py`
