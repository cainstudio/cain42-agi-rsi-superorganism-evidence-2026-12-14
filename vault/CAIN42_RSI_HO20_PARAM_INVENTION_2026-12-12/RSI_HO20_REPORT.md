# RSI-HO-20 — PARAMETER INVENTION: BEHAVIOUR OUTSIDE THE GIVEN PRIMITIVE SET

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-20-PARAMETER-INVENTION`
**Preregistration SHA-256:** `33706aa79284be0a…`
**RFC-3161 timestamp:** verified
**Verdict:** **`PARAM_INVENTION_SUPPORTED`**
**Integrity:** standalone verifier PASS (means, ops, FP, flags, parameter choice, tamper)

---

## 1. Why this experiment

Two facts from the previous cycle forced the question:

1. **Self-extension is closed but does not compound** (HO-19): depth-4 from its
   own abstractions equals flat enumeration behaviour-for-behaviour, and
   capability is gated by search, not structure.
2. **The base DSL is primitive-irreducible**: a direct check finds that no base
   op (except `id`) is expressible as a composition of the others at depth ≤ 3.

Together these imply that composition can never create a *new atomic behaviour*.
The only route to behaviour outside the given set is **parameter synthesis**: a
declared family whose member must be fitted from data.

## 2. Design (frozen before data)

Family: `mod_m(x) = [v % m for v in x]`, `m ∈ 2..16`. Targets are
`reducer(mod_m(x))` for **m ∈ {5, 7, 11, 13}** — values that exist in no catalog
the system was given. Budget 3,200 candidate-check ops; 12 fresh seeds × 4 tasks.

| Arm | Catalog |
|---|---|
| BASE | frozen base DSL (10 atoms) |
| DEPTH3 | depth-3 compositions of the base (2,411 atoms) |
| **PARAM** | base depth-2 + **all 15** `mod_m` candidates |
| ORACLE | base depth-2 + only the true `mod_m` |
| RANDOM_M | base depth-2 + one wrong `m` (control) |

Q1: `held(PARAM) ≥ 0.70`. Q2: `held(PARAM) − held(ORACLE) ≥ −0.10`.
Q3: `held(PARAM) − held(DEPTH3) ≥ +0.50`.

## 3. Result

| Arm | solve | mean ops | FP | atoms found |
|---|---:|---:|---:|---|
| BASE | 0.000 | 115 | 0 | — |
| DEPTH3 | **0.000** | 3,200 (budget exhausted) | 0 | — |
| **PARAM** | **1.000** | 506 | 0 | `mod5`, `mod7`, `mod11`, `mod13` |
| ORACLE | 1.000 | 444 | 0 | `mod5`, `mod7`, `mod11`, `mod13` |
| RANDOM_M | **0.000** | 829 | 0 | — |

* **Q1 PASS** (1.000 ≥ 0.70), **Q2 PASS** (0.000 difference), **Q3 PASS**
  (+1.000 vs DEPTH3).
* In **every** PARAM cell the selected atom was the *true* parameter
  (`mod{r.m}`), verified independently.
* The wrong-parameter control scores **0.000**, so the result is not an artifact
  of a generic catalog entry: the fitted parameter is causal.

**Verdict: `PARAM_INVENTION_SUPPORTED`.**

## 4. What this establishes — and what it does not

**Establishes.** The system can acquire behaviour that exists in *no* catalog it
was given, by fitting a parameter from candidate-visible data, and it does so
at ~506 ops — 6.3× cheaper than the composition-only arm, which fails while
exhausting its full budget. The parameter choice is causally necessary
(wrong-parameter control 0.000).

**Does not establish.** This is **parameter selection within a declared family**,
not open-ended primitive invention. I declared the `mod_m` family; the system
chose `m`. The honest claim is: *given a parameterised primitive space, the
system fits the parameter without being told it.* Open-ended invention of a new
operator remains unproven and is the next gap.

## 5. Relation to the representation line

| Level | Mechanism | Evidence |
|---|---|---|
| Lever selection | pair screen replaces hand bundle | HO-17/18 |
| Composition depth | construction is closed, no compounding | HO-19 |
| **Parameter** | **fitted behaviour outside the catalog** | **HO-20** |
| Open-ended operator invention | not demonstrated | — |

The progression is real but bounded: each step increases the *space* the system
can reach, and none of them yet shows a system inventing an operator outside a
human-declared family.

## 6. Compute

48 PARAM cells + 48 ORACLE + 48 RANDOM_M + 48 BASE + 48 DEPTH3 = 240 runs.
DEPTH3 alone consumes 48 × 3,200 = 153,600 ops to solve nothing; PARAM consumes
48 × 506 ≈ 24,300 ops to solve everything. All ops are the engine's own counter.

## 7. Limitations

* Declared parameter family (mod-m); open-ended invention untested.
* Self-constructed tasks from the same DSL; no external benchmark.
* 12 seeds × 4 tasks; binary cell outcomes.
* External replication: **0**. Independent review: **not obtained**.

## 8. Exact next objective — HO-21

**Open-ended operator invention.** Declare no family. Give the system tasks
requiring a non-compositional, non-parametric operation (e.g. a per-position
pairing of two sequences, or a stateful transducer) and test whether it can
synthesise an operator from a *search over operator structure* (arity, state,
output type) rather than from a parameter grid.

Acceptance: ≥ 0.60 held-out on such tasks with a compute-matched composition-only
control at ≤ 0.10, and a causal ablation removing the synthesised operator.
Prediction: if it fails, the ceiling is the operator *grammar* — the next work is
grammar induction, not search.

## 9. Evidence index

* `RSI_HO20_PREREGISTRATION.json` / `.tsr`
* `RSI_HO20_RESULTS.json` — all 240 cells with selected atoms
* `verify_ho20_offline.py`
* `cain/ho10_power/param_dsl.py`, `phase_ho20_param_invention.py`
