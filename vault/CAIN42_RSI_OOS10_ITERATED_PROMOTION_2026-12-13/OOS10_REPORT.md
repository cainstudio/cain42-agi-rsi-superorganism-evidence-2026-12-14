# RSI-OOS-10 — iterated promotion: primitives from primitives from primitives

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-10` · **Prereg SHA-256:** `c483cc40…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`ITERATED_PROMOTION_SUPPORTED`** — R1–R5 all pass
**External replications: 0 · Model calls: 0**

## 1. Question

OOS-4 promoted a discovered composition `B∘A` into a primitive `C` and reached depth 5/8. The
open recursion is whether **promotion itself iterates**: can the depth-8 composition `C2∘C1` be
promoted into a third-generation primitive `E`, and does the mechanism stay sound and useful?

## 2. Pipeline

| generation | content |
|---|---|
| 0 | base unaries |
| 1 | libraries A (`win3_sum∘diff1`, `square∘prefix_sum`), B (`mod3∘prefix_sum`, `diff1∘square`) |
| 2 | `C11 = B1∘A1`, `C22 = B2∘A2` (4 stages), promoted from composition dev tasks |
| 3 | **`E = C22∘C11` (8 stages)**, promoted from depth-8 dev tasks solved with C |

Held roles per seed (8): `C5 = A(u(C11(x)))` (depth 5), `CC8 = A(C22(C11(x)))` (depth 8),
**`E9 = A(u(E(x)))` (depth 9)**, **`EE16 = A(E(E(x)))` (depth 16)**, plus D1/A1/U/bin controls.
Arms: BASE, LIB_C, LIB_CE, GATE_CE (13-of-14 gate, ordered pairs including `L2 = L1`).

*Mechanism note (disclosed):* the pilot showed the gate at 0.5 on E tasks because `E(E(x))`
needs the self-pair `L2 = L1`; the gate was corrected to use `product(lib, repeat=2)` before the
held run.

## 3. Result

| subset | BASE | LIB_C | LIB_CE | GATE_CE |
|---|---:|---:|---:|---:|
| **E tasks (E9, EE16)** | 0.000 (93,254) | 0.000 (188,902) | **1.000** (68,847) | **1.000** (29,410) |
| controls (C5,CC8,D1,A1) | 0.550 (45,669) | 1.000 (20,660) | 1.000 (6,843) | 1.000 (7,722) |
| overall | 0.525 (56,454) | 0.750 (82,488) | 1.000 (47,905) | **1.000** (23,450) |

* **R1 ✅** E tasks: LIB_CE 1.000; LIB_C 0.000.
* **R2 ✅** controls 1.000 ≥ 0.95.
* **R3 ✅** GATE E 1.000; overall 23,450 ≤ 0.75 × 56,454 = 42,341 → **0.415×**.
* **R4 ✅** GATE 0.490× LIB_CE, equal solve.
* **R5 ✅** 0/262 hidden-wrong.
* **Verdict: `ITERATED_PROMOTION_SUPPORTED`.**

## 4. What the data establish

1. **Promotion iterates.** A depth-8 composition discovered by the system is promoted into a
   new primitive `E`, which then reaches depth 9 and depth 16 tasks that neither the base
   grammar nor the C-only library can express.
2. **The third generation does not degrade the second.** Controls (C5, CC8) remain 1.000 and
   are cheaper with E present (6,843 vs 20,660 ops) because the alphabet is better organised.
3. **Self-composition must be expressible.** The gate needs `L2 = L1` to select `E(E(x))`; the
   pilot exposed this (0.5 → 1.0 after the fix), a concrete mechanism requirement for recursive
   vocabularies.
4. **Cost stays bounded.** GATE is 0.415× base and 0.490× the union while solving everything.

## 5. Honest bounds

* Constructed family; `E` is the concatenation of two learned 4-stage chains, not a new
  algorithm; depth 16 is `E` applied twice.
* E tasks are filtered so the C-only library cannot solve them; "LIB_C fails" is a manipulation
  check.
* The gate self-pair fix was made after the pilot, before the held run — disclosed calibration.
* One host, **external replications 0**.

## 6. Verification and compute

`verify_oos10_offline.py` (zero CAIN imports) re-implements the DSL and the self-pair gate,
checks the prereg hash/status/external count/code hashes, the 10×8 task table, depth-1
exclusion and the **E promotion rule (`E = C22+C11`)**, rebuilds every GATE_CE subset, **replays
all 262 accepted solutions** (0 hidden-wrong), re-runs the A+B+C union search on an E-task
sample, and recomputes aggregates, contrasts, flags and verdict: **OOS10 VERIFIED**.

Compute: **16,823,819** charged primitive applications (BASE 4.52M, LIB_C 6.60M, LIB_CE 3.83M,
GATE_CE 1.88M) plus construction filters; 0 model calls.

## 7. Gate status

* **C (compositional discovery): PASS (bounded)** — third-generation promotion, depth 9–16.
* **D (composition-preserving selection): PASS/PARTIAL** — the gate handles self-composition;
  still a restricted search.
* **E (superior selection): PARTIAL/POSITIVE** — GATE_CE dominates BASE, LIB_C and LIB_CE.
* **G (capability per compute): PASS/POSITIVE (bounded)** — 0.415× base, 0.490× union.
* **I (third-order): FAIL/PARTIAL** — unchanged. **O (external): FAIL (0).**

## 8. Exact next objective — OOS-11: where does iterated promotion stop?

1. **Fourth generation:** promote `F = E∘E` (16 stages) and test depth 17/32 tasks.
2. **Cost scaling:** measure ops per generation and check whether promotion remains linear or
   explodes; preregister a bounded-growth prediction.
3. **Forgetting at depth:** once F exists, is E still needed? Test pruning the intermediate
   generation with a bounded re-promotion cost.
4. External stays 0; extend the reproduction kit with OOS-10.

## 9. Evidence

`OOS10_PREREGISTRATION.json/.tsq/.tsr` · `OOS10_RESULTS.json` (320 raw rows, subsets) ·
`OOS10_TASKS.json` (run-dumped streams) · `verify_oos10_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos10_iterated_promotion.py`.
