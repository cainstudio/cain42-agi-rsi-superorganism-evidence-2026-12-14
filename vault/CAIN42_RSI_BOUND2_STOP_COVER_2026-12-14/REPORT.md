# RSI-BOUND-2 — stop-action belief-state cover: closing the no-error label gap without early stopping

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BOUND-2-STOP-COVER`
**Prereg SHA-256:** `07d9bff5c5171da2…` (RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds)
**Verdict:** **`STOP_COVER_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ **H7 ❌** (descriptive)
**External replications: 0 · Model calls: 0 · Charged primitive applications: 13,731,032**

---

## 1. Why this study

BOUND-1’s exact 4-label cover reached the detection ceiling but missed its no-error certification
target: mixture-B labels were **2.867** vs the family-aware oracle’s **2.581** (H6 miss 0.247). The
cover always spends its horizon. This study adds an explicit **stop/abstain action** to the exact
finite-horizon DP.

## 2. Mechanism

At a belief state `S` (candidates still possible):

- **stop** yields `P(empty | S)`: 1 if only no-error candidates remain (commit base, correct),
  0 if a divergent candidate remains (abstain, safe);
- **probe p** costs `cost = 0.01`; it yields 1 if it hits the true candidate, else the belief
  shrinks to `S \ H_p`;
- a calibrated threshold `tau = 0.99` forbids stopping while `P(empty|S) < tau` (dev at `tau=0`
  prematurely stopped on a low-prior declared band).

The DP is finite-horizon and exact over the declared candidate sets and prior, like BOUND-1.
Task/domain generation is the frozen OBS-1/BOUND-1 substrate; the held-out band `len 20..38` is
not in the ontology.

## 3. Design

- 12 fresh drand seeds; 2,880 tasks (14 declared + 1 held-out family × 16).
- Arms: `BASE`, `EXT8`, `EXT16`, `SEQ8T25`, `ORACLE_POLICY`, `DP4A`, `DP4B`, `STOP_A`,
  `STOP_B`, `STOP_B_NOTAU` (`tau=0` ablation).
- Priors/mixtures exactly BOUND-1: A (tail .3/band .3/coin .2/head .2), B (.6/.2/.1/.1).
- Primary: mixture-B detection ≥ 0.98 and labels ≤ oracle + 0.5.
- Decision: `STOP_COVER_SUPPORTED` iff H1, H2, H3, H6; H4/H5/H7 descriptive.

## 4. Results

### 4.1 Mixtures

| arm | A detection | A labels | B detection | B labels |
|---|---:|---:|---:|---:|
| `DP4A` / `DP4B` | **1.0000** | 3.067 | **1.0000** | 2.867 |
| **`STOP_A` / `STOP_B`** | **1.0000** | **2.800** | **1.0000** | **2.000** |
| `ORACLE_POLICY` | 0.9332 | 2.640 | 0.9666 | 2.160 |
| `EXT16` | 0.9210 | 9.210 | 0.9605 | 5.474 |
| `SEQ8T25` | 0.7318 | 4.180 | 0.8659 | 2.787 |
| `STOP_B_NOTAU` | 0.8333 | 2.300 | 0.9167 | 1.733 |

- **H1 ✅** STOP_B detection **1.0000** and labels **2.000 ≤ 2.160 + 0.5**.
- **H2 ✅** STOP_A detection **1.0000** and labels **2.800 ≤ 2.640 + 0.5**.
- **H6 ✅** STOP_B **2.000 < DP4B 2.867**. The label gap is closed and reversed.

### 4.2 Boundaries

| family | arm | detection | false | solve | labels | stop rate |
|---|---|---:|---:|---:|---:|---:|
| `HEAD_ONLY` | `STOP_B` | 0.000 | 0.000 | **1.000** | 4.00 | **0.00** |
| | `STOP_B_NOTAU` | 0.000 | 0.000 | 0.000 | 3.00 | 1.00 |
| `COINCIDENT` | `STOP_B` | 0.000 | **1.000** | 0.000 | 4.00 | **0.00** |
| | `STOP_B_NOTAU` | 0.000 | 0.000 | 0.000 | 3.00 | 1.00 |
| held-out band | `STOP_B` | **0.000** | 1.000 | 0.000 | 4.00 | 0.00 |

