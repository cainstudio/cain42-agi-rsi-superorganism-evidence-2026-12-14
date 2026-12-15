# RSI-MULTIPRIM-1 — two invented primitives coexist and route correctly; conditional invocation saves 10.9%, not 20%

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-MULTIPRIM-1-TWO-PRIMITIVES` · **Prereg SHA-256:** `2a5edbc747195a2e…` (RFC-3161 frozen before held-out)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H4 ✅ H5 ✅ · H3 ❌
**External replications: 0 · Model calls: 0**

## 1. Why this study

The line now has two structurally different invented primitives — length-gated scaling
(INV-1/2/5) and global-context gating (PRIM-2) — each tested alone. The open question was
whether **one process can manage both**: retain each, route to the right one per task, and
invoke them only when the engine fails, on a four-type mixed family.

## 2. Design

Family per seed (8 tasks):

* **P1** (2): length-gated scaling — needs `LEN_SCALE`.
* **P2** (2): global-context gating — needs `GLOBAL_CONTEXT`.
* **D3** (2): depth-3 recipes — need `three_stage`.
* **D2** (2): depth-2 recipes — need `beam + two_stage`.

Catalog: 10 levers + 2 primitives = 12 options. Engine first; on failure, try the cheap
global-context fit (24 programs, ~30 ops); if it fails, try the `LEN_SCALE` fast fit
(INV-5, ~400 ops). 12 fresh drand seeds, 480 rows, 0 FP.

| arm | P1 | P2 | D3 | D2 | mean ops | P1/P2 routes |
|---|---:|---:|---:|---:|---:|---:|
| **ALL12** | **1.000** | **1.000** | **1.000** | **1.000** | **885.9** | 24/24 |
| NO_P2 (LEN_SCALE only) | 1.000 | 0.000 | 1.000 | 1.000 | 871.5 | 24/0 |
| NO_P1 (GLOBAL only) | 0.000 | 1.000 | 1.000 | 1.000 | 802.6 | 0/24 |
| ALL10 | 0.000 | 0.000 | 1.000 | 1.000 | 788.2 | — |
| ALWAYS (fit both on every task) | 1.000 | 1.000 | 1.000 | 1.000 | 994.8 | 24/24 |

* **H1 ✅** ALL12 covers all four types at 1.000.
* **H2 ✅** removing `GLOBAL_CONTEXT` zeroes P2; removing `LEN_SCALE` zeroes P1.
* **H3 ❌** ALL12 885.9 vs 0.80 × ALWAYS 994.8 = 795.8: saving is **10.9%**, not 20%.
* **H4 ✅** ALL12 885.9 ≤ 1.50 × ALL10 788.2 = 1,182.3.
* **H5 ✅** the correct primitive solves its type on 24/24 tasks for both P1 and P2.
* **Verdict: `PARTIAL`.**

## 3. What the data establish

1. **A two-primitive library is manageable.** One process retains both invented primitives,
   routes each to the correct task type (24/24 P1, 24/24 P2), and loses nothing on the
   engine-solved types. Removing either primitive zeroes exactly its type.
2. **Conditional invocation halves the primitive tax, but the preregistered 20% was too
   high.** The fits are cheap (GLOBAL ~30 ops, LEN_SCALE fast ~400) and the engine already
   solves half the tasks, so the always-fit overhead is only ~109 ops/task. The real
   saving is 10.9%.
3. **Capability-for-compute:** ALL12 is +12.4% over ALL10 (885.9 vs 788.2) for two extra
   task types; ALWAYS is +26.2% (994.8). Conditional invocation cuts the two-primitive tax
   roughly in half.
4. **No dominance:** ALL10 is cheapest but covers only D3/D2; each single-primitive arm is
   cheaper but loses one type. The choice is a capability-for-compute frontier.

## 4. Honest scope

Constructed four-type family (2 tasks per primitive type); 12 held seeds; one host; the
routing is a cost-aware fit order (cheap global-context first), not a learned classifier;
**external replications: 0**. The 20% H3 threshold was a prediction, not calibrated to the
measured fit costs; it failed, and the actual saving is reported.

## 5. Gate status

* **B (new primitive): PASS, bounded** (two classes: INV-1/2/5, PRIM-2).
* **C (compositional discovery): PASS, bounded** — two invented primitives + depth-3/2
  mechanisms composed in one process; all four types covered.
* **D (composition-preserving selection): PARTIAL** — retention/routing works; no compute
  dominance and the pruning line remains negative on the mixed family.
* **E (superior selection): FAIL** — no dominance; ALL10 cheaper where primitives are absent.
* **G (capability per compute): PARTIAL/POSITIVE** — conditional invocation 10.9% below
  always-fit; +12.4% vs ALL10 for two extra types.
* **H (second-order): PASS** per SO-3R's 70-seed replication; not re-run.
* **I third-order: FAIL** (SO-3 adaptive trigger). **K: FAIL** (Gate K family-specific).
  **O: FAIL** (0 external).

## 6. Exact next objective — MULTIPRIM-2

1. **Calibrate the cost threshold, not lower it after the fact.** Measure the fit-cost
   distribution and preregister the maximum achievable conditional saving for this family;
   a 20% claim requires a family where the engine fails on more tasks or the fits are more
   expensive.
2. **A harder mixed family** with more engine failures (e.g., tight budgets on D3) so
   conditional invocation has real headroom, and a learned router (cheap feature-based)
   compared with the fixed cost-aware order.
3. **External reproduction.** Package the primitive line (INV-1/2/PRIM-2/COMP-4/INH-2/3)
   for an unaffiliated run; 0 external now.

## 7. Evidence

`MULTIPRIM1_PREREGISTRATION.json/.tsq/.tsr` (frozen before held-out) ·
`MULTIPRIM1_RESULTS.json` (480 rows) · `verify_multiprim1_offline.py` (zero CAIN imports;
recomputes per-arm/per-type solve, ops, routing counts, flags and verdict; `VERIFY_LOG.txt`
PASS) · code `cain/meta_evo_v10/multiprim1.py`.
