# RSI-SCHEMA-1 — schema-conditioned invention solves the outside-class boundary, and moves it to the schema library

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-SCHEMA-1-SCHEMA-CONDITIONED-INVENTION` · **Prereg SHA-256:** `feb8e185640ba274…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`SCHEMA_INVENTION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ **H4 ❌** H5 ✅ H6 ✅ H7 ✅ H8 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 17,664 · Primitive applications: 15,361,903**

> The verdict is scoped. It supports schema-conditioned invention **when the declared schema
> matches the truth**. H4 failed: with the wrong schema declared, the critic false-commits
> 7.5 % overall (37 % on `count>60`). The class boundary has not been removed; it has moved one
> level up, from the program bank to the schema library. §5 is the most important section.

## 1. Why this study

CRITIC-1 closed the in-class adequacy gap and measured the next boundary: when the truth is
outside the declared alternative class `UNION`, the controller silently commits a wrong union
program on **78.01 %** of `MASQUERADE_OUTSIDE` tasks. RSI-VALID-1's single extremal probe is
also insufficient: for `count(v>100)` the base controller can commit `parity:3`, which agrees
with the truth on that one probe. A finite bank, however large, cannot cover an unbounded
parameter. This study asks whether the system can **invent the parameter** from the residual.

## 2. Mechanisms

1. **Declared schemas.** `count_gt(c)`: `#{v in x : v > c}`; `guard_sum(M)`: `sum(x)` if
   `max|x| <= M` else `0`. `c, M` are integers, unbounded in principle.
2. **Constraint inference.** Every labelled example constrains the parameter to an integer
   interval: for `count_gt`, `c` lies between the y-th and (y+1)-th largest values of `x`; for
   `guard_sum`, `M >= max|x|` when the label is `sum(x)`, and `M < max|x|` when it is `0`.
   Empty intersection means the schema is absent.
3. **Bisection inside the invented class.** Query unit inputs `[m]` to split the interval. For
   `count_gt`, `[m]` answers "`m > c`?"; for `guard_sum`, "`m <= M`?".
4. **Behavioural certificate, not parameter identity.** Commit when the remaining parameters
   agree on every unit input in the declared support `[-64, 64]`. For these schemas that is
   *equivalent* to agreement on every input whose values lie in the support, so an unbounded
   parameter (`c >= 60`) is handled without enumeration. This is a finite proof relative to the
   declared support.
5. **Validation budget.** Before committing an invented program, spend two fresh support
   probes; a mismatch rejects it.

Materially different from CRITIC-1 / ADEQ-1 / VALID-1 (fixed class or single probe, no
parameter inference), DECIDE-1 (alternative class only after base emptiness), and PRIM-29/30
(algebraic quotient grammar).

## 3. Design — frozen before test seeds

- **16 fresh drand seeds**; 24 tasks per parameter. COUNT: `c ∈ {5,17,41,60}`; GUARD:
  `M ∈ {3,5,12,23}`. Hidden values uniform in `[-64,64]`, lengths 1–14. Declared support `[-64,64]`.
- **Arms:** `BASE` (CERT controller), `SCHEMA` (the generic critic), `WRONG` (the opposite
  schema), `ENUM_GRID` (blind enumeration over `c,M ∈ 0..12`, same validation budget),
  `ABSTAIN` (detect disagreement, never commit an invention).
- **Boundary controls:** `NEG_SCHEMA` (truth `parity:5`, outside both schemas),
  `COINCIDENT` (truth equals the committed program on every observable input, differs on hidden).
- **Primary endpoint:** pooled COUNT+GUARD solve for `SCHEMA ≥ 0.95` with false ≤ 0.01, and
  `SCHEMA > BASE` (one-sided Fisher p < 1e-6, solve difference ≥ 0.50).

## 4. Results

