# RSI-REL-2 — non-monotone relational synthesis: rings and XOR

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-REL-2-NONMONOTONE` · **Prereg SHA-256:** `427615d936a087b8…`
(RFC-3161 frozen before test seeds)
**Verdict:** **`NONMONOTONE_SYNTH_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Recorded charged primitive applications: 18,810,240**

---

## 1. Why this study

REL-1's grammar is **monotone**: shifted lines, additive bands/rays, product rays and ratio
bands. Two non-monotone forms are outside it:

```
RING:  r1^2 <= len(x)^2 + max|x|^2 <= r2^2
XOR:   (len(x) < a) XOR (max|x| < b)
```

REL-1 false-commits a ring as an additive `sum_band` and abstains on XOR. The cycle extends the
declared grammar and runs the same active version space over the extended set. It also separates
**positive-hidden solve** from **exact relation recovery**, because a union over-approximation can
be correct on divergence-only hidden examples.

## 2. Mechanism

`cain/meta_evo_v10/nonmonotone_synth.py`:

1. REL-1 candidates **plus** rings and XOR half-plane tests (442 candidates total).
2. Joint probes `x = [v]*l`; each probe eliminates inconsistent candidates.
3. The next probe is chosen to **split the surviving candidates**.
4. Commit only when every survivor agrees on the full probe certificate.
5. Prior-tier guard: COMPOSE/BOUND-7 is retained whenever its committed program is consistent with
   the independent joint probes.
6. Exact relation recovery is scored separately from positive-hidden solve.

## 3. Design

10 fresh seeds from the public drand beacon, 12 tasks per family per seed, **4,680 tasks**, 39
families, six arms:

* `REL2` — extended active version space;
* `REL2_FIXED` — same grammar and initial probes, no active discrimination (ablation);
* `REL1` — monotone relational grammar;
* `COMPOSE` — axis-aligned union/intersection tier;
* `BOUND7` — hybrid-ladder detect-synth tier;
* `REFUSE` — abstain after the axis audit.

Primary capability delta: **five rings** (600 tasks), where the prior tiers fail. XOR (360 tasks)
is scored by **exact relation recovery**, not positive-only solve.

## 4. Results

### 4.1 Rings — H1 ✅, H2 ✅

| arm | solve | false commit | abstain | mean labels | exact relation |
|---|---:|---:|---:|---:|---:|
| **REL2** | **1.000** | **0.000** | 0.000 | **46.0** | **1.000** |
| REL2_FIXED | 0.600 | 0.000 | 0.400 | 45.0 | 0.600 |
| REL1 | 0.000 | **0.400** | 0.600 | 42.8 | 0.000 |
| COMPOSE | 0.052 | **0.348** | 0.600 | 21.0 | 0.000 |
| BOUND7 | 0.000 | 0.000 | 1.000 | 11.6 | 0.000 |
| REFUSE | 0.000 | 0.000 | 1.000 | 8.0 | 0.000 |

REL-2 solved **600/600** rings with **0** false commits and **1.000** exact relation recovery
(Wilson 95% lower bound **0.9936**). REL-1 false-committed **240/600** as `sum_band`; COMPOSE
false-committed **209/600** and solved only **31/600** by positive-hidden coincidence. The fixed
ablation solves **360/600** — some rings are identified by the initial probes alone — but active
discrimination is required for the remaining **240/600** (REL2 +0.400).

### 4.2 XOR — H3 ✅

| arm | positive solve | exact relation | mean labels |
|---|---:|---:|---:|
| **REL2** | **1.000** | **1.000** | **48.0** |
| REL2_FIXED | 0.000 | 0.000 | 46.0 |
| REL1 | 0.000 | 0.000 | 43.0 |
| COMPOSE | **1.000** | **0.000** | 22.0 |
| BOUND7 | 0.000 | 0.000 | 12.0 |

COMPOSE's union **over-approximates** XOR: it predicts divergence when *both* half-planes hold, so
it is correct on the divergence-only hidden examples but never recovers the exact XOR. REL-2
recovers the exact XOR relation **360/360** (Wilson 95% lower bound **0.9894**). Positive-hidden
solve is therefore **not** accepted as exact capability for XOR.

### 4.3 No regression — H4 ✅

| group | REL2 solve | REL2 false | REL2 labels | prior best |
|---|---:|---:|---:|---:|
| REL1 primary (8 families, 960 tasks) | **1.000** | 0.000 | 47.63 | REL1 1.000 |
| DECL (13 families, 1,560 tasks) | **1.000** | 0.000 | 49.85 | COMPOSE 1.000 |
| AXIS (4 cells, 480 tasks) | **1.000** | 0.000 | 33.00 | COMPOSE 1.000 |
| COMP (4 families, 480 tasks) | **1.000** | 0.000 | 55.25 | COMPOSE 1.000 |
| HEAD_ONLY (120 tasks) | **1.000** | 0.000 | 59.00 | COMPOSE 1.000 |

