# RSI-COMPOSE-1 — two-axis audit diagnoses and synthesizes unions and intersections

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMPOSE-1-UNION-INTERSECTION` · **Prereg SHA-256:** `c0339aa9a8b707b9…`
(RFC-3161 frozen before test seeds)
**Verdict:** **`COMPOSITION_SYNTH_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 8,504,448**

---

## 1. Why this study

BOUND-7 completed the **declared** ladder tier but left two compositional types:
a **union** (`len ∈ A ∪ max ∈ B`) is refused (`axis_ambiguous`), and an **intersection**
(`len ∈ A ∩ max ∈ B`) is silently false-committed because the axis-separated ladders never probe
an input that satisfies both conditions. This cycle adds a composition-aware controller.

## 2. Mechanism

`cain/meta_evo_v10/compositional_synth.py`:

1. **Full two-axis ladder** (both axes probed independently, so a union with different bands is
   found).
2. **Joint grid** (`[V]*L` over a 6×6 grid) — the axis-separated ladders cannot see an
   intersection.
3. **Composition-type diagnosis:** a joint witness plus the axis-only probes `[1]*L` and `[V]`.
   * both axis-only probes divergent → **union**;
   * neither → **intersection**;
   * mixed → refuse.
4. **Union inference:** two independent bands; commit `sum+1` if **either** holds.
5. **Intersection inference:** hold one coordinate inside the other band, search the target band
   with the other coordinate fixed; commit `sum+1` if **both** hold.
6. **Declared tier:** if the 4-label cover detects, the BOUND-7 hybrid synthesis runs first (no
   declared regression).

## 3. Design

12 fresh seeds, 22 families (14 declared + 4 axis cells + 4 compositions), 4,224 tasks, 4 arms:
`BOUND7` (hybrid tier), `COMPOSE`, `REFUSE`, `COVER`.
Compositions: `UNION_SAME_20_38`, `UNION_DIFF_L20_38_M60_72`, `INTER_SAME_20_38`,
`INTER_DIFF_L20_38_M60_72`.

## 4. Results

### 4.1 Unions — H1 ✅

| arm | solve | false | labels |
|---|---:|---:|---:|
| BOUND7 | 0.000 | **0.500** | 16.0 |
| **COMPOSE** | **1.000** | **0.000** | **41.5** |
| REFUSE | 0.000 | 0.000 | 5.0 |

### 4.2 Intersections — H2 ✅

| arm | solve | false | labels |
|---|---:|---:|---:|
| BOUND7 | 0.000 | **1.000** | 23.0 |
| **COMPOSE** | **1.000** | **0.000** | **69.0** |
| REFUSE | 0.000 | 1.000 | 19.0 |

The intersection is the harder case: the axis-separated ladders have no witness at all
(`no_witness`), so BOUND-7 commits the base and false-commits every task. The joint grid plus
conditional band searches solve **all 384** intersection tasks.

### 4.3 No regression and boundaries — H3 ✅, H4 ✅

| group | COMPOSE solve | false | labels |
|---|---:|---:|---:|
| DECL (12 nonempty) | **1.000** | 0.000 | 25.83 |
| AXIS cells | **1.000** | — | — |
| HEAD | 1.000 | 0.000 | — |
| COINCIDENT | 0.000 | **1.000** | — |

`DECL` matches BOUND-7 exactly (1.000, 25.83 labels). The coincident f=0 boundary is unchanged:
no observable controller can detect a truth that agrees on every observable input; `REFUSE`
avoids the false commit by abstaining.

### 4.4 Diagnosis and cost — H5 ✅, H6 ✅

* Composition-type diagnosis: **1.000** (384/384 union/intersection tasks labelled correctly).
* Cost: union **41.5** ≤60; intersection **69.0** ≤80.

**Verdict: `COMPOSITION_SYNTH_SUPPORTED`.**

## 5. What genuinely changed

1. **Union refusal → 1.000 solve.** The two-axis audit finds both bands even when they differ,
   and commits the OR.
2. **Intersection silent false commit → 1.000 solve, 0 false.** The joint grid finds the
   composition witness; the conditional searches recover both bands.
3. **The composition type is diagnosed, not assumed:** 1.000 accuracy from the axis-only probes.
4. **No declared regression:** the declared tier still solves at the BOUND-7 cost.

## 6. Honest limits

* The compositions are **axis-aligned rectangular bands**; the joint grid is a fixed 6×6 and the
  band must contain a grid point. A non-axis-aligned condition (`len == max`, `len+max > θ`) is
  not representable.
* The intersection costs **69 labels**; the union 41.5. The cost is explicit.
* The f=0 coincident boundary is unchanged.
* Constructed families; one host; one team; **0 external replications**.

## 7. Exact next objective

**Non-axis-aligned composition.** The current grammar only expresses `(len ∈ A) op (max ∈ B)`.
The next falsifiable step is a **relational schema**:

1. `len(x) == max|x|` (diagonal), `len(x) + max|x| > θ`, or `min ≤ len/max ratio ≤ max`.
2. Infer the relation from joint probes; primary **solve ≥0.50** at false ≤0.01, vs the current
   COMPOSE 0.000.
3. Negative controls: coincident, head, and a shuffled-axis composition that must not be
   over-fitted.
4. If the relation is not identifiable from the declared probes, report the boundary rather than
   adding complexity.

## 8. Evidence

`COMPOSE1_PREREGISTRATION.json/.tsq/.tsr` · `COMPOSE1_FREEZE.json` · `COMPOSE1_RESULTS.json`
(4,224 rows × 4 arms) · `COMPOSE1_STATS.json` · `run_compose1.py` ·
`verify_compose1_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` + Ed25519 signature ·
`SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/compositional_synth.py`, `cain/meta_evo_v10/multi_axis_v2.py`,
`cain/meta_evo_v10/tiered_cover_v2.py`, `cain/meta_evo_v10/label_bound.py`.
