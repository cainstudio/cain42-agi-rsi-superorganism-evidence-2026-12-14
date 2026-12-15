# RSI-HO-22 — EQUIVALENCE-CLASS WITNESS SEARCH: STRONG EFFECT, FROZEN GATE MISSED BY 0.2 pp

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-22-WITNESS-REPAIR`
**Preregistration SHA-256:** `8a1429bb34828f87…`
**RFC-3161 timestamp:** verified
**Verdict:** **`ADE_NOT_SUPPORTED · COST_OK`**
**Integrity:** standalone verifier PASS (summary replay, flags, verdict, tamper)

> The frozen verdict is a **negative**. The mechanism worked; the preregistered
> *difference* criterion was missed by 0.0023 absolute. Both are reported.

---

## 1. Question

HO-21 found that same-distribution hidden splits over-report true correctness
by 16.7 pp, and that a fixed shift battery only halves that. This study tests a
different repair: after the evaluator accepts a candidate set **C** (all atoms
matching train + adv + test + hidden), choose the next labelled probe to
**maximise disagreement inside C**, query the generator's oracle, and filter.

Comparison at equal oracle-query budget *k*: `NONE` (accept C), `RANDOM`
(*k* random labelled probes), `WITNESS` (*k* adaptively chosen probes). 24 tasks,
12 fresh seeds, 2 tasks/seed. Ground truth: agreement with the true function on
132 labelled probes.

## 2. Result

| Strategy | survivors | **over-report** | candidate evals |
|---|---:|---:|---:|
| INIT / NONE | 57.0 | **0.1439** | 0 |
| RANDOM @2 | 56.7 | 0.1366 | 2,907 |
| RANDOM @4 | 52.9 | 0.0851 | 3,012 |
| RANDOM @8 | 51.8 | **0.0606** | 3,221 |
| WITNESS @1 | 50.2 | 0.0962 | 2,843 |
| WITNESS @2 | 44.3 | 0.0320 | 2,888 |
| WITNESS @4 | 43.8 | 0.0145 | 2,975 |
| **WITNESS @8** | 43.1 | **0.0129** | 3,149 |

* **D1 PASS** — WITNESS@8 = 0.0129 ≤ 0.02.
* **D2 FAIL** — the frozen rule required `WITNESS@8 ≤ RANDOM@8 − 0.05`, i.e.
  ≤ 0.0106; observed 0.0129, missing by **0.0023**.
* **D3 PASS** — witness evaluations (3,149) ≤ 2× random (3,221).

**Verdict: `ADE_NOT_SUPPORTED · COST_OK`.**

## 3. What is actually true

1. **Witness search reduces the over-report 11-fold** (14.4 % → 1.3 %) in eight
   labelled queries, and reaches 1.45 % in **four** — below the 2 % target that
   8 random probes cannot reach.
2. **Random probing also helps** (14.4 % → 6.1 %), which is why the *difference*
   criterion was harder than the *absolute* one. My D2 rule was poorly chosen:
   a fixed gap at a fixed *k* ignores that both arms benefit from more oracle
   labels. The scientifically informative statistic is **query efficiency**:
   witness reaches ≈1.5 % at *k*=4; random is still at 6.1 % at *k*=8.
3. **Discrimination, not volume, is the lever.** On the smoke case, one witness
   query removed both wrong candidates from a 4-member class while eight random
   probes removed none.

I did **not** relax the threshold. The preregistered verdict stands; the
descriptive query-efficiency result is reported as exploratory.

## 4. Honest limits

* One DSL family; the initial over-report here is 14.4 % (per-task mean), which
  differs in weighting from HO-21's 3.81 % (atom-weighted rate).
* The witness scheme uses the candidate pool (not the oracle) to choose probes;
  the oracle is then queried for labels. This is legitimate in a generated-task
  lab and would be replaced by a held-out generator in a real deployment.
* 24 tasks; over-report CIs not bootstrapped (all per-task rows are published).
* External replication: **0**.

## 5. Relation to HO-21

| Repair | over-report | queries | verdict |
|---|---:|---:|---|
| none (same-distribution hidden) | 0.1439 | 0 | baseline |
| fixed shift battery (HO-21) | 0.0833* | 12 | partially effective |
| 8 random labelled probes | 0.0606 | 8 | effective |
| **8 witness probes** | **0.0129** | **8** | strongest, frozen gate missed |

\* different task set and metric weighting; not directly comparable.

The verification recommendation stands and is now sharper: hidden evaluation
should use **adaptive witnesses**, not a static battery, and the search should
continue past a rejected candidate.

## 6. Exact next objective — HO-23

**Query-efficiency frontier of the witness repair.** Replace the mis-specified
difference gate with a measured curve: over-report as a function of oracle
queries for witness vs random, on 48 fresh tasks, with bootstrap CIs; report the
number of queries each needs to reach ≤1 %.

Acceptance: witness reaches ≤1 % in ≤ 8 queries and uses at least 2× fewer
queries than random to reach the same level. This is the correct operationalisation
of the effect the frozen HO-22 gate missed.

## 7. Evidence index

* `RSI_HO22_PREREGISTRATION.json` / `.tsr`
* `RSI_HO22_RESULTS.json` — every strategy × k × task row
* `verify_ho22_offline.py`
* `cain/ho10_power/phase_ho22_witness_repair.py`
