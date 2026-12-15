# RSI-INV-2 — the invented length-gated scaling primitive generalizes to unfamiliar ranges

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-INV-2-GENERALIZE` · **Prereg SHA-256:** `e62c8ceb587e0cd3…` (RFC-3161 frozen before confirmation)
**Verdict:** **`PRIMITIVE_GENERALIZES`** — H1–H6 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

INV-1 (`ba2dc907b`) invented `LEN_SCALE(T,k,reducer)`: `reducer(x)` below a length
threshold `T`, `reducer([k·v])` at or above it. It solved 192/192 held tasks, but its held
set reused the dev parameter ranges (`T∈{10,12}`, `k∈{2,−2}`) and reducers
(`sum/max/last/abs_max`). INV-2 is an adversarial generalization test on **unfamiliar
parameters and different reducers**, with a 16× budget control and a full shallow audit.

## 2. Family and structural gate

* **Combos:** `T ∈ {7,9,14,18}`, `k ∈ {±4,±5}`, reducers `max_prefix_zero` and `drawdown`
  → **32 combos**, none used in INV-1.
* **Builder:** visible lengths span 3–24 (and adversarial inputs at `T−1`, `T`, `T+1`), so
  `T=14/18` are observable. INV-1's builder could not expose them (visible max length 12).
* **Structural gate (applied to every task; no arm outcome):** no `reducer(atom(x))` fit,
  no fit by any of the 8 depth-3 recipes, no fit by any of the 628 IR single-stage
  programs; the primitive must fit. The engine's budget result is **not** a gate; it is
  measured as H1.

## 3. Held-out result (12 fresh drand seeds × 32 combos = 384 tasks)

| arm | solve | mean ops |
|---|---:|---:|
| BASE (1000 ops) | **0.000** | — |
| BASE_8X (8000) | **0.000** | — |
| BASE_16X (16000) | **0.000** | 1,087.1 |
| **INVENT (fit + engine)** | **0.9922** | 1,755.8 |
| ABLATE (same cost, primitive off) | **0.000** | — |
| RAND_PRIM (same fit budget, random params) | 0.5599 | — |
| ORACLE (true params) | 0.9922 | — |
| RECOVER (fitted function correct on 64 fresh probes) | **0.9870** | — |

* **H1 ✅** BASE_16X = 0.000 ≤ 0.10. The engine's candidate space is exhausted at ~1,087
  ops; **16× the budget does not help**. The gap is representational.
* **H2 ✅** INVENT = 0.9922 ≥ 0.80 (381/384).
* **H3 ✅** INVENT > RAND_PRIM, **12/12 seeds, p = 2.44e-4**.
* **H4 ✅** INVENT > ABLATE, **12/12 seeds, p = 2.44e-4**.
* **H5 ✅** INVENT 1,755.8 ops ≤ 2.0 × BASE_16X 1,087.1 (ratio 1.615).
* **H6 ✅** functional recovery 0.9870 ≥ 0.80.
* False positives: **0**. Tasks skipped by the structural gate: **0**.

**Verdict: `PRIMITIVE_GENERALIZES`.**

## 4. What the data establish

1. **The primitive is not overfit to INV-1's parameters or reducers.** It solves 99.2% of
   384 tasks across four thresholds, four scaling factors and two value-sensitive reducers
   it was never fitted on.
2. **The gap is representational, not search.** The engine fails at 1×, 8× and 16× budget
   because it runs out of candidates, not operations. The ablation (same cost, primitive
   disabled) is exactly 0.000.
3. **The template does part of the work; fitting does the rest.** RAND_PRIM — the same
   length-gated template with random parameters — solves 56.0%, so the template alone is
   insufficient but non-trivial. The fitted primitive is 99.2%.
4. **Boundary failures are parameter-identifiability failures.** The 3/384 INVENT failures
   are all `T=7, max_prefix_zero` where the fit chose `T=6`; the visible checks did not
   separate 6 from 7, and hidden inputs did. 5/384 recovery failures are the same boundary
   cases. This is a data-identifiability limit, not a template failure.

## 5. Honest scope and gate status

* **Template supplied, parameters fitted.** INV-2 does not show open-ended invention of a
  new control-flow/transform template; it shows that the INV-1 template generalizes when
  its parameters are outside the original grid. The RAND_PRIM 56% makes this explicit.
* Constructed family; one host; 12 held seeds; **external replications: 0**.
* **V8 gate B (new primitive beyond the catalog): PASS, bounded.** The primitive is absent
  from the 10-lever catalog, no 1/2/3-stage/IR candidate fits, the engine fails at 16×,
  ablation is 0, held-out generalization is 99.2%, and cost is ≤2× the 16× engine. It is
  not open-ended invention, and it is not externally replicated.
* No AGI/RSI/Level E promotion.

## 6. Exact next objective — INV-3

1. **Template invention, not parameter fitting.** A gap whose solution requires a
   *different control-flow/transform structure* (e.g., value-gated rather than
   length-gated, or a two-sided threshold), with the template discovered from failed
   attempts rather than supplied.
2. **Inheritance into selection.** Add `LEN_SCALE` as an 11th candidate to the cost-aware
   backward selector and test on a mixed family (primitive tasks + depth-3 + depth-2)
   whether the selector retains it without a hint and at lower cost than ALL10+primitive.
3. **External reproduction.** Package INV-1/INV-2 for an unaffiliated run; 0 external
   replications now.

## 7. Evidence

`INV2_DEV.json` (32 structural admissions) · `INV2_PREREGISTRATION.json/.tsq/.tsr`
(frozen before held-out) · `INV2_RESULTS.json` (384 rows) · `verify_inv2_offline.py`
(zero CAIN imports; recomputes means, sign tests, flags, verdict; `VERIFY_LOG.txt` PASS) ·
code `cain/meta_evo_v10/inv2_generalize.py`.
