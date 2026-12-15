# RSI-AUDIT-2 — two hidden-region types: candidate-complement vs cover-complement, and no universal audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AUDIT-2-TWO-REGIONS` · **Prereg SHA-256:** `735704103a9a98ab…` (RFC-3161 frozen before test seeds)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H3 ❌ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 18,039,892 (all arms)**

---

## 1. The question

AUDIT-1 audited the **candidate-complement** `B = D \ union(S_i)` and turned an undeclared
length-band error into safe refusal. But an error can also hide **inside** a declared candidate,
outside the cover’s actual probes. Example: a magnitude band `20 ≤ max|x| ≤ 38` lies inside the
declared tail `max|x| > 9`, so it is absent from `B`; the cover’s extremal probe (max 2049) is not
in the band and misses it.

Are these distinct hidden regions, and can any single audit pool cover both?

## 2. Design

* **Pools:** `CAND = D \ union(S_i)` (127 inputs); `COVER = D \ cover_probe_indices` (730 inputs;
  the BOUND-1 B-cover uses probes `[193,543,393,733]`); `PORT = 2 CAND + 2 COVER`.
* **Held-out geometries (none in the declared candidate sets):**
  `BAND_LEN_20_38`, `HELD_MAG_20_38`, `HELD_HEAD_1_10`, `HELD_SPARSE_MOD7_3`,
  `HELD_TWO_20_25_60_65`.
* **Policies:** `DP4A/B` (cover only), `CAND4A/B`, `COVER4A/B`, `PORT4A/B`, `EXT16`, `ORACLE1`.
* **Sample:** 12 fresh drand seeds (namespace `audit2`), 19 families × 16 tasks = **3,648
  tasks**, 36,480 arm-task evaluations.

## 3. Results

### 3.1 The two regions are real — H1 ✅, H2 ✅

| held-out type | DP4 false | CAND4 detect / false | COVER4 detect / false | PORT4 detect / false |
|---|---:|---:|---:|---:|
| `BAND_LEN_20_38` | 1.000 | **0.786 / 0.214** | 0.438 / 0.562 | 0.688 / 0.312 |
| `HELD_MAG_20_38` | 1.000 | **0.000 / 1.000** | **0.208 / 0.792** | 0.182 / 0.818 |
| `HELD_HEAD_1_10` | 1.000 | **0.922 / 0.078** | 0.432 / 0.568 | 0.786 / 0.214 |
| `HELD_SPARSE_MOD7_3` | **0.000** (cover hit) | 1.000 / 0.000 | 1.000 / 0.000 | 1.000 / 0.000 |
| `HELD_TWO_20_25_60_65` | 1.000 | 0.312 / 0.688 | 0.312 / 0.688 | 0.365 / 0.635 |

* **Ontology gaps** (length band, head): CAND4 reduces false commits to 0.214 / 0.078.
* **Cover gap** (magnitude band): CAND4 is **exactly blind** (0.000 detection, 1.000 false);
  COVER4 is the only pool that sees it at all (0.208 vs 0.000), satisfying H2’s +0.20 margin.
* **Cover-aligned** (sparse mod-7): the cover itself detects all tasks (DP4 1.000); no audit is
  needed. This is a third category.
* **Mixed** (two-band): both pools are weak (~0.31); the portfolio is only 0.365.

### 3.2 No universal pool — H4 ✅

CAND4 fails the cover gap (MAG false 1.000). COVER4 fails the ontology gaps (length false 0.562,
head 0.568, two-band 0.688). PORT4 is intermediate but still fails MAG (0.818) and TWO (0.635).
No single pool achieves false ≤ 0.30 on all five types.

### 3.3 Coverage law — H3 ❌ on one cell

The finite-population prediction `1 − C(N−K,4)/C(N,4)` (K = |S ∩ pool|) matches seven of eight
cells within ±0.10:

| type | CAND pred / obs | COVER pred / obs |
|---|---:|---:|
| length | 0.804 / 0.786 | 0.470 / 0.438 |
| magnitude | 0.000 / 0.000 | **0.312 / 0.208** |
| head | 0.930 / 0.922 | 0.432 / 0.432 |
| two-band | 0.331 / 0.312 | 0.340 / 0.312 |

The magnitude COVER cell is **−0.104**, just outside the preregistered ±0.10 bound (≈3σ at n=192).
The bound is **not** relaxed; H3 is reported failed. The law is otherwise supported.

### 3.4 Declared cost and boundaries — H6 ✅, H7 ✅

On mixture B (20 % no-error): `DP4B` 2.867 labels; `CAND4B`/`COVER4B`/`PORT4B` **3.667**
(+0.800); divergent detection **1.0000**. On mixture A (40 % no-error): 3.067 → **4.667**
(+1.600), detection 1.0000. The audit runs only when the cover finds nothing.

`COINCIDENT`: every arm false 1.000. `HEAD_ONLY`: every arm false 0.000, solve 1.000.

## 4. What genuinely changed

1. **A taxonomy of hidden regions.** An error can be an *ontology gap* (outside all candidates),
   a *cover gap* (inside a candidate but outside the cover probes), a *cover hit* (caught by the
   cover), or *coincident* (f=0, invisible). These require different audit distributions.
2. **The candidate-complement is not a general open-world safety net.** It is blind to the
   magnitude-band cover gap by construction.
3. **The cover-complement sees cover gaps but is inefficient** (730-input pool), and it is worse
   than CAND on ontology gaps.
4. **No single pool is universal.** A portfolio helps but does not solve the coverage problem.

## 5. Honest limits

* One preregistered coverage-law cell failed (MAG COVER, −0.104); the law is not claimed as exact.
* One held-out geometry per category; constructed families; one program class (`id=sum`); one
  host; **0 external replications**.
* The audit **refuses**, it does not solve undeclared types.
* The cover probes are those of the B-prior cover; a different prior may move the cover gap.

## 6. Exact next objective

**Candidate-stratified cover audit.** Allocate 4 probes by declared-candidate stratum (e.g., one
per tail family group and one per band) instead of uniformly over the 730-input cover complement,
so a sub-candidate gap is sampled with roughly equal probability across candidates, plus one CAND
probe for ontology gaps. Primary endpoint: on the five held-out types, minimum detection across
types ≥ 0.50 at ≤4 labels, with MAG ≥ 0.50 (COVER4 0.208) and length/head ≥ 0.70; compare against
the best single pool and the 2+2 portfolio. Negative controls: coincident (f=0) must still defeat
every arm; head-only no false alarms. This directly addresses the no-universal-pool result without
duplicating the schema/axis-invention line.

## 7. Evidence

`AUDIT2_PREREGISTRATION.json/.tsq/.tsr` · `AUDIT2_RESULTS.json` (3,648 rows × 10 policies) ·
`AUDIT2_STATS.json` · `run_audit2.py` · `verify_audit2_offline.py` + `VERIFY_LOG.txt` ·
`MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/audit_regions.py`, `cain/meta_evo_v10/label_bound.py`,
`cain/meta_evo_v10/observability_limit.py`, `cain/meta_evo_v10/ontology_audit.py`,
`cain/meta_evo_v10/probe_policy.py`.
