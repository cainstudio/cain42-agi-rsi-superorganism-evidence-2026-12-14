# RSI-COMP-5 — composition order: a promoted primitive is usable in both orders, but the gate only proposes one

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-COMP-5-ORDER-COMPOSITION` · **Prereg SHA-256:** `e231c3f16560ae59…`
(RFC-3161 frozen after the design pilot, before held seeds)
**Verdict:** **`ORDER_ASYMMETRY_CONFIRMED_AND_REPAIRED`** — S1–S4 pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

OOS-10 promoted E (an 8-stage chain) and solved `A(u(E(x)))` at 1.000. Its gate has a branch for
exactly that order (`a(u(L(x)))`) and a pair branch for two library entries (`a(L2(L1(x)))`), but
**no branch for `a(L(u(x)))`** — the promoted primitive applied *after* a new base unary. The full
synthesis arm can build both orders because it searches chains of length ≤2 over base unaries +
the library.

The question is therefore precise: **is the promoted primitive a composable unit in both orders,
or is the selector blind to one orientation?** The answer distinguishes a real architectural
limitation (selection) from a representation limitation (the primitive itself).

## 2. Design

E is promoted exactly as in OOS-10 from the same six depth-8 dev tasks. Two held-out roles:

| role | task | order |
|---|---|---|
| **EO** | `A(w(E(x)))` | E applied first, new base unary `w` outside — the OOS-10 branch |
| **EI** | `A(E(w(x)))` | new base unary `w` inside, E outside — the missing branch |

`w` is drawn per task from the base unaries; both roles are depth 9 and are filtered so LIB_C
cannot solve them. Controls: CC8 (depth 8), D1 and A1 (depth 2).

Arms: **BASE**, **LIB_C**, **LIB_CE** (full synthesis over base unaries + library), **GATE_CE**
(OOS-10 gate), **GATE_FIX** (the same gate plus one final fallback branch `a(L(u(x)))`; no other
change). 10 fresh seeds × 5 roles × 5 arms = 250 rows.

## 3. Preregistered hypotheses and result

| # | hypothesis | result |
|---|---|---|
| **S1** | EI: LIB_CE ≥ 0.90, LIB_C ≤ 0.10, BASE ≤ 0.05 | ✅ **LIB_CE 1.000**, LIB_C 0.000, BASE 0.000 |
| **S2** | EO: GATE_CE ≥ 0.90 and EI: GATE_CE ≤ 0.10 | ✅ EO **1.000**, EI **0.100** (1/10) |
| **S3** | EI: GATE_FIX ≥ 0.90, EO: GATE_FIX ≥ 0.90, overall ops ≤ 0.75 × BASE | ✅ EI **1.000**, EO **1.000**; **15,714 vs 58,375 ops (0.269×)** |
| **S4** | GATE_FIX controls ≥ 0.95; accepted-hidden-wrong ≤ 0.02 | ✅ controls **1.000**; **0/191** wrong |

**Verdict: `ORDER_ASYMMETRY_CONFIRMED_AND_REPAIRED`.**

### Primary table

| arm | EO solve | EI solve | ops (mean) |
|---|---:|---:|---:|
| BASE | 0.000 | 0.000 | 58,375 |
| LIB_C | 0.000 | 0.000 | 89,108 |
| LIB_CE | **1.000** | **1.000** | 24,293 |
| GATE_CE | **1.000** | **0.100** | 28,004 |
| GATE_FIX | **1.000** | **1.000** | **15,714** |

## 4. The one EI solve is a proposal accident, not a gate solve

GATE_CE solved 1/10 EI tasks. That task's gate proposed `[B1, E]` (a pair that fit the visible
data), and the *synthesis* step then found the true chain `prefix_sum + E` using base unaries +
E. The gate never proposed the needed singleton `[E]`:

| correct singleton `[E]` proposal | EO | EI |
|---|---:|---:|
| GATE_CE | **1.00** | **0.00** |
| GATE_FIX | 1.00 | **0.90** |

This is the honest reading: GATE_CE's EI capability is not structural; it is a low-probability
by-product of an accidental pair proposal that happens to include E. S2's threshold (≤ 0.10) is
met exactly, and the proposal diagnostic is the sharper statement: **0/10 vs 9/10 correct
singleton proposals**.

## 5. What the data establish

1. **The representation composes in both orders.** LIB_CE solves EI 1.000 with no new primitive;
   the promoted chain is a usable unit in either position.
2. **The selector is order-restricted.** With every other branch identical, GATE_CE reliably
   proposes E for EO and never for EI; the one EI solve came from a wrong pair proposal.
3. **One added branch repairs it.** GATE_FIX solves EI 1.000, EO 1.000, controls 1.000, and is
   *cheaper overall* than GATE_CE (15,714 vs 28,004 ops) because the correct singleton `[E]` leads
   to a shorter synthesis search than an accidental pair.
4. **The repair is causal.** Only the fallback branch differs; the existing branches, task data,
   synthesis engine and seeds are identical.

## 6. What the data do not establish

* **Constructed chain family; one host; external replications 0.** No new capability beyond
  composing a learned chain with one base unary.
* **The failure is at proposal, not representation.** The gate's synthesis step already accepts E
  when a proposal contains it; this study does not test whether more complex missing branches
  (e.g., `a(L2(u(L1(x))))`) have the same shape.
* **Cost is task-dependent.** The fallback is scanned whenever earlier branches fail; on D1 it
  raises gate cost from 12,414 to 16,626 ops. The overall mean falls only because the E tasks
  dominate and their proposals improve.
* **The 0.10 threshold is met exactly.** A different seed set could cross it. The preregistered
  verdict is reported as measured, with the proposal diagnostic as the stronger evidence.

## 7. Verification and compute

`verify_comp5_offline.py` (zero CAIN imports) re-implements the unary DSL, the task truth from the
stored chains, both gates and the program evaluator. It **replays 100 gate rows exactly**, verifies
all **50 task truth tables**, checks that every one of the **191 accepted programs** fits all
visible and hidden examples, and recomputes every aggregate, flag and the verdict:

```
replayed gate rows: 100
tasks truth-checked: 50
BASE EO 0.000 EI 0.000 ops 58375
LIB_C EO 0.000 EI 0.000 ops 89108
LIB_CE EO 1.000 EI 1.000 ops 24293
GATE_CE EO 1.000 EI 0.100 ops 28004
GATE_FIX EO 1.000 EI 1.000 ops 15714
GATE_CE EI solves: 1.0 / 10 subsets: [(), ('prefix_sum+mod3', E)]
GATE_FIX EI solves: 10.0 / 10
correct singleton [E] proposal: GATE_CE EO 1.00 EI 0.00; GATE_FIX EO 1.00 EI 0.90
flags {'S1': True, 'S2': True, 'S3': True, 'S4': True}
COMP5 VERIFIED
```

Synthesis-step ops are not re-derived by the verifier; it checks the gate cost is a lower bound on
the recorded total and that every accepted program is correct. Compute: **10,774,798** charged
primitive applications, no model calls.

## 8. Gate status

* **C (compositional discovery): unchanged.**
* **D (composition-preserving selection): POSITIVE/PARTIAL** — one concrete missing branch found
  and repaired; selection is now order-symmetric for `u∘L` / `L∘u`.
* **E (selection): POSITIVE (bounded)** — GATE_FIX 1.000 on both orders, 0 wrong.
* **G (capability per compute): POSITIVE (bounded)** — 0.269× BASE overall.
* **I (third-order): unchanged. O (external): FAIL (0).**

## 9. Exact next objective — OOS-11: the fixed gate at the fourth generation

1. Promote `F = E∘E` (16 stages) under the OOS-10 pipeline and run the **order test on F**:
   `A(w(F(x)))` and `A(F(w(x)))` with GATE_FIX. Prediction: both 1.000, and the correct singleton
   `[F]` proposed in both orders; a failure would show the asymmetry recurs at depth 16.
2. Add an **order-symmetry invariant** to the gate: every branch `a(u(L(x)))` must have its mirror
   `a(L(u(x)))`, and the verifier should check the mirror set mechanically.
3. Measure whether the repair survives **intermediate-generation pruning** (drop E, keep F): does
   the gate still propose F for both orders at bounded cost?
4. Preserve the 1/10 accidental-proposal case as a named failure; future selectors must be scored
   on proposal correctness, not only solve rate.

## 10. Evidence

`COMP5_PREREGISTRATION.json/.tsq/.tsr` · `COMP5_RESULTS.json` (250 rows) · `COMP5_TASKS.json` ·
`PILOT.json` (dev only) · `verify_comp5_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/comp5_order_composition.py`.