- **H3 ✅** head-only false 0, solve 1.000.
- **H4 ✅** held-out band detection **0.000** — the stop cover does **not** claim to detect an
  undeclared type; it false-commits 100 % there, the same ontology boundary as BOUND-1.
- **H5 ✅** coincident false 1.000 (or abstain); the f=0 boundary holds.
- **H7 ❌ (descriptive)** stop rate on head+coincident is **0.00**: the policy rarely selects
  “stop” on these states. The label gain comes from **probe allocation and committing base after
  eliminating divergent candidates**, not from early stopping. The stop *option* improves the
  plan; the plan does not choose stop.

## 5. What genuinely changed

1. **The BOUND-1 H6 label gap is closed** on mixture B (2.000 vs 2.867 DP4B; oracle 2.160) and A
   (2.800 vs 3.067), at **detection 1.0000** and false 0.
2. **No-error certification is correct**: head-only false 0, solve 1.000. The policy commits base
   only after no divergent candidate remains.
3. **The attribution is not “early stop.”** H7 fails: the stop action is not selected on
   head/coincident. The gain is a better probe plan plus the “all remaining candidates are
   no-error” commit rule. This corrects the mechanism’s name: it is a stop-*option* cover, not an
   early-stopping behavior.
4. **The ontology and f=0 boundaries are unchanged.** The held-out band is still false-committed;
   coincidence defeats the cover.

## 6. Honest limits

- Constructed OBS-1 families; one held-out band; one host; **0 external replications**.
- The verifier imports the frozen OBS-1/BOUND-1 task and domain modules (as BOUND-1’s verifier
  does) and independently reimplements the new stop DP and its evaluation; this is internal
  replay determinism, not external replication.
- The stop action is rarely selected; the label gain is a planning/allocation effect. The H7
  failure is reported, not hidden.
- The held-out band is not solved; the coincident control is unsolvable by observation.
- Cryptographic sealing establishes integrity, not truth.

## 7. Architecture update

The exact cover now has a stop **option** and an explicit no-error commit rule:

```
if all remaining candidates are no-error: commit base
elif a divergent candidate remains: probe (or abstain if the horizon ends)
```

The measured gain is label efficiency (2.000 vs 2.867 on B) without detection loss. The stop
option is a planner primitive, not an early-stopping heuristic.

## 8. Exact next objective

**RSI-BOUND-3 — explicit no-error certification.** Make the no-error state identifiable rather
than inferred from the complement: add a declared head/no-error candidate and a calibrated
`P(empty)` stop rule, with a preregistered stop-rate target on head-only tasks (≥0.50) and labels
≤ oracle + 0.25 at detection ≥0.99. If the stop rate remains 0, the honest conclusion is that the
label gain is allocation, not stopping, and the next object is **AUDIT-2 ontology extension**
(use the audit witness to add the held-out band rather than only refusing).

## 9. Evidence

`BOUND2_PREREGISTRATION.json` + `.tsq`/`.tsr` (RFC-3161, Sectigo) · `BOUND2_FREEZE.json` ·
`BOUND2_DEV.json` · `BOUND2_RESULTS.json` (2,880 rows × 10 arms, per-family and mixture
aggregates) · `run_bound2.py` · `verify_bound2_offline.py` + `VERIFY_LOG.txt`
(**BOUND2 VERIFIED**, 2,880-row replay, aggregates, flags and verdict) · `MERKLE_MANIFEST.json` +
internal Ed25519 signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.
Mechanism: `cain/meta_evo_v10/stop_cover.py` over the frozen `label_bound.py` and
`observability_limit.py`.
