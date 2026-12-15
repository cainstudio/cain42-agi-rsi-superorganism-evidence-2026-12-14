# RSI-BOUND-1 — exact belief-state cover: a 4-label universal cover of the declared error ontology, bounded by ontology shift

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BOUND-1-BELIEF-STATE-COVER` · **Prereg SHA-256:** `507ca3db72a0f819…` (RFC-3161 frozen before the test seeds)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ❌ H7 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 12,153,332 (all arms)**

---

## 1. The question

POL-1 showed that alignment is unidentifiable from observable data and that the fixed `EXT16`
hedge is detection-near-optimal but costs **3.52×** the family-aware oracle's labels. The open
question was whether that gap is **information-theoretic** or **policy suboptimality**.

This study computes the exact optimal label-dependent policy. The hidden state is one of the
declared divergence candidates `S_i` with mixture prior `w_i`; a probe returns *detected* iff it
lies in `S_i`. The belief state is the subset of candidates still possible, so the finite-horizon
DP is exact:

```
V_0(S) = 0
V_r(S) = max_p [ q(p,S) + (1-q(p,S)) · V_{r-1}(S \ H_p) ]
```

`V_4(full)` is the maximum detection probability achievable with 4 labels under the declared
prior. The DP also yields the optimal probe plan.

## 2. Design

* **Declared ontology:** the 12 nonempty OBS-1 families (9 tails, 3 bands) + coincident + head.
  32 unique hit patterns over 734 declared inputs.
* **Priors:** A (tail .3 / band .3 / coincident .2 / head .2); B (.6/.2/.1/.1).
* **Policies:** `BASE`, `EXT8`, `EXT16`, `SEQ8T25`, **`DP4A`/`DP4B`** (4-label DP under prior A/B),
  `ORACLE_POLICY` (family-aware diagnostic), `ADAPT_RIVAL`, `ORACLE1`.
* **Held-out family:** an interior band `len 20..38`, **not** in the DP candidate sets. It tests
  whether the cover generalizes to an undeclared error type.
* **Sample:** 12 fresh drand seeds (namespace `bound1`), 15 families × 16 tasks = **2,880 tasks**,
  25,920 arm-task evaluations.

## 3. Results

### 3.1 The DP cover is perfect within the declared ontology — H1 ✅

`curve_A[4] = 0.6` and `curve_B[4] = 0.8`, exactly the nonempty prior mass: 4 labels suffice to
detect **any** declared nonempty divergence. Empirical divergent-task detection:
`DP4A = 1.0000`, `DP4B = 1.0000`.

The 4-probe cover is concrete: one long/large-magnitude probe hits all 9 tails; one probe in each
declared band hits the 3 bands. Per-family labels are 1–4.

### 3.2 Label efficiency — H2 ✅, H3 ✅

**Test A:**

| policy | divergent detection | full-mixture labels | false |
|---|---:|---:|---:|
| `EXT16` (fixed) | 0.9201 | 9.253 | 0.0799 |
| `EXT8` | 0.7943 | 5.300 | 0.2057 |
| `SEQ8T25` | 0.7214 | 4.195 | 0.2786 |
| **`DP4A`** | **1.0000** | **3.067** | **0.0000** |
| `ORACLE_POLICY` | 0.9262 | 2.581 | 0.0738 |

`DP4A` uses **6.19 fewer labels** than `EXT16` while detecting **8 points more** (−6.186 labels,
far beyond the −2.0 bound). It is **0.486 labels** above the family-aware oracle, inside the
+0.5 bound. The DP cover captures **93 %** of the oracle's label advantage on A.

**Test B:** `DP4B` detection 1.0000, labels 2.867; `EXT16` 0.9601, 5.502; oracle 0.9631, 2.120.
`DP4B` is 1.92× cheaper than `EXT16`, but **0.747 labels above the oracle**, outside the +0.5
bound. **H6 ❌ by 0.247 labels.** The frozen margin is not relaxed.

The residual is interpretable: the DP spends 4 labels on coincident/head tasks to certify no
divergence; the family-aware oracle knows they are empty and spends 0. The gap is the cost of
proving no-error, not of detecting the error.

### 3.3 Upper bound — H4 ✅

No empirical policy with ≤4 labels exceeds `DP4A` detection + 0.02 on test A. The DP is the best
cost/detection point in the declared space.

### 3.4 Boundaries — H5 ✅

`COINCIDENT`: every policy false 1.000. `HEAD_ONLY`: every policy false 0.000, solve 1.000.

### 3.5 Ontology shift — H7 ✅ (the cover is not a general detector)

Held-out interior band `len 20..38`, absent from the DP ontology:

| policy | detection | false | labels |
|---|---:|---:|---:|
| `DP4A` / `DP4B` | **0.000** | 1.000 | 4.0 |
| `EXT16` | **0.885** | 0.115 | 7.58 |
| `ORACLE_POLICY` | 0.927 | 0.073 | 6.16 |
| `ORACLE1` | 1.000 | 0.000 | 1.0 |

The 4-probe cover is **ontology-specific**: a new interior band is missed entirely. Random
probing still finds it. The DP's efficiency is not free generalization.

## 4. Verdict

`PARTIAL` per the frozen rule: H1–H5 and H7 hold; H6 fails by 0.247 labels on mixture B.

What is supported:

* exact belief-state planning over a declared finite error ontology yields a **4-label universal
  cover** of that ontology;
* on mixture A it is detection-perfect and within 0.49 labels of the family-aware oracle, at
  **3.0× lower label cost** than the fixed hedge;
* on mixture B it is detection-perfect and 1.92× cheaper than the fixed hedge, but 0.75 labels
  above the oracle;
* the cover does **not** generalize to an undeclared error type.

## 5. What this changes

1. The POL-1 3.5× gap was **mostly policy suboptimality, not information cost**: 93 % of it is
   closed by exact belief-state planning on mixture A.
2. The remaining gap is **no-error certification**: 4 labels are spent even when the truth is
   empty, because the policy cannot know it is empty without probing.
3. The DP cover is a new reusable primitive: **minimal expected cover of a declared finite
   ontology**. It is not a general detector; the held-out band proves the boundary.

## 6. Honest limits

* Constructed families and one declared ontology; one host; **0 external replications**.
* `ORACLE_D` uses the family label and is diagnostic only.
* The DP uses the declared candidate sets and prior; it is not learning the ontology.
* H6 failed; the +0.5 margin was not met on mixture B.
* The held-out band is a single undeclared type; broader ontology shift is untested.
* The 4-label cover is specific to this 14-family ontology; a larger ontology may need more
  labels (the DP computes the curve for any declared finite set).

## 7. Exact next objective

Add an explicit **stop/abstain action** to the belief-state DP: at each state the policy may stop
and pay a false-commit/abstention cost, instead of always spending the full 4 labels. Primary
endpoint: on mixture B, labels ≤ oracle + 0.5 while divergent detection ≥ 0.98. This directly
targets the H6 miss (no-error certification) without relaxing the margin. The held-out band
remains a hard control: the stop policy must not claim to detect undeclared types. If the stop
action closes the gap, the cover becomes near-oracle on both mixtures; if not, the residual is
the irreducible cost of certifying emptiness.

## 8. Evidence

`BOUND1_PREREGISTRATION.json/.tsq/.tsr` · `BOUND1_RESULTS.json` (2,880 rows × 9 policies) ·
`BOUND1_STATS.json` · `run_bound1.py` · `verify_bound1_offline.py` + `VERIFY_LOG.txt` ·
`MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/label_bound.py`, `cain/meta_evo_v10/observability_limit.py`,
`cain/meta_evo_v10/probe_policy.py`, `cain/meta_evo_v10/separating_certificate.py`,
`cain/meta_evo_v10/query_or_invent.py`.
