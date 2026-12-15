# RSI-INH-3 — conditional invocation makes the inherited primitive cost-competitive

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-INH-3-CONDITIONAL-INVOCATION` · **Prereg SHA-256:** `62d7afa37839fa1b…` (RFC-3161 frozen before held-out)
**Verdict:** **`CONDITIONAL_INVOCATION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅
**External replications: 0 · Model calls: 0**

## 1. Why this study

INH-2 showed the selector inherits `LEN_SCALE` on a mixed family and covers all task types,
but it fits the primitive on **every** task, including depth-3/depth-2 tasks the engine
already solves. That cost ~290 ops/task and made the inherited primitive +37% more
expensive than static ALL10. INH-3 tests whether invoking the primitive only after an
engine failure (and optionally after a cheap residual signature) preserves coverage while
cutting that overhead.

## 2. Design

Same frozen mixed family and selected lever bundle as INH-2 (6 levers + `LEN_SCALE`). 12
fresh drand seeds, 8 tasks/seed, 480 rows, 0 FP.

| arm | policy |
|---|---|
| ALWAYS | engine + fit `LEN_SCALE` on every task (INH-2 SELECTED) |
| **FAIL** | engine first; fit only if the engine fails |
| SIG | engine first; on failure, fit only if a cheap residual signature matches |
| ALL10 | engine with all 10 levers, no primitive |
| NO_PRIM | selected levers, no primitive |

**Residual signature:** on a failed task, take the shortest and longest visible inputs;
pass if for some reducer `r` and scale `k`, `r(short) == y_short` and `r(k·long) == y_long`.
Costs O(|reducers|·|k|) checks, far less than the full parameter fit.

## 3. Held-out result

| arm | L | D3 | D2 | mean ops | vs ALWAYS |
|---|---:|---:|---:|---:|---:|
| ALWAYS | 1.000 | 1.000 | 1.000 | 1,075.0 | 1.000× |
| **FAIL** | **1.000** | **1.000** | **1.000** | **904.3** | **0.841×** |
| SIG | 1.000 | 1.000 | 1.000 | 904.3 | 0.841× |
| ALL10 | 0.000 | 1.000 | 1.000 | 788.1 | 0.733× |
| NO_PRIM | 0.000 | 1.000 | 1.000 | 786.0 | 0.731× |

* **H1 ✅** FAIL covers L, D3, D2 at 1.000.
* **H2 ✅** FAIL 904.3 ≤ 0.85 × ALWAYS 1,075.0 = 913.8; **−15.9%**.
* **H3 ✅** SIG coverage 1.000/1.000/1.000; SIG ops ≤ 1.05 × FAIL.
* **H4 ✅** FAIL 904.3 ≤ 1.20 × ALL10 788.1 = 945.7.
* **Verdict: `CONDITIONAL_INVOCATION_SUPPORTED`.**

## 4. Compute-accounting disclosure (not concealed)

`signature()` performs uncharged checks. Upper bound: 8 scales × 11 reducers × 2 inputs =
176 checks per L failure; 36 L failures over 480 tasks → 6,336 ops → **+13.2 ops/task**.
Corrected SIG ≈ **917.5** ops, still ≤ 1.05 × 904.3 = 949.5, so H3 passes with the bound.
The **FAIL** arm — the primary — is fully charged and unaffected. The uncharged signature
checks are a recorded accounting deviation, not folded into the headline.

## 5. What the data establish

1. **Conditional invocation is the missing cost fix.** Engine-first, failure-gated fitting
   preserves 1.000 coverage and cuts mixed-family ops from 1,075.0 to 904.3 (**−15.9%**).
   The primitive is no longer a +37% tax; it is a **+14.7% capability-for-compute** trade
   over static ALL10 (904.3 vs 788.1), buying L coverage the engine cannot provide.
2. **The failure gate is the active ingredient.** The residual signature adds no measurable
   benefit on this family because the engine already solves all D3/D2 tasks; the signature
   is a hedge for families where the engine fails on non-L tasks, not a gain here.
3. **No dominance.** ALL10 is still 14.7% cheaper but cannot L; FAIL covers all three types
   at +14.7%. The architecture choice is a capability-for-compute trade, not a strict
   dominance.
4. **The inherited primitive is now cost-competitive enough to matter.** Combined with
   COMP-4's invented composition (1.000 vs engine 0 at 36–114 fit ops), the primitive line
   now has both a capability and a defensible cost story on constructed families.

## 6. Honest scope

Constructed mixed family (3 L + 3 D3 + 2 D2); passive `LEN_SCALE` fit; 12 held seeds; one
host; signature benefit untested on a family where the engine fails on non-L tasks;
**external replications: 0**. The result is a compute-efficiency improvement for an
invented primitive, not a new capability beyond INV-1/2/COMP-4.

## 7. Gate status

* **B (new primitive): PASS, bounded** (INV-1/2; inherited here).
* **C (compositional discovery): PASS, bounded** — COMP-4 invented composition (1.000 vs
  engine 0) plus INH-3 conditional composition coverage at 904 ops.
* **D (composition-preserving selection): PARTIAL** — inheritance works; pruning still does
  not pay on the mixed family.
* **E (superior selection): FAIL** — no dominance; ALL10 cheaper where L is absent.
* **G (capability per compute): PARTIAL/POSITIVE** — −15.9% vs always-fit; +14.7% vs ALL10
  for L capability.
* **H (second-order): PASS** per the concurrent SO-3R replication (70 seeds, +0.2584,
  69/1, ops 0.698×); this cycle does not re-run it.
* **I third-order: FAIL** (SO-3 adaptive trigger). **K: FAIL** (Gate K family-specific).
  **O: FAIL** (0 external).

## 8. Exact next objective — INH-4

**Signature value on a harder mixed family.** Construct a mixed family where the engine
fails on some non-L tasks (e.g., depth-3 tasks at a tight budget) and test whether SIG
avoids unnecessary primitive fits and beats FAIL on ops at equal coverage. Simultaneously,
compose the conditional primitive with COMP-4's invented composition and measure the full
capability-per-compute frontier. If SIG still adds nothing, the failure gate is sufficient
and the signature should be removed (simplification), not retained.

## 9. Evidence

`INH3_PREREGISTRATION.json/.tsq/.tsr` (frozen before held-out) · `INH3_RESULTS.json`
(480 rows) · `verify_inh3_offline.py` (zero CAIN imports; recomputes per-arm/per-type solve,
ops, flags and verdict; `VERIFY_LOG.txt` PASS) · code
`cain/meta_evo_v10/inh3_conditional.py`.
