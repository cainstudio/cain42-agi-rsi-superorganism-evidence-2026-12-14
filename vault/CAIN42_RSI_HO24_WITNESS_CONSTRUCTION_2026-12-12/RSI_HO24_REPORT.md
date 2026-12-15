# RSI-HO-24 — WITNESS CONSTRUCTION: NEITHER SPACE NOR ADAPTIVITY BREAKS THE 3 % FLOOR

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-24-WITNESS-CONSTRUCTION`
**Preregistration SHA-256:** `06c71e9a0ebc2ac2…`
**RFC-3161 timestamp:** verified
**Verdict:** **`CONSTRUCTION_NOT_SUPPORTED · COST_OK`**
**Integrity:** standalone verifier PASS (curves, crossings, flags, residual counts, addendum arithmetic, tamper)

---

## 1. Question

HO-23 showed witness *selection* from a fixed 48-input pool plateaus at 3.0 %
over-report: on 8/48 tasks a wrong candidate agrees with the truth on every pool
input, so no selection can separate it.

HO-24 tested the obvious repair: instead of selecting from a fixed pool,
**construct** a different input space — all sequences of length 1–3 over a
5-symbol alphabet (155 inputs) — where simple compositional functions are likely
to differ. Three arms separate the two candidate causes of any gain:

* `FIXED` — select from the 48-input random/edge pool (HO-23 protocol);
* `SHORT_RANDOM` — random inputs from the constructed space (tests the *space*);
* `SHORT_WITNESS` — max-disagreement inputs from it (tests *adaptivity*).

48 tasks, fresh seeds, query budget k ≤ 8.

## 2. Frozen result

| k | FIXED | SHORT_RANDOM | SHORT_WITNESS |
|---:|---|---|---|
| 0 | 0.1864 | 0.1864 | 0.1864 |
| 1 | 0.1079 | 0.1474 | 0.1094 |
| 2 | 0.0885 | 0.1451 | **0.0658** |
| 4 | 0.0662 | 0.1139 | **0.0363** |
| 8 | **0.0355** | 0.0736 | **0.0302** |
| crossing ≤1 % | none | none | none |
| AUC | 0.0768 | 0.1214 | **0.0637** |
| candidate evals | 2,847 | 9,006 | 9,006 |
| tasks with residual wrong | 7 | 13 | 6 |

* **W1 FAIL** — SHORT_WITNESS never reaches 1 % (floor 3.02 %).
* **W2 FAIL** — improvement over FIXED at k=8 is 0.53 pp, not the required 2 pp.
* **W3 PASS** — 3.2× FIXED evaluations, within the 4× bound.

**Verdict: `CONSTRUCTION_NOT_SUPPORTED · COST_OK`.**

Two sub-findings, both contrary to my expectations:

1. **The constructed space alone is worse, not better** (SHORT_RANDOM 7.36 % vs
   FIXED 3.55 %). Random short probes are less informative than the mixed
   random/edge pool.
2. **Adaptivity helps within a space** (SHORT_WITNESS 3.02 % vs SHORT_RANDOM
   7.36 %; FIXED 3.55 %), but both spaces converge to the same ~3 % floor.

So the floor is **not** broken by changing the input space or by adapting within
it. That is the frozen conclusion.

## 3. Post-hoc addendum — the floor is coverage-limited, not information-limited

*(Labelled exploratory; not preregistered; reproducible via
`union_separability_analysis.py`.)*

For every task whose accepted set contains a wrong candidate, I asked whether
**any** input in `pool ∪ short` separates it from the true function:

| | |
|---|---:|
| tasks with a wrong candidate | 21 / 48 |
| of those, **all** wrong candidates separable by the union | **19 / 21** |
| separable rate | **90.5 %** |

So on 19 of 21 affected tasks a discriminator *does* exist — it simply lies in
the space the current policy is not using. Neither space alone suffices; the
union does.

This means the 3 % floor is a **single-space coverage artifact**, not an
information-theoretic limit. It also explains the HO-22/23/24 pattern: every
single-space policy saturates near 3 % for the same reason.

## 4. Honest limits

* The addendum is post-hoc and exploratory; it motivates but does not confirm
  the union policy.
* Two tasks remain inseparable on both spaces; those may need longer or
  larger-magnitude inputs, or may be genuine domain-equivalents.
* One DSL family; 48 tasks; no external replication.
* SHORT_WITNESS spends 3.2× the evaluations of FIXED.

## 5. Exact next objective — HO-25

**Union-space witness policy, preregistered.** Precompute predictions on
`pool ∪ short` (203 inputs), select max-disagreement witnesses from the union,
and test on 48 fresh tasks.

Acceptance: over-report ≤ 1 % at k ≤ 8, and ≤ FIXED − 2 pp at k=8, with cost
≤ 4× FIXED. Falsifiable prediction from the addendum: the union policy closes
the floor on ≈90 % of affected tasks, leaving ~2 tasks that are inseparable in
the tested input family. If it reaches ≤1 %, the evaluator repair is complete and
can be adopted; if it does not, the remaining cases are information-theoretic and
must be reported as such.

## 6. Evidence index

* `RSI_HO24_PREREGISTRATION.json` / `.tsr`
* `RSI_HO24_RESULTS.json` — all 1,176 kind × k × task rows
* `RSI_HO24_ADDENDUM_UNION.json` — post-hoc separability
* `verify_ho24_offline.py`
* `cain/ho10_power/phase_ho24_witness_construction.py`, `union_separability_analysis.py`
