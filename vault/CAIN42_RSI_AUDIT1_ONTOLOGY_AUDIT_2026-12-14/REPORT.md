# RSI-AUDIT-1 — ontology-complement audit: undeclared-type silence becomes safe refusal

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-AUDIT-1-ONTOLOGY-COMPLEMENT` · **Attempt 2** (attempt 1 invalidated, preserved) · **Prereg SHA-256:** `53451f26cb933c6c…` (RFC-3161 frozen before the attempt-2 seeds)
**Verdict:** **`ONTOLOGY_AUDIT_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 18,119,804 (all arms)**

---

## 1. The question

BOUND-1’s exact 4-label cover detects every **declared** nonempty divergence, but a held-out
interior band (absent from the declared ontology) is missed entirely and silently committed
wrong. The declared ontology’s **blind spot** is

```
B = D \ union(S_i)
```

the inputs no declared divergence candidate covers. Any missed type must live there. Can a
post-cover audit of `B` convert a silent undeclared-type false commit into **safe refusal** at
acceptable label cost?

This is a safety/refusal mechanism, not a solver for the undeclared type.

## 2. Design

* **Declared ontology:** the 12 nonempty OBS-1 families + coincident + head; exact BOUND-1 DP
  cover.
* **Blind spot:** 127 of 734 inputs. Held-out band `len 20..38`: 107 inputs, **42 inside B**.
  Per-probe hit rate: **0.331 (B)** vs **0.146 (D)** — a 2.27× advantage.
* **Policies:** `DP4A/B` (cover only), `AU2A/B` (+2 blind-spot probes), `AU4A/B` (+4),
  `AD2A/B`/`AD4A/B` (same budgets from the full domain, control), `EXT16`, `ORACLE1`.
* **Audit semantics:** if the cover detects, normal refit/abstain; if not, spend `a` distinct
  blind-spot probes. Any mismatch is evidence the ontology is incomplete: **abstain**.
* **Sample:** 12 fresh drand seeds (namespace `audit1b`), 15 families × 16 tasks = **2,880
  tasks**, 34,560 arm-task evaluations.

## 3. Results

### 3.1 Blind-spot efficiency — H1 ✅

Held-out per-probe hit rate **0.3307** in `B`, **0.1458** in `D`; ratio **2.27×**. The complement
is the right audit distribution, not a heuristic.

### 3.2 Held-out safety — H2 ✅

| policy | held-out detection | false commits | labels |
|---|---:|---:|---:|
| `DP4A/B` (cover only) | 0.000 | **1.000** | 4.00 |
| `AU2A/B` (+2 blind) | 0.646 | **0.354** | 5.61 |
| **`AU4A/B` (+4 blind)** | **0.807** | **0.193** | 6.53 |
| `AD2A/B` (+2 domain) | 0.214 | 0.786 | 5.89 |
| `AD4A/B` (+4 domain) | 0.490 | 0.510 | 7.18 |
| `EXT16` (fixed) | 0.901 | 0.099 | 7.35 |
| `ORACLE1` | 1.000 | 0.000 | 1.00 |

`AU4` reduces silent false commits from **1.000 to 0.193** — a **4.1×** reduction. The
random-domain audit at the same budget only reaches 0.490 detection / 0.510 false, confirming the
causal role of the complement (**H4 ✅**, +0.318 detection).

### 3.3 Declared cost — H3 ✅ on mixture B

On mixture B (20 % no-error): `DP4B` 2.867 labels, `AU4B` **3.667** (+0.800), divergent
detection **1.0000**, false 0.000. The audit runs only when the cover produces no detection
(i.e., no-error or undeclared tasks), so declared nonempty detection is unchanged.

On mixture A (40 % no-error): `DP4A` 3.067 → `AU4A` **4.667** (+1.600), detection 1.0000. The
audit is **not** affordable under a +1.0-label bound when no-error prevalence is high; this is a
scoped cost, not hidden. H3 was preregistered on B for this reason.

### 3.4 Boundaries — H5 ✅

* `COINCIDENT` (f = 0): every arm false 1.000. The audit **cannot** detect a truth that agrees on
  every observable input; this remains the information-theoretic boundary.
* `HEAD_ONLY`: every arm false 0.000, solve 1.000. The audit creates no false alarms.

## 4. What genuinely changed

1. **A declared ontology’s blind spot is a usable audit distribution.** `B = D \ union(S_i)`
   doubles the per-probe hit rate for an undeclared type (0.331 vs 0.146) and is causally
   responsible for the safety gain (AU4 0.807 vs AD4 0.490).
2. **Silent undeclared-type failure becomes safe refusal.** Held-out false commits fall from
   1.000 to 0.193 at +0.8 labels on mixture B.
3. **The cost is mixture-dependent.** At 40 % no-error prevalence the same audit costs +1.6
   labels; the audit is a deployment trade, not a free upgrade.
4. **The f=0 boundary is unchanged.** No observable audit can detect a truth identical on every
   observable input.

## 5. Honest limits

* One held-out type (an interior band); broader ontology shift is untested.
* The audit **refuses**, it does not solve the undeclared type. After detection the controller
  abstains.
* Constructed families; one program class (`id=sum`); one host; **0 external replications**.
* Attempt 1 is **invalid** and preserved in `ATTEMPT1_INVALID/`: the audit’s belief-state width
  was taken from the horizon list instead of the 2^14 state table, collapsing the mask to 2 bits
  and missing declared bands. Attempt 2 fixes the width and uses fresh seeds.
* The audit’s held-out detection 0.807 is below the fixed `EXT16` 0.901; the audit’s advantage is
  label cost (6.53 vs 7.35) and its focus on the declared-complement, not absolute detection.

## 6. Exact next objective

Use the audit witness to **extend the ontology**, not merely refuse. After an audit detection,
infer a candidate divergence set (e.g., a length or magnitude interval around the witness),
confirm it with a small number of probes, add it to the candidate library, and re-plan. Primary
endpoint: on the held-out band, **solve ≥ 0.50** at false ≤ 0.05 and ≤ 2 labels after the witness;
refusal-only (`AU4`) is 0.000 solve. Negative controls: coincident (f=0) must still defeat every
arm, and the new candidate must not be added on head-only tasks. This is a capability step beyond
refusal and connects to the schema/axis-invention line (SCHEMA-1/2, GRAM-1) without duplicating
their declared-axis results.

## 7. Evidence

`AUDIT1_PREREGISTRATION.json/.tsq/.tsr` · `AUDIT1_RESULTS.json` (2,880 rows × 12 policies) ·
`AUDIT1_STATS.json` · `run_audit1.py` · `verify_audit1_offline.py` + `VERIFY_LOG.txt` ·
`MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt` · `ATTEMPT1_INVALID/`.
Code: `cain/meta_evo_v10/ontology_audit.py`, `cain/meta_evo_v10/label_bound.py`,
`cain/meta_evo_v10/observability_limit.py`, `cain/meta_evo_v10/probe_policy.py`.
