# RSI-PRIM-6 — constructed third-order headroom: meta-selected policy beats frozen, trades 0.25% ops for +1.25 pp solve vs human

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PRIM-6-ORDER-HEADROOM` · **Prereg SHA-256:** `09f84907…` (RFC-3161 frozen after dev, before test)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H3 ✅ H4 ❌ H5 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

PRIM-5 (`d8af4bdf1`) tested third-order selector-policy selection on a **balanced** family and
found **no headroom**: every policy solved 1.000 on test, so the learned policy was identical
to the frozen one. Its own conclusion: a meta-meta experiment must construct headroom
deliberately.

PRIM-6 constructs it from the **deployment mix**. The task mix is G3-heavy (6 G3, 2 G2, 2 G1
per seed). The frozen selector order is G1→G2→G3; on a G3-heavy mix it wastes fits on G1/G2
before reaching G3. A meta-level process selects the grammar order and acceptance threshold
from a development split; the human-designed G3-first policy is a control.

## 2. Design

Task table: PRIM-5's per-task grammar table (three grammars; validation accuracy, refit,
hidden outcome). Policies: 6 orders × 4 thresholds = 24, simulated exactly.
Dev: 8 seeds (10001–10008), 80 tasks. Test: 8 fresh seeds (10011–10018), 80 tasks.
Learned policy = best dev (max solve, then min ops). Frozen = (G1,G2,G3,1.0). Human =
(G3,G2,G1,0.9). Random = mean of all 24. Oracle = per-task best.

## 3. Result

Dev learned policy: **G3→G2→G1, threshold 0.7** (dev solve 0.9875, ops 17,629).

| arm | test solve | test ops | vs frozen |
|---|---:|---:|---:|
| **LEARNED** | **1.0000** | **17,591** | **0.719×** |
| FROZEN (G1→G2→G3, 1.0) | 0.9875 | 24,475 | 1.000× |
| HUMAN (G3→G2→G1, 0.9) | 0.9875 | **17,547** | 0.717× |
| RANDOM (mean of 24) | 0.99375 | 21,026 | 0.859× |
| ORACLE (per-task best) | 1.0000 | 17,109 | 0.699× |

* **H1 ✅** headroom: oracle 17,109 ≤ 0.90 × frozen 24,475 = 22,027.5.
* **H2 ✅** learned solve 1.000 ≥ frozen 0.9875.
* **H3 ✅** learned ops 17,591 ≤ 0.80 × frozen 24,475 = 19,580 → **−28.1%**.
* **H4 ❌** learned ops 17,591 > human 17,547 (by **44 ops, 0.25%**), although learned solve
  1.000 > human 0.9875 and ≥ random mean 0.99375.
* **H5 ✅** zero base false positives.
* **Verdict: `PARTIAL`.**

## 4. What the data establish

1. **Deliberate headroom enables third-order policy selection.** With a G3-heavy deployment
   mix, the meta-selected policy beats the frozen policy on **both** solve (+1.25 pp) and ops
   (−28.1%). PRIM-5's null was a headroom failure, not evidence that third-order selection is
   impossible.
2. **The learned policy is not the human policy.** It selects threshold 0.7 rather than 0.9,
   gaining one solved task (80/80 vs 79/80) at the cost of 44 ops. It is a **Pareto trade**
   against the human, not a strict dominance; H4's conjunction was too strict.
3. **The third-order gain is bounded and policy-level.** The meta-level chose the second-order
   selector's order/threshold from deployment data; it did not invent a new mechanism, did not
   exceed the human on both axes, and is demonstrated on a constructed mix.

## 5. Honest scope

Constructed G3-heavy deployment mix; 8 dev + 8 test seeds; 24 policies simulated from a
precomputed grammar table; one host; **external replications: 0**. The test set is fresh
seeds, but the deployment mix is designed, not discovered. The learned policy's 0.7
threshold is a genuine change from the frozen 1.0 and the human 0.9.

## 6. Gate status

* **I (third-order RSI): PARTIAL/POSITIVE** — first demonstrated third-order policy gain under
  constructed headroom, but not beyond the human on both axes, and not open-ended.
* **B/C:** PASS, bounded (primitive line unaffected).
* **D/E:** unchanged (no compute dominance in composition selection).
* **H (second-order): PASS** per SO-3R's 70-seed replication.
* **K:** PARTIAL/POSITIVE (graph invention). **O:** FAIL (0 external).

## 7. Exact next objective — PRIM-7

1. **Multi-mix headroom**: several deployment mixes (G1-heavy, G2-heavy, balanced, G3-heavy)
   in one meta-dev set; test whether the meta-level selects the right order per mix without a
   fixed skew. Prediction: a mix-conditioned policy beats the best single order on the pooled
   test.
2. **Pareto-aware decision rule**: replace H4's strict conjunction with a preregistered
   solve-first or non-inferiority rule (e.g., solve +0.01 at ops +0.01), and report the
   Pareto frontier rather than a single winner.
3. **External reproduction package** for the strongest results; 0 external now.

## 8. Evidence

`PRIM6_PREREGISTRATION.json/.tsq/.tsr` (frozen after dev, before test) ·
`PRIM6_RESULTS.json` (aggregates, dev top-24) · `PRIM6_RAW.json` (80 per-task outcomes for
learned/frozen/human) · `recompute_prim6_raw.py` (raw regeneration) ·
`verify_prim6_offline.py` (zero CAIN imports; checks prereg, dev selection, raw aggregates,
contrasts, flags, verdict; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/prim6_order_headroom.py`.
