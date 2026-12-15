# RSI-POL-1 — probe policy under unidentifiable alignment: the fixed hedge is detection-near-optimal but label-expensive

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-POL-1-PROBE-POLICY` · **Attempt 2** (attempt 1 invalidated, preserved) · **Prereg SHA-256:** `9eb993a1c29ecf45…` (RFC-3161 frozen before the attempt-2 seeds)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H3 ❌ H4 ❌ H5 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 16,931,576 (all arms)**

---

## 1. The question

OBS-1 measured the observability law. The next question is a **policy** question:

> Given a mixture of tail-aligned and interior-band errors, can a controller choose the right
> probe design per task? If alignment is not observable, what does that cost?

This study makes the identifiability condition explicit. For a fixed seed, every family shares
the **same visible inputs, query pool and check set**; only the hidden truth's divergence set
differs. Therefore any **label-free** score is identical across families. The only possible
adaptivity is **label-dependent stopping** after the first probe.

## 2. Design

* **14 families** from OBS-1: 9 tails (length/magnitude, f = 0.632…0.011), 3 interior bands
  (f ≈ 0.10–0.12), coincident (f = 0), head-only.
* **14 policies:** `BASE`, `EXT1`, `R4/R8/R16`, `EXT4/8/16`, `SEQ4/8/16T25` (extremal + random
  with a Bayesian stop rule on the posterior of detectable support), `ADAPT_RIVAL` (label-free
  rival-disagreement score chooses `EXT1` or `R8`), `ORACLE_POLICY` (family-aware diagnostic upper
  bound), `ORACLE1` (in-band probe, diagnostic).
* **Mixtures:** dev (tail .5 / band .3 / coincident .1 / head .1); test A (.3/.3/.2/.2); test B
  (.6/.2/.1/.1). Detection is computed **conditional on divergent tasks** (tails + bands); label
  cost is averaged over the **full mixture**, including no-error tasks.
* **Dev selection:** best fixed policy with divergent detection ≥ 0.90, then minimum full-mixture
  labels. Frozen before test seeds.
* **Sample:** 12 fresh drand seeds (namespace `pol1b`), 16 tasks/family = 2,688 tasks, 37,632
  arm-task evaluations.

## 3. Results

### 3.1 Identifiability — H1 ✅

For every seed, the alignment score is **identical across all 14 families** (max−min = 0.0). The
score is exactly constant because the observable data are identical. `ADAPT_RIVAL` therefore
chooses the same probe for every task: **tail detection 1.000, band detection 0.000**. Label-free
adaptive probe selection is impossible by construction, not merely hard.

### 3.2 Fixed hedge — H2 ✅

The dev-selected fixed policy is **`EXT16`** (extremal + 15 random). Dev divergent detection
0.9062. Test A divergent detection **0.9158** (false 0.0842); test B **0.9579**. The fixed hedge
is detection-near-optimal.

### 3.3 Price of unidentifiability — H3 ❌ (detection passes, cost fails)

| policy | test-A divergent detection | test-A full-mixture labels | false |
|---|---:|---:|---:|
| **`EXT16` (best fixed)** | **0.9158** | **9.268** | 0.0842 |
| `ORACLE_POLICY` | 0.9245 | **2.631** | 0.0755 |
| `EXT8` | 0.7821 | 5.297 | 0.2179 |
| `R8` | 0.6186 | 6.208 | 0.3814 |
| `SEQ8T25` | 0.7335 | 4.194 | 0.2665 |
| `SEQ4T25` | 0.6458 | 2.998 | 0.3542 |
| `ADAPT_RIVAL` | 0.5000 | 1.000 | 0.5000 |

The detection gap to the family-aware oracle is **0.0087**, inside the preregistered 0.10 bound.
But the fixed hedge uses **3.52×** the oracle's labels (9.268 vs 2.631), outside the 1.5× bound.
**The price of unidentifiability is label cost, not detection capability.**

### 3.4 Label-dependent stopping — H4 ❌

The best sequential policy (`SEQ4T25`) uses 3.0 labels but detects only **0.6458**, far below the
non-inferiority bound (0.8658). `SEQ8T25` detects 0.7335 at 4.194 labels. A simple stop rule that
sees only non-detection cannot distinguish "no error" from "small band not yet hit"; stopping
early saves labels by losing detection. No sequential policy beats the fixed hedge under the
preregistered cost/safety criterion.

### 3.5 Boundaries — H5 ✅

`COINCIDENT`: every policy detection 0.000, false 1.000. `HEAD_ONLY`: every policy detection
0.000, false 0.000, solve 1.000. The gates do not over-reject correct programs, and no observable
policy detects a hidden-only divergence.

### 3.6 Mixture shift (H6, descriptive)

On test B (tail-heavy), `EXT16` detection 0.9579 at 5.512 labels; the oracle 0.9622 at 2.154.
The detection gap remains small; the label ratio remains large. The qualitative conclusion is
stable under the mixture shift.

## 4. What changed

1. **Unidentifiability is established by construction and measurement.** The observable data are
   identical across error types; the label-free score is constant; the adaptive arm is forced to
   one probe design and fails one class. This rules out a broad class of "smart probe selection"
   proposals that assume alignment is inferable from the visible support.
2. **The fixed hedge is detection-near-optimal.** `EXT16` is within 0.01 of the family-aware
   oracle on the protected mixtures. More probe-selection complexity does not buy detection.
3. **The residual cost is labels.** The oracle's advantage is 3.5× fewer labels at the same
   detection. Simple sequential stopping does not capture it; it trades detection for labels.
4. **The next target is the label-cost lower bound**, not another selector. If alignment is
   information-theoretically hidden, the 3.5× gap may be irreducible without a deployment prior
   or an observable alignment signal.

## 5. Honest limits

* Constructed families and a single program class (`id:sum`); one host; **0 external replications**.
* The oracle policy uses the family label and is not deployable; it is a diagnostic upper bound.
* The stop-rule prior and τ were fixed on dev; a different prior could move the sequential
  trade-off, but cannot create label-free alignment information.
* Attempt 1 is **invalid** and preserved in `ATTEMPT1_INVALID/`: detection was averaged over
  no-error tasks (0 by definition), making the floor impossible and rewarding cheap partial
  detection. Attempt 2 fixes the estimand and uses fresh seeds.

## 6. Status and exact next objective

No AGI/RSI/Level-E change:

> **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Next objective.** Formalize the label-cost lower bound for unidentifiable alignment. A
dynamic-programming oracle over the belief state (mixture prior × hidden alignment) should give
the minimum expected labels for a detection target; compare the fixed hedge and the sequential
policies to that bound. Primary endpoint: the fixed hedge's label excess over the bound on the
protected mixtures. If the excess is small, the simple hedge is near-optimal and the 3.5× oracle
gap is the price of the missing family label; if large, a belief-state policy has headroom.
Negative controls: coincident (f = 0) and head-only must remain undetectable/false-alarm-free.
This is a theory-plus-experiment cycle, not another selector sweep.

## 7. Evidence

`POL1_PREREGISTRATION.json/.tsq/.tsr` · `POL1_RESULTS.json` (2,688 rows × 14 policies) ·
`POL1_STATS.json` · `run_pol1.py` · `verify_pol1_offline.py` + `VERIFY_LOG.txt` ·
`MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt` · `ATTEMPT1_INVALID/`.
Code: `cain/meta_evo_v10/probe_policy.py`, `cain/meta_evo_v10/observability_limit.py`,
`cain/meta_evo_v10/separating_certificate.py`, `cain/meta_evo_v10/query_or_invent.py`.
