# RSI-REL-1 — active relational synthesis recovers non-axis-aligned divergences

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-REL-1-RELATIONAL-SYNTHESIS` · **Prereg SHA-256:** `1b9f9c322e404404…`
(RFC-3161 frozen before test seeds)
**Verdict:** **`RELATIONAL_SYNTH_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Recorded charged primitive applications: 19,757,184**

---

## 1. Why this study

COMPOSE-1 represents a divergence as an **axis-aligned rectangle** (a union or intersection of a
length band and a magnitude band). A genuinely relational divergence is not axis-aligned:

```
max|x| = len(x) + 8          shifted diagonal
a <= len(x) + max|x| <= b    additive band
len(x) * max|x| > t          product ray
lo <= max|x| / len(x) <= hi  ratio band
```

The axis-separated ladders in BOUND-7/COMPOSE either refuse these (`axis_ambiguous`) or, worse,
synthesize a wrong axis predicate and silently false-commit. REL-1 tests whether an **active
version space over a declared relational grammar** can recover them, without touching the declared
tier when it is already consistent.

## 2. Mechanism

`cain/meta_evo_v10/relational_synth.py`:

1. **Joint probes** `x = [v]*l`, so both `len(x)` and `max|x|` are observed.
2. **285 declared candidates** over seven parameterized forms: shifted diagonal, diagonal band,
   additive band, additive ray, product ray, ratio band, ratio ray.
3. Each probe removes every candidate inconsistent with the label.
4. The next probe is chosen to **split the surviving candidates** (active discrimination).
5. Commit only when every surviving candidate agrees on the **full declared probe certificate**
   (the compact cover plus every candidate boundary ±1).
6. **Prior-tier guard:** COMPOSE/BOUND-7 is run first. If its committed program is consistent with
   the independent joint probes, it is retained. This preserves the declared, union, intersection,
   head, and f=0 behaviour and prevents a relational explanation from overwriting an already
   consistent axis solution.

The controller never reads the family label, the hidden set, or the predicate.

## 3. Design

12 fresh seeds from the public drand beacon, 16 tasks per family per seed, **5,952 tasks**, five
arms:

* `REL` — active relational version space;
* `REL_FIXED` — same grammar and initial probes, **no active discrimination** (ablation);
* `COMPOSE` — the previous axis-aligned union/intersection tier;
* `BOUND7` — the hybrid-ladder detect-synth tier;
* `REFUSE` — abstain after the axis audit.

The primary set is seven relational families on which COMPOSE is expected to fail:
`DIFF_LINE_8`, `DIFF_BAND_8_2`, `SUM_BAND_40_80`, `SUM_BAND_96_160`, `SUM_GT_48`,
`PROD_GT_512`, `RATIO_BAND_2_4` (1,344 tasks).

Controls: 13 declared families (length/magnitude tails and length bands, plus head), four axis
cells, four COMPOSE union/intersection families, a wide-declared-lattice **f=0 coincident** family,
and an **out-of-grammar circle** family.

## 4. Results

### 4.1 Primary relational set — H1 ✅

| arm | solve | false commit | abstain | mean labels |
|---|---:|---:|---:|---:|
| **REL** | **1.000** | **0.000** | 0.000 | **44.57** |
| REL_FIXED | 0.000 | 0.000 | 1.000 | 43.00 |
| COMPOSE | 0.000 | **0.429** | 0.571 | 22.00 |
| BOUND7 | 0.000 | **0.429** | 0.571 | 19.29 |
| REFUSE | 0.000 | 0.000 | 1.000 | 9.29 |

REL solved **1,344/1,344** primary tasks with **0** false commits (Wilson 95% lower bound
**0.9971**). COMPOSE and BOUND-7 solved
**0/1,344** and silently false-committed **576/1,344** (42.9%) each. Exact relation kind and
parameter recovery was **1.000** (1,344/1,344).

### 4.2 Active discrimination is causal — H2 ✅

The fixed-probe ablation solved **0/1,344** and abstained on every task. The active arm solved
**1,344/1,344**, a **+1.000** difference. The initial 21 probes alone leave the version space
ambiguous; the discriminating probes are doing the work.

### 4.3 No regression on declared/compositional controls — H3 ✅

| group | REL solve | REL false | REL labels | COMPOSE solve |
|---|---:|---:|---:|---:|
| DECL (13 families, 2,496 tasks) | **1.000** | 0.000 | 49.85 | 1.000 |
| AXIS (4 cells, 768 tasks) | **1.000** | 0.000 | 33.00 | 1.000 |
| COMP (4 families, 768 tasks) | **1.000** | 0.000 | 55.25 | 1.000 |

`HEAD_ONLY` is included in the DECL aggregate and solves 1.000 with 0 false commits. The DECL label
column is the aggregate mean across all 13 declared families.