| arm | pooled solve | false commits | abstain | probes | ops |
|---|---:|---:|---:|---:|---:|
| `BASE` | 0.0257 (79/3072) | **2169 (70.6 %)** | 0.268 | 0.00 | 496.4 |
| **`SCHEMA`** | **1.0000 (3072/3072)** | **0 (0.0 %)** | **0.000** | **4.77** | **540.9** |
| `WRONG` | 0.0023 | 230 (7.5 %) | 0.923 | 1.23 | 509 |
| `ENUM_GRID` | 0.5000 | 0 | 0.500 | 2.68 | 2532 |
| `ABSTAIN` | 0.0000 | 0 | 1.000 | 2.84 | 537 |

`SCHEMA` vs `BASE`: **log₁₀ Fisher p ≈ −3888** (far below double precision). Pooled ops ratio
**1.090×**; schema-specific work 34.9 ops/task; 4.77 oracle probes/task.

Per parameter:

| family | param | SCHEMA solve | BASE solve / false | ENUM_GRID solve | WRONG false |
|---|---:|---:|---:|---:|---:|
| count | 5 | 1.000 | 0.206 / 0.688 | 1.000 | 0.003 |
| count | 17 | 1.000 | 0.000 / 0.448 | **0.000** | 0.021 |
| count | 41 | 1.000 | 0.000 / 0.458 | **0.000** | 0.206 |
| count | 60 | 1.000 | 0.000 / 0.586 | **0.000** | 0.370 |
| guard | 3 | 1.000 | 0.000 / 0.870 | 1.000 | 0.000 |
| guard | 5 | 1.000 | 0.000 / 0.867 | 1.000 | 0.000 |
| guard | 12 | 1.000 | 0.000 / 0.872 | 1.000 | 0.000 |
| guard | 23 | 1.000 | 0.000 / 0.859 | **0.000** | 0.000 |

- **H1 ✅** pooled solve 1.000, false 0/3072 (CP95 0.00098).
- **H2 ✅** solve difference 0.974, p ≈ 10⁻³⁸⁸⁸.
- **H3 ✅** beyond-grid `ENUM_GRID` solve **0.000** (0/1152); it solves only the in-grid subset.
- **H5 ✅** `NEG_SCHEMA`: `SCHEMA` false 14.3 % vs `BASE` 39.8 %, abstain 85.7 %.
- **H6 ✅** `COINCIDENT`: `SCHEMA` false 100 %, solve 0; `ABSTAIN` avoids it (0 false). The
  hidden-only boundary is confirmed and not claimed as solved.
- **H7 ✅** ops ratio 1.090 (≤1.25); `ENUM_GRID` costs **8.03×** `SCHEMA` on the in-grid subset.
- **H8 ✅** held-out generalisation 1.000: every committed `count` parameter agrees with the
  truth on 64 fresh inputs, not only on the hidden set.

## 5. H4 failed — the boundary moved from the class to the schema library

H4 predicted `WRONG` solve ≤ 0.10 and false ≤ 0.05. It failed: false **7.5 %** pooled, driven by
`count` 41 (20.6 %) and `count` 60 (37.0 %). The wrong (guard) schema commits **`guard:3`**:

- The base controller commits `parity:2`; the gate probe for `parity:2` is an odd-sum input, not
  the `[2,4,…,64]` extremal input. On that input `guard:3` and the truth both return 0, so the
  guard schema looks consistent.
- The two validation probes are `[-40]` and `[-5]`. For `guard:3` and `count>60`, both return 0
  on every input with `max|x| ≤ 60`; they differ only at `max|x| > 60`. The fixed validation list
  reaches `[80]` only at the third probe, outside the 2-probe budget.

The inference is not at fault; the **validation probe selection** is. A discriminating probe at
`[64]` (or `[80]`) would falsify `guard:3`. This is the same lesson as RSI-VALID-1, one level up:
an out-of-sample test must be drawn from the region where the hypotheses disagree.

The consequence is architectural, not cosmetic: **schema-conditioned invention is conditional on
schema adequacy.** The mechanism solves an unbounded parameter once the right schema is declared,
but it cannot by itself detect that every declared schema is wrong. `NEG_SCHEMA` (14.3 % false)
and H4 (7.5 %) are two measurements of that residual. The class boundary is not eliminated; it
is relocated from `UNION` to the schema library.

