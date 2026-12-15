# RSI-PRIM-29 — schema-level basis invention: inferred classes generalize, memorized terms do not

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-29-SCHEMA-INVENTION` · **Prereg SHA-256:** `f20c532d3548e826…`
(RFC-3161 frozen after the dev pilot, before any held row)
**Verdict:** **`SCHEMA_GENERALIZATION_SUPPORTED`** — H1–H5 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

PRIM-28 showed that a pair product of declared candidates can solve depth-2 product tasks that no
single declared candidate fits. Its own report left the decisive distinction open: **is that a
reusable primitive or a per-family table?** A term fitted to the discovery tasks cannot solve a
generator whose term was not among them, and PRIM-28 never tested transfer.

At the same time, the programme's own boundary report (HO-11) records
`AUTONOMOUS_SCHEMA_INVENTION_NOT_DEMONSTRATED`: the architecture is schema-dependent, and the one
1.00 result in the fifth scheduling family came from a **hand-designed** schema. The deepest
unresolved limitation is therefore not another term, but whether the system can move from
*terms* to *classes*.

This study takes the smallest tractable version of that question. The grammar (monomials over six
declared features) is declared; the **class parameter (total degree D) is inferred from the
discovery tasks**; the whole class is then enumerated. The scientific question is not whether a
class enumeration can contain a member of the class — it must — but whether the **inference is
real, causal, bounded, and cheap**:

* real: it must generalize to unseen generators where the previous generation scores zero;
* causal: the same code must fail when the discovery data does not license the class;
* bounded: it must not extrapolate past the inferred degree;
* specific: it must not invent a class for out-of-grammar tasks;
* cheap: the amortized cost must beat nonrecursive per-task search.

## 2. Mechanism

Two mechanisms, same data, same algebra, same op accounting.

| arm | mechanism |
|---|---|
| **TERM** | PRIM-28. Enumerate products of two declared candidates; keep those that fit the discovery tasks (visible + discovery-held). Basis = declared ∪ those exact terms. |
| **SCHEMA** | This study. For each discovery task, find the smallest-total-degree monomial consistent with visible + discovery-held. Non-monomial tasks are marked out-of-class and do not raise D. Then `D = max` over in-class tasks, and the basis is **all** monomials of degree ≤ D over all six declared features, plus the declared basis. |

Task family: `f(x) = Π f_i(x)` over a multiset of the six declared features, on random integer
lists (length 3–18, values −9…9). 24 visible examples and 16 hidden examples per task. Visible
and hidden are disjoint samples; accepting a visible fit and then failing hidden is counted as a
**hidden-wrong** acceptance.

Causal design — the **same SCHEMA code** runs under four discovery conditions:

| cond | discovery tasks | predicted inference | predicted held-out behaviour |
|---|---|---|---|
| **A1** | 3 distinct degree-3 monomials | D = 3 | solve unseen degree-3 |
| **A2** | 1 degree-2 + 2 degree-3 | D = 3 | solve unseen degree-2 and degree-3 |
| **A3** | 2 degree-3 + 1 non-monomial | D = 3, contaminant out-of-class | solve degree-3, invent nothing for the contaminant |
| **A4** | 3 distinct degree-2 monomials | D = 2 | **fail** unseen degree-3 (causal control) |

Discovery monomials are drawn by public beacon, not hand-picked. The test sets are the
**complements** of the discovery sets: all 56 degree-3 monomials, all 21 degree-2 monomials, and
all 126 degree-4 monomials, with 2–4 fresh seeds each. There is no cherry-picking of generators.

Baselines: **BASE** (declared only, the static prior), **RANDOM** (declared + 56 random degree-4
monomials — the same added candidate count as the degree-3 class), **STATIC_D3** (a human-declared
degree ≤3 basis; an oracle that does not need inference), **PERTASK** (declared + every pair
product of declared candidates, searched from scratch on each task — the compute-matched
nonrecursive control).

## 3. Preregistered hypotheses and result

| # | hypothesis | result |
|---|---|---|
| **H1** | A1/T3: SCHEMA ≥ 0.90, TERM ≤ 0.10, BASE ≤ 0.05 | ✅ SCHEMA **1.000** (212/212), TERM **0.000**, BASE **0.000** |
| **H2** | A4/T3: SCHEMA ≤ 0.10 and STATIC_D3 ≥ 0.90 | ✅ SCHEMA **0.000** (0/224), STATIC_D3 **1.000** |
| **H3** | A1/T4: SCHEMA ≤ 0.10 and PERTASK ≥ 0.50 | ✅ SCHEMA **0.000** (0/252), PERTASK **1.000** |
| **H4** | A1 controls: SCHEMA 0/16; hidden-wrong ≤ 0.02 | ✅ **0/16**; hidden-wrong **0.0000** (0/3,048) |
| **H5** | A1/T3: SCHEMA solve ≥ PERTASK − 0.02 and ops ≤ 0.25 × PERTASK | ✅ 1.000 vs 1.000; **23,382 vs 131,530 ops (0.178×)** |

**Verdict: `SCHEMA_GENERALIZATION_SUPPORTED`.**

### Primary table (A1, held-out seeds)

| arm | solve | 95% CI | ops | ops incl. discovery |
|---|---:|---|---:|---:|
| BASE | 0.000 (0/212) | 0.000–0.018 | 12,142 | 12,142 |
| TERM (PRIM-28) | 0.000 (0/212) | 0.000–0.018 | 12,993 | 18,149 |
| RANDOM (+56 degree-4 terms) | 0.000 (0/212) | 0.000–0.018 | 24,083 | 24,083 |
| **SCHEMA** | **1.000 (212/212)** | **0.982–1.000** | **23,087** | **23,382** |
| STATIC_D3 (oracle) | 1.000 (212/212) | 0.982–1.000 | 21,935 | 21,935 |
| PERTASK (nonrecursive) | 1.000 (212/212) | 0.982–1.000 | 131,530 | 131,530 |

The SCHEMA and TERM confidence intervals do not overlap by a wide margin. RANDOM is the decisive
candidate-count control: adding 56 arbitrary terms of the same class size solves nothing; the
capability comes from **which** 56 terms the inference selects.

### Causal and boundary arms

* **A4 (D=2 observed, degree-3 tested):** SCHEMA **0/224**; STATIC_D3 **224/224**. The identical
  enumeration code solves nothing when the discovery data does not license D=3. Inference, not the
  code path, is the causal ingredient.
* **A4/T2:** SCHEMA **72/72** — it still solves the class it did infer.
* **A2 (mixed evidence):** T3 **216/216**, T2 **80/80** — heterogeneous discovery still yields the
  right D.
* **A3 (contaminated discovery):** T3 **216/216**, contaminant **out-of-class** (D still 3) — one
  non-monomial task does not corrupt the class.
* **A1/T4:** SCHEMA **0/252**; PERTASK **252/252**. The class rule stops exactly at the inferred
  degree; it does not quietly extrapolate. This is a **predicted failure**, and it is the honest
  boundary of the mechanism.

## 4. What the data establish

1. **The form of the invented representation determines generalization.** Term-level invention
   scores 0 on 212 unseen generators; class-level inference scores 212/212 with the same discovery
   data, the same declared basis, and the same op accounting.
2. **The inference is causal.** Holding the enumeration code fixed and changing only the observed
   discovery degrees (A1 vs A4) flips degree-3 performance from 1.000 to 0.000.
3. **The class rule is conservative.** It solves the inferred class (A2/A3/A4-T2) and refuses
   degree-4 (A1-T4) rather than over-generalizing.
4. **Specificity holds on this domain.** 0/16 out-of-grammar controls; 0/3,048 hidden-wrong
   acceptances.
5. **The amortized cost is real but modest in absolute terms.** Inference costs 295 ops (A1);
   SCHEMA is 5.6× cheaper than per-task pair search at equal solve (110.3 vs 620.4 ops/task incl.
   discovery). Because inference is so cheap here, the break-even is **N\* ≈ 0.6 tasks** — the
   advantage is not a knife-edge amortization story, but the absolute cost is small.

## 5. What the data do **not** establish — and the exploratory shift probe

* **The grammar is declared.** Only the degree is inferred. This is *class-parameter inference
  inside a declared monomial grammar*, **not** grammar invention. HO-11's
  `AUTONOMOUS_SCHEMA_INVENTION_NOT_DEMONSTRATED` boundary stands: the system still cannot invent a
  new primitive family (pair-state, event-sweep, threshold accumulator) for the scheduling domain.
* **One constructed family.** Random integer lists, one host, six algebraic features, exact integer
  targets. Nothing here transfers to another domain without a new experiment.
* **The hidden and visible samples share a distribution.** A shifted family can be
  *observationally equivalent* to a monomial on this domain. The exploratory probe (not
  preregistered, reported as exploratory) found:

| shifted family | in-class / 4 | inferred D | held-out solve |
|---|---:|---:|---:|
| `2·(len·range) + 1` | 0/4 | — | 0.00 (refused) |
| `sum·len + max·range` | 0/4 | — | 0.00 (refused) |
| `(sum//len)·(range//(sum_sq%7+1))` | 0/4 | — | 0.00 (refused) |
| `max(sum_sq·len, max·min)` | 4/4 | 2 | 1.00 |

  The first three are correctly refused: the mechanism does not manufacture a class where none
  exists. The fourth is **not a false invention but a domain-identifiability failure**: on these
  inputs `sum_sq·len` dominates `max·min` almost surely, so the function is indistinguishable from
  the monomial `sum_sq·len` on the sampled distribution, and the hidden set (same distribution)
  cannot separate them. An out-of-distribution hidden set would be required. This is a real
  limitation of the evaluation domain and is recorded, not explained away.
* **External replication: 0.** Internal verification only.

## 6. Verification and compute

`verify_prim29_offline.py` (zero CAIN imports) re-implements the feature algebra, the declared
basis, the term inventor, the schema inference and the greedy solver; it re-derives D for all four
conditions and the TERM set, **replays all 3,048 recorded rows** (solve, hidden-wrong, accepted
term, exact ops) from the dumped task data, and recomputes every aggregate, flag and the verdict:

```
replayed rows: 3048
charged ops (replay + discovery): 539957 + 6950 = 546907
inferred D: A1=3, A2=3, A3=3, A4=2
A1/T3: SCHEMA 1.000 TERM 0.000 BASE 0.000
A4/T3: SCHEMA 0.000 STATIC_D3 1.000
A1/T4: SCHEMA 0.000 PERTASK 1.000
schema hidden-wrong rate: 0.0000
flags {'H1': True, 'H2': True, 'H3': True, 'H4': True, 'H5': True}
PRIM29 VERIFIED
```

Compute: **546,907** charged primitive applications (whole study, all arms and conditions), no
model calls. One op = one candidate application to one example, early exit, as in PRIM-28.

## 7. Gate status

* **C (compositional discovery): PASS/PARTIAL** — class-level representation invention in a declared
  algebraic grammar; no grammar invention.
* **D (composition-preserving selection): unchanged.**
* **E (superior selection): POSITIVE (bounded)** — SCHEMA dominates the previous generation and the
  candidate-count control on unseen generators.
* **G (capability per compute): POSITIVE (bounded)** — 0.178× per-task search at equal solve.
* **I (third-order): FAIL/PARTIAL** — unchanged. Inference does not improve the *inference rule*.
* **O (external): FAIL (0).**

## 8. Exact next objective — PRIM-30: grammar-level invention, not parameter inference

The result sharpens HO-11 rather than closing it. The next experiment must remove the declared
grammar:

1. **Induce the operator set, not just the degree.** Given discovery tasks from two structurally
   different families (one monomial, one requiring a *new* operator such as a threshold, a prefix
   state, or a pairwise comparison), can the system detect that no monomial class fits and propose a
   reusable operator—then solve unseen tasks that require it? Preregistered failure is acceptable;
   the falsifier is a lookup table or a per-task fit.
2. **Protected transfer family.** Build the held-out family **before** the mechanism, from a
   generator the designer does not tune, and require ≥50% solve at ≤2× the PERTASK baseline's ops.
3. **Out-of-distribution hidden sets.** Replace the same-distribution hidden sample with a
   structurally shifted hidden sample, so observationally equivalent families (the
   `max(...)` case above) cannot pass as inventions.
4. **Negative-result preservation.** If the operator cannot be induced, record the exact structural
   feature it fails to reach and add it to the HO-11 boundary map.

## 9. Evidence

`PRIM29_PREREGISTRATION.json/.tsq/.tsr` · `PRIM29_RESULTS.json` · `PRIM29_ROWS.json` (3,048 rows) ·
`PRIM29_TASKS.json` (exact task data) · `PILOT.json` (dev only, not confirmatory) ·
`PRIM29_SHIFT_PROBE.json` (exploratory) · `verify_prim29_offline.py` + `VERIFY_LOG.txt` ·
code `cain/meta_evo_v10/prim29_schema_invention.py`.