The unified version space retains REL-1 exactly on its own primary set (exact relation 1.000) and
does not regress any declared, axis, union/intersection, or head control.

### 4.4 Boundaries — H5 ✅

* **`COINCIDENT_WIDE`:** REL2 false commit **1.000**, solve **0.000**. The f=0 boundary remains
  unbroken.
* **`OFF_CHECKER`:** REL2 abstains **1.000** with **0.000** false commits and **0** relation
  commits. COMPOSE's union solves the positive-only checkerboard hidden set (**1.000**) but has
  **0.000** exact relation recovery — another over-approximation, not a discovery.

### 4.5 Cost — H6 ✅

RING REL2 mean labels **46.0 ≤ 80** and **≤ COMPOSE 21.0 + 50**. XOR mean **48.0 ≤ 80**. The
non-monotone capability costs about **2.2×** the axis-tier labels. The cost is reported, not hidden.

## 5. What genuinely changed

1. **Rings moved from false commit/abstention to exact recovery:** REL-2 **1.000** solve / **0**
   false / **1.000** exact, versus REL-1 **0.000** solve / **0.400** false and COMPOSE
   **0.052** solve / **0.348** false.
2. **XOR is recovered exactly**, while COMPOSE only produces a positive-hidden over-approximation.
3. **The active version space is causal for the hard rings:** fixed probes solve 0.600; active
   probes raise this to 1.000.
4. **REL-1 capability is retained exactly**, and declared/axis/composition/head controls do not
   regress.
5. **The f=0 and out-of-grammar boundaries remain explicit negatives**, not claimed successes.

## 6. Verification

`verify_rel2_offline.py` replays all six arms on all 4,680 tasks, compares every recorded decision,
recomputes every rate, exact-recovery value and H flag, checks the preregistration and code hashes,
and checks the Merkle root and Ed25519 signature after sealing.

**Pre-seal replay: 60,912 checks, 0 failures — `REL2 VERIFIED`.** The verifier re-executed every
arm on every task and recomputed every reported number. Internal replay is integrity evidence, not
external replication.

## 7. Honest limits

* The grammar is **declared and finite**; exact recovery is exact *within this grammar*. Ring/XOR
  parameters are on declared grids that include the true values.
* Hidden examples contain divergence only. COMPOSE's union is correct on positive-only XOR and
  checkerboard hidden sets; that is why exact relation recovery, not positive solve, is the primary
  XOR endpoint.
* The fixed-probe ablation solves **60%** of rings, not 0%; active discrimination matters for the
  remaining 40%, not for every ring.
* `OFF_CHECKER` is a single out-of-grammar control. Constructed families; one host; one team;
  **0 external replications**.
* Recorded ops count identification, probes and program evaluations. The relation-commit branches
  additionally re-evaluate the prior-tier programme for the consistency check: 48 ops/task for
  REL2/REL2_FIXED (1,920 + 600 tasks) and 42 ops/task for REL1 (1,200 tasks). Adding **171,360 ops**
  gives an adjusted total of **18,981,600**. No conclusion changes.

## 8. Status and exact next objective

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.** No status change.

The remaining limitation is that ring and XOR are still **single global predicates**. The next
falsifiable step is a **piecewise / conditional relational programme**: different relations on
different declared regions (for example a ring in one half-plane and a band in the other). Primary:
exact recovery **≥0.50** at false ≤0.01 on a new piecewise family, versus REL-2's expected **0.00**.
If the piecewise relation is not identifiable, the correct result is abstention, not a forced
global fit.

## 9. Evidence

`REL2_PREREGISTRATION.json/.tsq/.tsr` · `REL2_FREEZE.json` · `REL2_RESULTS.json`
(4,680 rows × 6 arms) · `REL2_STATS.json` · `CHECKPOINT.jsonl` · `run_rel2.py` ·
`verify_rel2_offline.py` + `VERIFY_LOG.txt` · `REPRODUCE.md` · `MERKLE_MANIFEST.json` + Ed25519
signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.

Code: `cain/meta_evo_v10/nonmonotone_synth.py`, `cain/meta_evo_v10/relational_synth.py`,
`cain/meta_evo_v10/compositional_synth.py`, `cain/meta_evo_v10/multi_axis_v2.py`,
`cain/meta_evo_v10/tiered_cover_v2.py`, `cain/meta_evo_v10/label_bound.py`,
`cain/meta_evo_v10/observability_limit.py`.