## 6. Controls and what they establish

- `ENUM_GRID` is the correct control for the *capability* claim: it has the same validation
  budget and the same search interface, but a finite grid. It solves exactly the in-grid
  parameters and **abstains on every beyond-grid parameter** (0/1152), while costing 8× more
  when it works.
- `NEG_SCHEMA` shows the schema critic reduces, but does not eliminate, misspecification false
  commits (14.3 % vs 39.8 %).
- `COINCIDENT` is the information-theoretic boundary: a truth identical on every observable
  input and different only on hidden is false-committed by `SCHEMA` on 100 % of tasks.
  `ABSTAIN` avoids it only because it never commits an invention; the base commit path still
  fails. No observable mechanism can solve this without leakage.
- Held-out generalisation 1.000 rules out the trivial explanation that the committed parameters
  merely memorise the hidden set.

## 7. Cost and honest accounting

- 3,840 task rows; 17,664 arm-evaluations; **15,361,903** charged primitive applications.
- `SCHEMA` 540.9 ops/task vs `BASE` 496.4 (**1.090×**); 34.9 of those are schema work;
  4.77 oracle probes/task. `BASE` is cheaper but fails 70.6 % of tasks.
- `ENUM_GRID` 2,532 ops/task pooled and 8.03× `SCHEMA` on the in-grid subset.
- Wall time 60.8 s; 0 model calls; 0 external API calls apart from drand and the RFC-3161 stamp.
- No cost is hidden behind "labels": every interval inference, unit-input evaluation, support
  comparison and oracle label is charged.

## 8. Limits

- Constructed integer-list families; one host; one team; **0 external replications**.
- The schema library is declared, not discovered. H4 and `NEG_SCHEMA` measure exactly this
  limitation; the next objective attacks it.
- The behavioural certificate is complete only for these two schemas on the declared support
  `[-64,64]`. A truth whose relevant structure lies outside the support is not covered.
- The primary endpoint is a capability claim on matched-schema families; it is not a general
  "invention" claim. The verdict rule excluded H4 by design; the practical claim is explicitly
  conditional and the failure is reported in full.
- `ENUM_GRID` is a finite-grid baseline, not the strongest possible enumerator; a larger grid
  would cost proportionally more and still miss parameters outside it.
- The verifier is an independent reimplementation by the same team, not an external auditor.

## 9. Architecture update

The synthesis object is now:

```
(program or abstention,
 separating certificate,
 adequacy risk over a declared alternative class,
 **schema + inferred parameter** when the class is inadequate)
```

Identification, adequacy and invention are three distinct gates. Invention is parameter
inference plus a behavioural certificate, not enumeration. The residual is no longer "the truth
is outside the bank" but "the truth is outside the schema library" — a strictly smaller and more
structured residual, but still a residual.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 10. Exact next objective

**RSI-SCHEMA-2 — schema misspecification detection by discriminating validation.** The H4
diagnosis is specific and falsifiable: fixed validation probes fail because they do not target the
region where the candidate and the alternative disagree. The next study will compare, on fresh
seeds and a schema-misspecified family:

1. `FIXED_VALIDATION` (this study's mechanism),
2. `EXTREMAL_VALIDATION` (probes at the support boundary, e.g. `[±64]`),
3. `DISCRIMINATING_VALIDATION` (probes chosen to maximise disagreement between the candidate and
   the committed program / across schemas),
4. `NO_INVENTION` (abstain whenever any schema is ambiguous).

Primary endpoint: on misspecified truths, false commits ≤ 0.01 at matched-schema solve ≥ 0.95;
secondary: cost. The causal claim is that *where* the validation probe is drawn, not how many
probes are spent, determines whether schema misspecification is detected. If discriminating
validation does not close the gap, the honest conclusion is that schema adequacy is itself a
declared assumption and the architecture must expose it as such rather than claim autonomous
invention.