The prior-tier guard retained COMPOSE whenever its committed program was consistent with the joint
probes. No declared, union, intersection, or head task regressed.

### 4.4 f=0 and out-of-grammar boundaries — H4 ✅

* **`COINCIDENT_WIDE`:** REL false commit **1.000**, solve **0.000**. The f=0 boundary is **not**
  fixed and is reported as unchanged.
* **`OFF_CIRCLE`:** REL false commit **0.000**, abstain **1.000**. An out-of-grammar circle
  relation is correctly refused rather than over-fitted.

### 4.5 Cost — H5 ✅

Primary REL mean labels **44.57 ≤ 70** and **≤ COMPOSE 22.00 + 40**. The relational capability is
real but costs about **twice** the labels of the axis tier. The exact cost is reported, not hidden.

### 4.6 Secondary relation — H6 ✅

`RATIO_GT_3` is already solved by COMPOSE through a spurious magnitude band (COMPOSE solve 1.000,
15 labels). REL also recovers it exactly (solve 1.000, 48 labels, exact relation 1.000), but this is
**not** a capability gain over COMPOSE. It is reported separately and excluded from the primary
claim.

## 5. What genuinely changed

1. **Non-axis-aligned divergences moved from silent false commit to exact recovery.** The primary
   relational set went from **0.000** solve / **42.9%** silent false commit to **1.000** solve /
   **0** false commit.
2. **The composition type and parameters are recovered, not just the hidden outputs.** Exact
   relation kind+parameter recovery is **1.000** on the primary and secondary sets.
3. **Active discrimination is isolated as the causal ingredient.** The fixed-probe ablation solves
   **0.000**; the active arm solves **1.000**.
4. **The prior tier is preserved.** Declared, union, intersection, and head controls remain at
   **1.000** solve with **0** false commits.
5. **The boundaries are stated, not papered over.** f=0 remains a false commit, and an
   out-of-grammar relation is refused.

## 6. Verification

`verify_rel1_offline.py` replays all five arms on all 5,952 tasks, compares every recorded decision,
recomputes every rate, every exact-diagnosis value and every H flag, checks the preregistration and
code hashes, and checks the Merkle root and Ed25519 signature after sealing.

**Pre-seal replay: 65,524 checks, 0 failures — `REL1 VERIFIED`.** The verifier re-executed every
arm on every task and recomputed every reported number. Internal replay is integrity evidence, not
external replication.

## 7. Honest limits

* The relational grammar is **declared and finite**. Exact recovery is recovery *within this
  grammar*, not open-ended relational invention. The parameter grids include the true values by
  construction.
* The f=0 control uses a **wide declared lattice**, because the original `O.build_domain()` is too
  sparse to contain arbitrary joint probes. The original sparse COINCIDENT family is not used as a
  relational f=0 control; with joint probes outside its sparse domain it is not a valid f=0 test.
* `RATIO_GT_3` is already accessible to COMPOSE; it is not a capability delta.
* The relational set is constructed, not a natural-task benchmark. Constructed families; one host;
  one team; **0 external replications**.
* The recorded `ops` count identification, probes, and program evaluations. The REL relation-commit
  branch additionally re-evaluates 21 probes for the prior-tier consistency check (42 ops/task on
  1,536 relation-commit tasks); adding those **64,512 ops** gives an adjusted total of
  **19,821,696**. No hypothesis or order-of-magnitude conclusion changes.
* The labels are the primary cost measure; they are complete.

## 8. Status and exact next objective

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.** No status change.

The next deeper limitation is that the relational grammar is still **monotone and
axis-language**. The next falsifiable step is a **non-monotone / disjunctive relational schema**
(e.g. a ring `r1² <= l²+v² <= r2²`, or an XOR of two inequalities), with the same active
version-space controller:

1. Primary: solve **≥0.50** at false ≤0.01 on a new out-of-grammar family, versus REL-1's expected
   **0.000**.
2. If the relation is not representable, the correct result is **abstention**, not a forced commit.
3. Keep the declared, axis, composition, head, f=0, and out-of-grammar controls.

## 9. Evidence

`REL1_PREREGISTRATION.json/.tsq/.tsr` · `REL1_FREEZE.json` · `REL1_RESULTS.json`
(5,952 rows × 5 arms) · `REL1_STATS.json` · `CHECKPOINT.jsonl` · `run_rel1.py` ·
`verify_rel1_offline.py` + `VERIFY_LOG.txt` · `REPRODUCE.md` · `MERKLE_MANIFEST.json` + Ed25519
signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.

Code: `cain/meta_evo_v10/relational_synth.py`, `cain/meta_evo_v10/compositional_synth.py`,
`cain/meta_evo_v10/multi_axis_v2.py`, `cain/meta_evo_v10/tiered_cover_v2.py`,
`cain/meta_evo_v10/label_bound.py`, `cain/meta_evo_v10/observability_limit.py`.
