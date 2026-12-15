# RSI-OOS-8 — composition survives out-of-range shift; the gate refuses partial applicability

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-8` · **Prereg SHA-256:** `fe2cbe24…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`SHIFT_COMPOSITION_SUPPORTED`** — S1–S3, P1–P4 all pass
**External replications: 0 · Model calls: 0**

## 1. Question

OOS-7 showed composition generalizes to a third library and unseen pairings — all in-range.
Two generalization gaps remain:

* **SHIFT:** inputs 2–3× longer (train 20–40, hidden 45–60) and values outside the fitted
  range (−100…100). Does the composite still solve, and does the gate still select it?
* **PARTIAL:** a composite explains only one regime (even-length inputs), while odd-length
  inputs follow a different function. Forced composition cannot fit; the gate should refuse.

## 2. Design

Libraries A/B, promoted C (C11/C22), and D as in OOS-7. Roles per seed (9): `X_ctrl` in-range
`A(D1(C11(x)))`; `X_shift` the same shifted; `C_shift = A(win3_sum(C11(x)))` shifted;
`P1/P2` partial regime switches; `D1_shift`, `U_shift`, `bin_shift`, `A1_shift` controls.
Arms: BASE, LIB_CD, GATE_CD (13-of-14 gate). 10 fresh seeds, 90 tasks.

## 3. Result

| subset | BASE | LIB_CD | GATE_CD |
|---|---:|---:|---:|
| **shift cross (X_shift, C_shift)** | 0.000 (93,254) | **1.000** (25,237) | **1.000** (15,879) |
| in-range control (X_ctrl) | 0.000 (93,254) | 1.000 (23,242) | 1.000 (18,764) |
| **partial (P1, P2)** | 0.000 (93,254) | 0.000 (217,014) | 0.000 (101,834) |
| shift controls (D1/U/bin/A1) | 1.000 (17,642) | 1.000 (47,718) | 1.000 (20,179) |

* **S1 ✅** shifted cross: LIB_CD 1.000; BASE 0.000.
* **S2 ✅** GATE shifted cross 1.000; 15,879 ≤ 0.60 × 93,254 → **0.170×** base
  (**0.629×** LIB_CD).
* **S3 ✅** shifted cross 1.000 = in-range control 1.000 (no loss).
* **P1 ✅** partial tasks: LIB_CD 0.000.
* **P2 ✅** GATE disengages on **100%** of partial tasks.
* **P3 ✅** GATE partial 101,834 ≤ 1.10 × 93,254 = 102,579 → **1.092×**.
* **P4 ✅** 0/180 hidden-wrong.
* **Verdict: `SHIFT_COMPOSITION_SUPPORTED`.**

## 4. What the data establish

1. **Composition survives an out-of-range shift.** The same learned primitives solve 20/20
   shifted cross tasks at 25,237 ops; base exhausts at 93,254 and solves none.
2. **The gate still selects the composite under shift** (1.000 at 0.170× base, 0.629× the
   union) — it does not need to see the shifted inputs in development.
3. **Forced composition is actively harmful on partial tasks:** 2.327× base, zero solve. The
   composite explains only one regime and cannot be stretched.
4. **The gate refuses partial applicability** (100% disengagement) and falls back to base at
   1.092× base. Refusal is cheap but not free: the gate probes cost ~8.6k on tasks where
   nothing can be solved.

## 5. Honest bounds

* The shift is **input scale only** (length and value range), not a new task structure or a
  different data type.
* Partial tasks are **unsolvable by every arm**; the result is a cost/disengagement result,
  not a solve result.
* P3 passes narrowly (1.092 vs 1.10); on other alphabets the probe cost could exceed the bound.
* The gate is a restricted search; one host; **external replications 0**.

## 6. Verification and compute

`verify_oos8_offline.py` (zero CAIN imports) re-implements the DSL and gate, checks the prereg
hash/status/external count/code hashes, the 10×9 task table, depth-1 exclusion, rebuilds every
GATE_CD subset (including the 100% partial disengagement), **replays all 180 accepted
solutions** (0 hidden-wrong), re-runs the A+B+C union search on a shifted cross sample to
confirm D is necessary, and recomputes aggregates, contrasts, flags and verdict:
**OOS8 VERIFIED**.

Compute: **15,703,580** charged primitive applications (BASE 5.37M, LIB_CD 6.99M, GATE_CD
3.35M) plus construction filters; 0 model calls.

## 7. Gate status

* **C (compositional discovery): PASS (bounded)** — composition survives an out-of-range shift.
* **D (composition-preserving selection): PASS/PARTIAL** — the gate selects under shift and
  refuses partial applicability; still a restricted search.
* **E (superior selection): PARTIAL/POSITIVE** — GATE_CD dominates BASE and LIB_CD on shift;
  on partial tasks it is 1.092× base, a bounded refusal cost.
* **G (capability per compute): PASS/POSITIVE (bounded)** — 0.170× base under shift.
* **I (third-order): FAIL/PARTIAL** — unchanged. **O (external): FAIL (0).**

## 8. Exact next objective — OOS-9: external-facing reproduction kit

The standing external-replication count is 0. The strongest results (OOS-3 composition, OOS-4
promotion, OOS-7 unseen pairings, OOS-8 shift) now need a self-contained package:

1. A stdlib-only driver that rebuilds the tasks, the libraries, the gate and the three key
   arms from frozen seeds, with no CAIN imports.
2. A README stating exactly what is and is not reproduced, the expected output hashes, and the
   compute budget.
3. A one-command verifier that recomputes the published aggregates and fails on any mismatch.
4. Record external replications as 0 until an unaffiliated party actually runs it.

## 9. Evidence

`OOS8_PREREGISTRATION.json/.tsq/.tsr` · `OOS8_RESULTS.json` (270 raw rows, subsets) ·
`OOS8_TASKS.json` (run-dumped streams) · `verify_oos8_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos8_shift_partial.py`.
