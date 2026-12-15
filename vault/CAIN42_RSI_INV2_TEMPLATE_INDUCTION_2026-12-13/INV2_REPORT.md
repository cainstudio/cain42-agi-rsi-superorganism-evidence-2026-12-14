# RSI-INV-2 — residual-driven template induction: the system proposes the primitive family

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Study:** `RSI-INV-2-TEMPLATE-INDUCTION` · **Prereg SHA-256:** `60b1ddc2f5ed8bb4…` (RFC-3161 frozen before confirmation)
**Verdict:** **`TEMPLATE_INDUCTION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications:** 0 · **Model calls:** 0

## 1. Why this study

INV-1 (`ba2dc907`) fitted a **supplied** length-gated scaling template and solved 192/192
tasks the engine could not represent. Its stated next step: can the system **infer the
template family from the failing tasks**, rather than being handed it? This study tests
that step.

## 2. Four primitive families and their residual signatures

The engine is length-homogeneous and has no scale/neg/shift atom, so it fails all four
families at 8× budget. With `base = sum(x)`:

| family | target | residual `y-base` signature |
|---|---|---|
| `GATED_SCALE` | `sum(k·x)` if `len≥T`, else `sum(x)` | 0 below `T`; ratio `r/base → k−1` above |
| `GATED_NEG` | `−sum(x)` if `len≥T`, else `sum(x)` | 0 below `T`; ratio `r/base = −2` above |
| `GATED_SHIFT` | `sum(x)+c·len` if `len≥T`, else `sum(x)` | 0 below `T`; `r/len → c` above |
| `PLAIN_SCALE` | `sum(k·x)` for all lengths | ratio `r/base = k−1` everywhere |

The **induction procedure** enumerates each family's parameters on train+adv+test and
selects the family with an exact fit (MDL preference for `PLAIN_SCALE` on ties; NULL if
none). It is **not told** the family.

## 3. Results

**Dev salt (8 tasks, 2 per family):** template-selection accuracy **8/8 = 1.00**.

**Held-out (12 fresh beacon seeds × 4 families × 2 parameter variants = 96 tasks):**

| arm | solve | mean ops |
|---|---:|---:|
| BASE (engine, 8000) | **0.000** | 1,059.4 |
| **INDUCED (selected family)** | **0.9583** | 1,108.8 |
| SUPPLIED (true family, true params) | **1.000** | 1,091.4 |
| RANDOM (random family) | 0.2188 | 1,108.8 |
| ABLATE (no primitive) | 0.000 | 1,059.4 |

* **H1 ✅** BASE 0.000 ≤ 0.10.
* **H2 ✅** INDUCED 0.9583 ≥ 0.90.
* **H3 ✅** INDUCED 0.9583 ≥ SUPPLIED 1.000 − 0.05 (gap 0.0417).
* **H4 ✅** dev selection accuracy 8/8 = 1.00.
* **H5 ✅** INDUCED > RANDOM, **12/12 seeds, p = 2.4e-4**.
* **H6 ✅** INDUCED 1,108.8 ops = **1.016×** SUPPLIED 1,091.4 (≤4×).
* False positives: **0**. **Verdict: `TEMPLATE_INDUCTION_SUPPORTED`.**

**Template identity:** the selected family equals the true family on **96/96** held-out
tasks; dev is 8/8. The four INDUCED failures are **not** template misselection: they are
parameter-fitting ambiguity on the finite check set (a different `T`/`k` fits train+adv+test
but not `hidden_eval`). The true-parameter oracle (SUPPLIED) solves 96/96.

## 4. What this establishes

1. **The family is inferred, not supplied.** The system selects the correct primitive
   family from evidence on every dev and held-out task (96/96).
2. **The induced primitive is causal and transfers.** It beats random-family selection
   12/12 and the engine at 8× budget, with zero FP, at 1.016× the cost of being handed the
   true family.
3. **Template selection and parameter fitting are separable.** Perfect template selection
   (96/96) still yields 0.958 solve because four tasks have check-set-ambiguous parameters.
   This is a precise, actionable residual limitation.

## 5. What this does not show

* The **grammar is human-specified** (four families). The system induces *which* family,
  not a family outside the grammar. This is one step beyond INV-1, not open-ended invention.
* The family is constructed with `sum`; the residual signatures are deliberately clean.
* Four of 96 tasks fail on parameter ambiguity; the true-parameter oracle is 1.0, so the
  gap is fitting, not representation.
* The induction cost is charged for all four families (1,108.8 ops), not just the winner.
* One host, one team, **external replications: 0**. No AGI/RSI/Level-E claim.

## 6. Next objective

Two falsifiable next steps, in order: (a) **parameter identification under check ambiguity** —
preregister a rule that uses the residual magnitude at the gate boundary (rather than the
first exact fit) and test whether the four failures disappear; (b) **grammar expansion** —
add a distractor family outside the current four (e.g., length-gated sort/reverse) and test
whether the same induction selects it, or whether a residual-driven *proposal* mechanism can
invent a family not in the grammar. (b) is the step toward autonomous primitive invention.

## Evidence

`INV2_DEV.json` (8/8 template selection) · `INV2_PREREGISTRATION.json/.tsq/.tsr` (frozen
before confirmation) · `INV2_RESULTS.json` (96 raw rows) · `verify_inv2_offline.py` (zero
CAIN imports; recomputes means, the per-seed sign test, H1–H6, verdict, ops and the dev
accuracy; `VERIFY_LOG.txt` PASS) · code `cain/meta_evo_v10/inv2_template_induction.py`.
