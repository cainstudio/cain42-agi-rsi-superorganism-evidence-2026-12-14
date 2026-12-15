# RSI-INV-1 — a genuinely new primitive: length-gated scaling

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Study:** `RSI-INV-1-LEN-SCALE` · **Prereg SHA-256:** `6369761b90f6e4c8…` (RFC-3161 frozen before confirmation)
**Verdict:** **`PRIMITIVE_INVENTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications:** 0 · **Model calls:** 0

## 1. Why this study (and not COMP-3)

COMP-2R/COMP-3's synthesis proposed compute-aware selection. A probe on the frozen COMP-2R
family found the only equal-solve removal (`el_dual_register_grammar`) saves **0.41 %** ops
(3.1 ops), while the meaningful efficiency levers are already in ALL10; a compute-aware
study would be a known null. The synthesis's second priority — **genuine primitive
invention** — was untested, so this cycle attacks that gap.

## 2. Capability gap

Every engine search space is **length-homogeneous**: the 628 single-stage IR programs, the
2-stage beam, and the eight depth-3 recipes apply one transform regardless of input length.
The catalog also has no `scale(k)`/`neg` transform. A task whose target is

```
f(x) = reducer([k*v for v in x])   if len(x) >= T
f(x) = reducer(x)                  if len(x) <  T
```

cannot be represented by any existing candidate. Measured gap: **BASE (engine ALL10) = 0.000
even at 8× the standard budget** (8000 ops), and the shallow audit finds **0** `reducer(atom)`
2-stage fits on every admitted task.

## 3. The invented primitive

**Operational specification:**

```
LEN_SCALE(T, k, reducer):
    if len(x) < T:  return reducer(x)
    else:           return reducer([k * v for v in x])
parameters: T in {6,8,10,12,16}, k in {-3,-2,-1,2,3}, reducer in STAGE2_REDUCERS
```

This is a **length-conditioned control-flow template plus a scaling transform**, not a
rename or a recombination of an existing atom. It is fitted per task by enumerating its
parameter space on train+adv+test; `hidden_eval` is never used for fitting (only for the
final check). The fit is a bounded search (≤275 candidates), not a hand-supplied answer.

## 4. Validity gate (preregistered, task-structure only)

A task is admitted iff (a) every `reducer(atom(x))` 2-stage pair fails on train+adv+test,
(b) BASE at 8000 ops fails, and (c) LEN_SCALE fits. The same gate is applied to dev and
held-out; no arm outcome selects tasks. **16/16** preregistered combos
(`T∈{10,12}`, `k∈{2,−2}`, `reducer∈{sum,max,last,abs_max}`) were admitted on dev.

## 5. Held-out confirmation (12 fresh seeds × 16 combos = 192 tasks)

| arm | solve | mean ops |
|---|---:|---:|
| BASE (engine, 1000) | **0.000** | 809.8 |
| BASE_8X (engine, 8000) | **0.000** | 1,074.9 |
| **INVENT (primitive)** | **1.000** | **1,146.8** |
| ABLATE (no primitive) | 0.000 | 809.8 |
| RAND_PRIM (same check budget, random params) | 0.677 | 1,011.3 |
| ORACLE (true params) | 1.000 | — |

* **H1 ✅** BASE_8X = 0.000 ≤ 0.10: the gap is representational, not a search-budget effect.
* **H2 ✅** INVENT = 1.000 ≥ 0.80.
* **H3 ✅** INVENT > RAND_PRIM, **12/12 seeds, p = 2.4e-4**.
* **H4 ✅** INVENT > ABLATE, **12/12 seeds, p = 2.4e-4**.
* **H5 ✅** INVENT 1,146.8 ops = **1.067×** BASE_8X 1,074.9 (≤2×).
* False positives: **0**.

**Parameter identity:** the fit recovered the exact true `(T,k,reducer)` on **167/192**
tasks; on 25 it found a behaviourally equivalent parameterisation (same outputs on all
splits and hidden). All 192 are solved.

## 6. What this establishes

1. **A genuinely new primitive, not catalog expansion.** The primitive's control-flow
   (length-conditioned branch) and transform (`k·v`) are absent from the catalog, and no
   existing 1-/2-/3-stage candidate fits an admitted task.
2. **The gap is representational.** Multiplying the engine's search budget by 8 does not
   solve a single task; the primitive does.
3. **The primitive is causal.** Disabling it returns solve to 0.000; a compute-matched
   random-parameter primitive reaches only 0.677 (the parameters matter, not just the extra
   checks).
4. **It transfers to held-out inputs.** 12 fresh beacon seeds, 16 parameter combinations,
   zero FP.

## 7. What this does not show

* The **template** (length gate + scaling) is human-specified; the system fits its
  parameters, it does not invent the template from residuals. This is a bounded invention,
  not open-ended invention.
* The family is constructed (sequential ints, 4-20 length, 7 adversarial inputs); the
  primitive is one template, not a general primitive-invention algorithm.
* RAND_PRIM reaching 0.677 shows the parameter space is easy; the 0.323 gap is the value of
  fitting, not of a vast search.
* 25/192 fits are behaviourally equivalent but parameter-different; the exact-parameter
  rate is 87 %.
* One host, one team, **external replications: 0**. No AGI/RSI/Level-E claim.

## 8. Cost accounting

Engine BASE 809.8 ops; engine at 8× budget 1,074.9 (it exhausts its candidate space, so the
extra budget is not spent); primitive fit ~337 ops on average; INVENT total 1,146.8. The
primitive is a **small overhead for a capability no amount of engine search buys**, not a
free lunch.

## 9. Failure path (documented, not triggered)

The primitive would have been rejected if (a) a shallow 2-stage candidate fit an admitted
task (redundancy), (b) BASE_8X solved the task (not a representational gap), (c) INVENT did
not beat ABLATE/RAND_PRIM (no causal contribution), or (d) INVENT exceeded 2× BASE_8X
(uneconomic). None occurred; the gate is preregistered so a future counterexample is
recognisable.

## 10. Parallel priority — third-order RSI

Not rerun. The existing adequately powered SO-3 tests are negative (Level-3 +0.0104, CI
[−0.002,+0.023], Holm p=0.076; adaptive trigger 0.871/0.879 vs fixed 0.879/0.894 at
3.6–3.8× compute). Status: **FAIL**. A new mechanism, not a rerun, is required.

## 11. Next objective

A genuine invention must **propose the template**, not fit a supplied one. The next
experiment is residual-driven template induction: from the failing tasks' input/output
residuals, infer that the error is a function of input length, propose the gate variable
and the transform class, and test the proposed template on held-out tasks against the
supplied-template upper bound. That is the step from "parameter fitting of a new primitive"
to "autonomous primitive invention".

## Evidence

`INV1_DEV.json` (dev validity gate, 16/16 admitted) · `INV1_PREREGISTRATION.json/.tsq/.tsr`
(frozen before confirmation) · `INV1_RESULTS.json` (192 raw rows) ·
`verify_inv1_offline.py` (zero CAIN imports; recomputes every mean, per-seed sign test,
H1–H5 and verdict; checks combos, seeds, FP, cost ratio and parameter field;
`VERIFY_LOG.txt` PASS) · code `cain/meta_evo_v10/inv1_len_scale.py`.
