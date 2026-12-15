# RSI-OBS-1 — observability of class error: support mass, probe design, and the f = 0 limit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OBS-1-OBSERVABILITY-LAW` · **Attempt 2** (attempt 1 invalidated, preserved) · **Prereg SHA-256:** `299f53ac86fea210…` (RFC-3161 frozen at `https://timestamp.sectigo.com` before the attempt-2 test seeds ran)
**Verdict:** **`OBSERVABILITY_LAW_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 7,038,114 (all arms)**

---

## 1. The question the prior cycles left open

RSI-VALID-1 and RSI-CRITIC-1 established that a post-singleton falsification probe repairs the
coverage masquerade. RSI-ADEQ-1 then showed that a truth agreeing on every *observable* input and
differing only on hidden data defeats every arm. Those results are binary: a probe either catches
the error or it does not.

The open question is quantitative:

> If the truth differs from the committed program on a fraction **f** of the declared observation
> space, how many labels are needed to detect it? When does a **designed** probe beat **random**
> sampling? What happens at **f = 0**?

This study makes *f* an experimental variable. The truth is `sum(x)` on the head of a declared
finite space and `sum(x)+1` on a divergence set of measured support mass *f*. The gate may not read
hidden data, the divergence predicate, or the family label; it only receives the declared space.

## 2. Design

* **Declared space:** 734 finite inputs — lengths 1..128 × 5 deterministic patterns, plus magnitude
  ladders (1 … 2049) at lengths 1, 2, 4, …, 128. Fixed before any task.
* **Divergence families (14):**
  * 5 length tails (`len(x) > L`, L = 40, 64, 96, 120, 126; f = 0.632 … 0.030)
  * 4 magnitude tails (`max|x| > M`, M = 9, 65, 513, 1025; f = 0.574 … 0.011)
  * 3 interior bands (`a ≤ len(x) ≤ b`; f = 0.116, 0.116, 0.102)
  * `COINCIDENT` (truth = sum on every observable input, +1 on hidden; f = 0)
  * `HEAD_ONLY` (no divergence; false-alarm control)
* **Arms (7):** `BASE` (no gate), `R1`, `R8` (uniform random declared-space probes), `EXT1`
  (one hypothesis-indexed extremal probe: max |`id:sum`|), `EXT8` (extremal + 7 random),
  `HEAD8` (8 visible-support probes — designed but misaligned), `ORACLE1` (one probe from the
  divergence band; diagnostic upper bound, not deployable).
* **Sample:** 12 fresh drand seeds (namespace `obs1b`), 16 tasks per family per seed = 2,688 tasks,
  18,816 arm-task evaluations. Attempt-1 seeds excluded.
* **Primary endpoint:** small-*f* tail detection (f ≤ 0.03: `TAIL_LEN_126`, `TAIL_MAG_513`,
  `TAIL_MAG_1025`), `EXT1` vs `R8`, paired exact McNemar; false-commit and detection per label.
* **Calibration endpoint:** finite-population prediction `1 − C(N−K, r)/C(N, r)` for the random
  arms, with a pre-registered ±0.10 tolerance on every tail family.

## 3. Results

### 3.1 Primary — small-support tails (n = 576)

| arm | detection | false commits | labels/task |
|---|---:|---:|---:|
| `BASE` | 0.000 | **1.000** | 0 |
| `R8` (8 random) | **0.160** | 0.840 | 8 |
| **`EXT1` (1 extremal)** | **1.000** | **0.000** | **1** |

Wilson 95 % CI for `EXT1`: [0.9934, 1.0000]; for `R8`: [0.1321, 0.1919].
Paired McNemar: **484 tasks detected by `EXT1` only, 0 by `R8` only; p = 4.00 × 10⁻¹⁴⁶**.
Detection per label: `EXT1` 1.000, `R8` 0.020 — a **50×** advantage at this support mass.

### 3.2 Support-mass calibration

The random gate follows the finite-population law. Observed vs predicted detection:

| family | f | pred R1 | obs R1 | pred R8 | obs R8 |
|---|---:|---:|---:|---:|---:|
| TAIL_LEN_40 | 0.6322 | 0.632 | 0.656 | 1.000 | 1.000 |
| TAIL_LEN_64 | 0.4523 | 0.452 | 0.479 | 0.992 | 0.995 |
| TAIL_LEN_96 | 0.2343 | 0.234 | 0.245 | 0.883 | 0.896 |
| TAIL_LEN_120 | 0.0708 | 0.071 | 0.083 | 0.446 | 0.427 |
| TAIL_LEN_126 | 0.0300 | 0.030 | 0.042 | 0.217 | 0.161 |
| TAIL_MAG_9 | 0.5736 | 0.574 | 0.661 | 0.999 | 1.000 |
| TAIL_MAG_65 | 0.3120 | 0.312 | 0.349 | 0.951 | 0.953 |
| TAIL_MAG_513 | 0.0218 | 0.022 | 0.021 | 0.162 | 0.219 |
| TAIL_MAG_1025 | 0.0109 | 0.011 | 0.021 | 0.084 | 0.099 |

Maximum absolute calibration error: **0.088** (TAIL_MAG_9, R1), inside the ±0.10 bound. The
random gate is not merely "worse"; it behaves as the support-mass law predicts.

### 3.3 Alignment boundary — interior bands (n = 576)

| arm | detection | false commits |
|---|---:|---:|
| `EXT1` (extremal) | **0.000** | 1.000 |
| `R8` (8 random) | 0.620 | 0.380 |
| `ORACLE1` (in-band) | **1.000** | 0.000 |

The extremal probe that wins on tails is **useless** on an interior band: the error is real, but
the design points away from it. `ORACLE1` vs `EXT1`: 576/0, p = 8.09 × 10⁻¹⁷⁴. Probe design is
not a general free lunch; it is a bet on where the error lives.

### 3.4 The f = 0 limit and the false-alarm control

* `COINCIDENT` (n = 192): every arm detection **0.000**, false-commit **1.000**. If the truth
  agrees on every observable input and differs only on hidden data, no observable probe can
  detect it. This is the information-theoretic boundary relative to the declared space.
* `HEAD_ONLY` (n = 192): every arm detection 0.000, false-commit 0.000, solve 1.000. The gates do
  not over-reject a correct program.

### 3.5 Axis generality and cost

`EXT1` detection is 1.000 on both length and magnitude tails. Small-*f* `R8` detection is 0.161
(length) and 0.159 (magnitude), so the random-support failure is not axis-specific. `EXT1` uses
one label; `R8` uses eight.

## 4. Verdict

All eight preregistered hypotheses hold:

* **H1** small-*f* `EXT1` detection 1.000, false 0.000; `BASE` false 1.000.
* **H2** `R8` detection 0.160 ≤ 0.25; `EXT1 − R8` = 0.840; McNemar p ≈ 4 × 10⁻¹⁴⁶.
* **H3** all tail calibrations within ±0.10 (max 0.088).
* **H4** band `EXT1` 0.000, `ORACLE1` 1.000; p ≈ 8 × 10⁻¹⁷⁴.
* **H5** coincident: every arm 0.000 detection, 1.000 false.
* **H6** head-only: every arm 0 false alarm, solve 1.000.
* **H7** both axes: `EXT1` 1.000; small-*f* `R8` ≤ 0.25.
* **H8** `EXT1` detection per label ≥ 5× `R8` (observed 50×).

**The law:** random probing detects a divergence of support mass *f* with probability
`1 − (1−f)^r`; a designed extremal probe detects an aligned tail in one label; a misaligned
design detects nothing; at *f = 0* every observable method fails. The cost of observability is
therefore **support mass × probe alignment**, not probe count alone.

## 5. What this changes

1. It quantifies the residual that VALID-1/CRITIC-1 repaired. The previous "one probe fixes the
   masquerade" result is a special case: the error was in an aligned tail and one extremal probe
   found it.
2. It gives an operational rule: to catch a tail error, use an extremal probe; to catch an
   interior error, use random coverage with ~`log(1−δ)/log(1−f)` labels or a structured cover.
   Neither is universally superior.
3. It makes *f = 0* the explicit boundary. A mechanism that claims to detect a coincident
   divergence is either using hidden information or misreporting.
4. It provides a reusable **observability benchmark**: 14 families graded by support mass and
   alignment, with head-only and coincident controls.

## 6. Honest limits

* Constructed truth family and declared space; one program class (`id:sum`), one host, one team;
  **0 external replications**.
* The result is about **detection/abstention**, not solving. Once detected, the truth
  `sum+1[divergent]` is not in `BASE ∪ INV`, so the controller abstains rather than identifies it.
  Schema synthesis is the next line (VALID-1's guarded-extension pilot solves 85/85 on its
  family; this study does not test it).
* `ORACLE1` is a diagnostic upper bound that knows the band; it is not a deployable mechanism.
* The ±0.10 calibration bound is a pre-registered tolerance, not a proof of the law for all
  finite populations. The observed law is consistent with the hypergeometric prediction.
* Attempt 1 is **invalid** and preserved in `ATTEMPT1_INVALID/`: the gate RNG was not task-indexed,
  so samples within a seed/family were not independent. Attempt 2 uses fresh seeds and the fix.
  This is recorded so the failed run is not cited.

## 7. Verification

The independent verifier re-derives every row invariant, per-family rate, calibration prediction
and H flag from the raw rows; independently checks `correct` from the committed program's hidden
behaviour; validates the coincident and head-only constructions; and deterministically replays
all 18,816 arm-task evaluations. Merkle manifest and Ed25519 signature are checked after sealing.
Internal integrity is not external replication.

## 8. Status and exact next objective

No AGI, RSI or Level-E status change:

> **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Next objective.** Turn detection into identification: a **falsification-seeded guarded
extension** that uses the detected witness to synthesize a schema for the divergence, compared
with (a) blind enumeration, (b) always-extend, and (c) the withheld-witness negative control, on
a mixed support-mass/alignment family. Primary endpoint: solve ≥ 0.90 at false-commit ≤ 0.01
with ≤ 2 labels after detection, compute-matched; the f = 0 coincident control must still defeat
every arm. This should be combined with VALID-1's guarded-extension pilot, not run as a duplicate.

## 9. Evidence

`OBS1_PREREGISTRATION.json/.tsq/.tsr` · `OBS1_RESULTS.json` (2,688 raw rows × 7 arms) ·
`OBS1_STATS.json` · `run_obs1.py` · `verify_obs1_offline.py` + `VERIFY_LOG.txt` ·
`MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt` · `ATTEMPT1_INVALID/` (preserved
invalid run).
Code: `cain/meta_evo_v10/observability_limit.py`, `cain/meta_evo_v10/separating_certificate.py`,
`cain/meta_evo_v10/query_or_invent.py`.
