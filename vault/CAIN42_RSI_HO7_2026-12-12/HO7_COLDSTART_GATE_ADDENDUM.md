# HO-7 GATE ADDENDUM — COLD-START SELECTOR + VERIFIED V5 BASELINE

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
This addendum supplements (does not overwrite) the parallel HO-7 selector assessment.

## What is newly established this session

| Result | Evidence | Verdict |
|---|---|---|
| HO-6 is a selection-objective failure, not a solver failure | 8-task family at floor (best 1.5/8); 0.5-task margin; Q1 +0.119 on 24 fresh seeds | **PASS** |
| Cold-start adaptation ranks the V5 architectures first | M1/M2/M3 adapt to `0.9167` on the new family; Q1 `0.1667`; specialist `0.0833` | **PASS (development)** |
| Cold-start selector capability on 5 untouched domains | M2 `0.7788` vs Q1 `0.3591` (**+0.4196**, CI `[+0.3165,+0.5227]`), HO6 `0.2252` (+0.5536), 0 FP | **PASS (capability)** |
| Cold-start selector compute gate | 30,054 vs 23,115 ops = **1.300×**, gate ≤1.10× | **FAIL (strict)** |
| V5 8-generation compounding | Gen1 `0.000` → Gen8 `0.599`; 24/24 wins; slope `+0.089/gen`; 0 FP; V5/V4 `0.912×`, V5/CM `0.691×` | **PARTIAL (2/4 endpoints, linear not exponential)** |
| V5 higher-order L4 vs L3 | `+0.1172` (p=0.017, 16/24 wins), 8 unseen domains, 0 FP | **PARTIAL (2/4 endpoints)** |
| V5/V4/HO6 offline verifiers | 17/17, 19/19, 8/8 PASS | **PASS** |

## Gate status (A–P)

| Gate | Verdict | Exact evidence |
|---|---|---|
| A. HO-6 forensic integrity | **PASS** | `verify_ho6_offline.py` 8/8; original verdict preserved |
| B. Causal explanation of selection failure | **PASS** | Floor-effect family (1.5/8 vs 1.0/8), 0.5-task margin, 4 seeds; complexity penalty ≈0.021/lever flips to Q1 |
| C. Successful cold-start selection | **PARTIAL** | Capability `+0.4196` vs Q1, 0 FP; compute `1.300×` > 1.10× |
| D. New predictive meta-discovery architecture | **PARTIAL** | Cold-start adaptation is a validated predictor; not yet a multi-feature model |
| E. Superior future-successor prediction | **PARTIAL** | Selects M2, which beats Q1 by +0.42 and HO6 by +0.55; compute gate fails |
| F. Higher-order RSI | **PARTIAL** | V5 L4−L3 `+0.1172`, p=0.017, 2/4 endpoints; HO-6 selector fails |
| G. Six-generation recursive compounding | **PARTIAL** | V5 8-gen `+0.599`, 24/24, 0 FP; linear growth, not exponential; 2/4 endpoints |
| H. Novel primitive invention | **PASS (bounded)** | V5 WINDOW_SPAN/LATCH, V6 WINDOW_KTH, test-gated |
| I. Nonlinear compositional discovery | **PASS (bounded)** | V4 2×4 interaction `+0.5469`; 4-way superadditivity `+0.5260` |
| J. Unseen-domain generalization | **PARTIAL** | V5 L4 `0.8906` on 8 unseen domains; still a constructed suite |
| K. Autonomous scientific methodology | **PARTIAL / SCAFFOLD** | One executed forensic→selector→confirm loop; no independent scientist |
| L. Adaptive memory / useful forgetting | **FAIL (null)** | Memory ablations matched or beat FULL; no marginal gain |
| M. Compute-matched superiority | **PARTIAL** | V5 ELC5 `0.691×` CM (pass); V5 HO5 `1.051×` CM (near); cold-start selector `1.300×` (fail) |
| N. Independent adversarial evaluation | **PARTIAL** | Standalone verifiers, blinded evaluator, 0-FP gates; no external auditor |
| O. Unaffiliated external replication | **BLOCKED** | 0; kit published, not executed externally |
| P. Intelligence-production improvement | **PARTIAL / POSITIVE** | 8-gen compounding + cold-start selection capability; both bounded |

## Exact boundary

Two failures are now precisely located:

1. **HO-6 selector failure** — zero-shot solve on a floor-effect 8-task family.
   Cold-start adaptation fixes the *ranking* (M1/M2/M3 `0.9167` vs Q1 `0.1667`)
   and the selected M2 beats Q1 by **+0.42** on five untouched domains.
2. **Compute gate** — M2 uses **1.30×** Q1 total ops (eval ops `12,846` vs
   `6,248`). Lever pruning does not fix it: cap4 keeps `0.78` at the same ops;
   cap3 cuts ops but collapses to `0.29`.

M2 is **more capable per op** (`0.2775` vs `0.1538` per 10k ops, 1.80×), so the
1.10× total-ops gate and the capability-per-op metric disagree. The next
experiment must resolve that disagreement with an **equal-total-ops control**:
give Q1 the same ~30k ops and test whether M2 still wins. If it does, the
architecture is genuinely superior; if not, the gain is compute-bought.

No threshold was lowered. External replications remain **0**.
