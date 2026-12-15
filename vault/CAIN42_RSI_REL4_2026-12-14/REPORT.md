# RSI-REL-4 — two-split multi-region relational synthesis

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-REL-4-MULTIREGION` · **Prereg SHA-256:** `3bf1dd83b7853257…` (RFC-3161 frozen)
**Verdict:** **`MULTIREGION_SYNTH_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Recorded charged primitive applications: 22,671,552**

---

## 1. Why this study

REL-3 learns **one split** and two branch relations. REL-4 declares a recursive piecewise form:

```
if len(x) < t1:       A
elif max|x| < t2:     B
else:                 C
```

REL-3's one-split predicate cannot represent this; COMPOSE/BOUND-7 false-commit or abstain.

## 2. Mechanism

`cain/meta_evo_v10/multiregion_synth.py`:

- 4 first-split thresholds on length × 3 second-split thresholds on magnitude;
- 10 branch relations (rings, additive bands, shifted diagonal, XOR, ratio bands);
- 12,000 declared multi-region candidates;
- active version-space elimination with a compact 377-point certificate;
- REL-3 prior retained only when its piecewise predicate agrees on a three-region audit;
- otherwise the multi-region grammar is the only tier allowed to commit.

## 3. Design

8 fresh seeds, 12 tasks per family per seed, **4,512 tasks**, 39 families, six arms:
`MR`, `MR_FIXED`, `REL3`, `REL2`, `COMPOSE`, `BOUND7`.

Primary: three multi-region families —
`MR_RING_SUM_DIAG`, `MR_SUM_RING_XOR`, `MR_DIAG_RATIO_SUM`.

Controls: REL-3 piecewise, REL-2 rings/XOR, REL-1, declared, axis, composition, head,
wide-coincident and out-of-grammar checkerboard.

## 4. Results

### 4.1 Multi-region primary — H1 ✅, H2 ✅, H6 ✅

| arm | solve | false | abstain | labels | exact multi-region |
|---|---:|---:|---:|---:|---:|
| **MR** | **1.000** | **0.000** | 0.000 | **148.33** | **1.000** |
| MR_FIXED | 0.333 | 0.000 | 0.667 | 147.67 | 0.333 |
| REL3 | 0.000 | 0.000 | 1.000 | 105.67 | 0.000 |
| REL2 | 0.000 | 0.000 | 1.000 | 71.67 | 0.000 |
| COMPOSE | 0.000 | **1.000** | 0.000 | 31.67 | 0.000 |
| BOUND7 | 0.000 | **0.667** | 0.333 | 21.33 | 0.000 |

MR solved **288/288** multi-region tasks, zero false commits, exact recovery **288/288**. The
fixed-probe ablation solves **96/288**; active discrimination supplies **+0.667**.

### 4.2 No regression — H3 ✅

| group | MR solve | MR false | MR labels |
|---|---:|---:|---:|
| REL3 piecewise | **1.000** | 0.000 | 94.00 |
| REL2 rings/XOR | **1.000** | 0.000 | 46.75 |
| REL1 | **1.000** | 0.000 | 47.63 |
| DECL | **1.000** | 0.000 | 49.85 |
| AXIS | **1.000** | 0.000 | 33.00 |
| COMP | **1.000** | 0.000 | 55.25 |
| HEAD | **1.000** | 0.000 | 59.00 |

The REL-3 prior guard retains every previously solved family.

### 4.3 Boundaries — H4 ✅

* `COINCIDENT_WIDE`: false commit **1.000**, solve **0.000** — f=0 unbroken.
* `OFF_CHECKER`: abstain **1.000**, false **0.000**.
* COMPOSE's checkerboard positive-hidden solve **1.000** is an over-approximation; no exact
  multi-region relation is recovered.

### 4.4 Cost — H5 ✅

MR mean labels **148.33 ≤ 190** and **≤ REL3 105.67 + 110**. The multi-region capability costs
**1.4×** the REL-3 labels and **1.57×** REL-2.

## 5. What genuinely changed

1. Two-split multi-region relations moved from **0.000** solve (REL-3/REL-2) and **0.000 with
   false commits 0.667–1.000** (BOUND-7/COMPOSE) to **1.000** solve / **0** false / **1.000**
   exact.
2. Active discrimination is causal: fixed **0.333**, active **1.000**.
3. REL-3, REL-2, REL-1, declared, axis, composition and head behaviour is retained exactly.
4. f=0 and out-of-grammar boundaries remain explicit negatives.

## 6. Verification

`verify_rel4_offline.py` replays all six arms on all 4,512 tasks, compares every decision,
recomputes every rate, exact-multiregion value and H flag, checks prereg/code hashes, and checks
the Merkle root and signature after sealing.

**Pre-seal replay: 79 checks, 0 failures — `REL4 VERIFIED`.**

## 7. Honest limits

* The multi-region grammar is **declared and finite**: 12 split pairs × 1,000 branch triples from
  10 branch relations. It is not open-ended recursive programme invention.
* An invalid first attempt was stopped by a narrow-region sampling bug after three seeds; its
  partial rows are preserved in `CHECKPOINT_ATTEMPT1_INVALID.jsonl` and excluded from every
  statistic. Fresh test seeds were refrozen before the confirmatory run.
* The labels are high (148); the capability is not cheap.
* Constructed families; one host; one team; **0 external replications**.

## 8. Status and exact next objective

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.** No status change.

The remaining limitation is that splits are still **declared, ordered coordinates**. The next
falsifiable step is **adaptive recursive splitting**: choose the next split from the observed
residual rather than a fixed `len`-then-`max` order, with a pre-registered abstention rule when
the residual is not identifiable. Primary: exact recovery **≥0.50** at false ≤0.01 on a
three-level family, versus REL-4's expected **0.00**.

## 9. Evidence

`REL4_PREREGISTRATION.json/.tsq/.tsr` · `REL4_FREEZE.json` · `REL4_RESULTS.json`
(4,512 rows × 6 arms) · `REL4_STATS.json` · `CHECKPOINT.jsonl` ·
`CHECKPOINT_ATTEMPT1_INVALID.jsonl` · `run_rel4.py` · `verify_rel4_offline.py` +
`VERIFY_LOG.txt` · `REPRODUCE.md` · Merkle manifest + Ed25519 signature · `SHA256SUMS.txt` ·
`PUBLICATION_LOG.json`.

Code: `cain/meta_evo_v10/multiregion_synth.py`, `piecewise_synth.py`, `nonmonotone_synth.py`,
`relational_synth.py`, `compositional_synth.py`, `multi_axis_v2.py`, `tiered_cover_v2.py`,
`label_bound.py`, `observability_limit.py`.
