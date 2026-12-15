# RSI-REL-3 — piecewise/conditional relational synthesis

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-REL-3-PIECEWISE` · **Prereg SHA-256:** `9001d1a4e907d90c…` (RFC-3161 frozen)
**Verdict:** **`PIECEWISE_SYNTH_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Recorded charged primitive applications: 17,644,992**

---

## 1. Why this study

REL-2 recovers a **single global** non-monotone relation. A piecewise truth changes relation
across declared regions:

```
if len(x) < 24:  400 <= len^2 + max^2 <= 1600
else:            40 <= len + max <= 80
```

A global ring or sum-band can fit one region and fail the other. REL-3 adds a declared piecewise
grammar: split on `len` or `max`, with a declared branch relation on each side.

## 2. Mechanism

`cain/meta_evo_v10/piecewise_synth.py`:

- 8 declared split thresholds on length or magnitude;
- 12 branch relations (rings, additive bands, shifted diagonal, additive ray, ratio band, XOR,
  empty);
- 1,152 piecewise candidates;
- joint probes; active version-space elimination; commit only when all survivors agree;
- REL-2 prior retained only when its global relation agrees with a dedicated cross-region audit;
- otherwise the piecewise grammar is the only tier allowed to commit.

## 3. Design

8 fresh seeds, 12 tasks per family per seed, **4,224 tasks**, 44 families, six arms:
`PW`, `PW_FIXED` (no active discrimination), `REL2`, `COMPOSE`, `BOUND7`, `REFUSE`.

Primary: five piecewise families —
`PW_RING_SUM`, `PW_SUM_RING`, `PW_DIAG_SUM`, `PW_RATIO_SUM`, `PW_XOR_RING`.

Controls: REL-2 rings/XOR, REL-1, declared, axis, union/intersection, head, wide-coincident, and
out-of-grammar checkerboard.

## 4. Results

### 4.1 Piecewise primary — H1 ✅, H2 ✅, H6 ✅

| arm | solve | false commit | abstain | labels | exact piecewise |
|---|---:|---:|---:|---:|---:|
| **PW** | **1.000** | **0.000** | 0.000 | **94.0** | **1.000** |
| PW_FIXED | 0.400 | 0.000 | 0.600 | 93.0 | 0.400 |
| REL2 | 0.000 | 0.000 | 1.000 | 59.0 | 0.000 |
| COMPOSE | 0.400 | **0.400** | 0.200 | 25.4 | 0.000 |
| BOUND7 | 0.200 | **0.400** | 0.400 | 19.4 | 0.000 |
| REFUSE | 0.000 | 0.000 | 1.000 | 6.4 | 0.000 |

REL-3 solved **480/480** piecewise tasks, zero false commits, exact piecewise recovery **480/480**.
Active discrimination is causal: the fixed-probe ablation solves **192/480** (40%), active
**480/480** (+60 pp). REL-2 abstains on every piecewise task; COMPOSE and BOUND-7 false-commit
40% each.

### 4.2 No regression — H3 ✅

| group | PW solve | PW false | PW labels |
|---|---:|---:|---:|
| REL2 rings/XOR | **1.000** | 0.000 | 46.75 |
| REL1 | **1.000** | 0.000 | 47.63 |
| DECL | **1.000** | 0.000 | 49.85 |
| AXIS | **1.000** | 0.000 | 33.00 |
| COMP | **1.000** | 0.000 | 55.25 |
| HEAD | **1.000** | 0.000 | 59.00 |

The REL-2 prior guard retains every previously solved family.

### 4.3 Boundaries — H4 ✅

* `COINCIDENT_WIDE`: false commit **1.000**, solve **0.000** — f=0 remains unbroken.
* `OFF_CHECKER`: abstain **1.000**, false **0.000** — out-of-grammar control is refused.
* COMPOSE's checkerboard positive-hidden solve **1.000** is an over-approximation; it has no exact
  piecewise relation.

### 4.4 Cost — H5 ✅

PW mean labels **94.0 ≤ 140** and **≤ REL2 59.0 + 70**. The piecewise capability costs **1.6×**
REL-2 labels, reported explicitly.

## 5. What genuinely changed

1. Piecewise/conditional relations moved from **0.000** PW solve (REL-2) and **0.400** solve with
   **0.400** false commits (COMPOSE/BOUND-7) to **1.000** solve / **0** false / **1.000** exact.
2. Active discrimination is causal: fixed probes solve **0.400**, active **1.000**.
3. REL-2/REL-1/declared/axis/composition/head behaviour is retained exactly.
4. f=0 and out-of-grammar boundaries remain explicit negatives.

## 6. Verification

`verify_rel3_offline.py` replays all six arms on all 4,224 tasks, compares every decision,
recomputes every rate, exact-piecewise value and H flag, checks prereg/code hashes, and checks the
Merkle root and signature after sealing.

**Pre-seal replay: 54,984 checks, 0 failures — `REL3 VERIFIED`.**

## 7. Honest limits

* The piecewise grammar is **declared and finite**: 8 splits × 12 branch relations. It is not
  open-ended piecewise invention.
* An invalid first attempt was stopped by a hidden-generator sampling bug after three seeds; its
  partial rows are preserved in `CHECKPOINT_ATTEMPT1_INVALID.jsonl` and excluded from every
  statistic. Fresh test seeds were refrozen before the confirmatory run.
* The piecewise labels (94) are 1.6× REL-2; the capability is not free.
* Constructed families; one host; one team; **0 external replications**.

## 8. Status and exact next objective

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.** No status change.

The remaining limitation is that the **split variable is one declared coordinate**. The next
falsifiable step is a **multi-region / recursive piecewise programme**: two or more sequential
splits, with a pre-registered abstention rule when regions are not identifiable. Primary:
exact recovery **≥0.50** at false ≤0.01 on a two-split family, versus REL-3's expected **0.00**.

## 9. Evidence

`REL3_PREREGISTRATION.json/.tsq/.tsr` · `REL3_FREEZE.json` · `REL3_RESULTS.json`
(4,224 rows × 6 arms) · `REL3_STATS.json` · `CHECKPOINT.jsonl` ·
`CHECKPOINT_ATTEMPT1_INVALID.jsonl` · `run_rel3.py` · `verify_rel3_offline.py` +
`VERIFY_LOG.txt` · `REPRODUCE.md` · Merkle manifest + Ed25519 signature · `SHA256SUMS.txt` ·
`PUBLICATION_LOG.json`.

Code: `cain/meta_evo_v10/piecewise_synth.py`, `nonmonotone_synth.py`, `relational_synth.py`,
`compositional_synth.py`, `multi_axis_v2.py`, `tiered_cover_v2.py`, `label_bound.py`,
`observability_limit.py`.
