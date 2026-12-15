# RSI-HO-13A — CM PRIMARY REPLICATION: CAPABILITY CONFIRMED, COMPUTE GATE FAILED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-13A-CM-PRIMARY`
**Preregistration SHA-256:** `093a314b23a76515…`
**RFC-3161 timestamp:** verified
**Verdict:** **`CM_SELECTOR_NOT_REPLICATED`** (as a *combined* claim)
**But:** the **capability** half (C1) replicated strongly; only the **compute** half (C2) failed.

---

## 1. Why

HO-12 produced ARGMAX(2-generation board selection) − compute-matched
nonrecursive control (CM) = +0.315 as a **secondary** endpoint. A secondary
endpoint is not a result until replicated as primary. This study replicated it
on a **fourth, never-evaluated pool P_F** (10 fresh architectures), a fresh
24-draw selection board and 48 fresh deployment seeds.

Co-primary (both required):

* **C1** capability(ARGMAX) − capability(CM) ≥ +0.03, CI low > 0, 0 false positives.
* **C2** full-lifecycle compute ≤ 1.10 at **N = 5,000** tasks:
  `(board_ops + N·ops_AGGMAX) / (N·ops_CM) ≤ 1.10`.

## 2. Result

Selection: `K7_RS_TS_C6_A2_S2` (board tier had 6 members). Board cost
**6,731,159 measured ops**.

| Arm | capability | ops/task | FP |
|---|---:|---:|---:|
| **ARGMAX** (`K7`) | **0.7019** | 27,821 | 0 |
| static Q1 | 0.4668 | 24,907 | 0 |
| **CM** (nonrecursive) | 0.3596 | 25,999 | 0 |

* **C1 PASS.** ARGMAX − CM = **+0.3423** (95 % CI +0.291 to +0.393),
  **45 wins / 3 losses** out of 48, p ≈ 4 × 10⁻⁴⁰, zero false positives.
  The capability advantage is **robustly replicated** on a fourth pool — larger
  than the HO-12 secondary (+0.315) and close to the HO-7 M2 effect (+0.418).
* **C2 FAIL.** Per-task ops ratio = **1.0701** (passes the per-task gate).
  But including the board, the full-lifecycle ratio at N=5,000 is
  **1.1219 > 1.10**. It asymptotes to 1.0701 and crosses 1.10 only at
  **N ≈ 8,650 tasks**.
* Verdict under the preregistered conjunction: **`CM_SELECTOR_NOT_REPLICATED`**.

## 3. Honest reading

Two separate things are true and must not be conflated:

1. **The capability signal is real and replicated as a primary endpoint.**
   +0.342 with 45/48 wins and 0 FP on a fresh pool and fresh seeds is not a
   fluctuation. This is the strongest capability result of the cycle.
2. **The compute economics are not yet solved.** The board costs 6.73 M ops;
   at 27,821 vs 25,999 ops/task the per-task premium is 7 %, so the board
   amortizes only over ~8,650 tasks for the 1.10 gate and never reaches 1.00×.

The correct next experiment is therefore **not** another capability test — that
is settled enough. It is a **cheaper board**: the same selection quality at
≤ 2 M ops would put the 1.10 break-even near N ≈ 2,500 and parity near
N ≈ 11,000… (in fact parity is unreachable unless the per-task premium falls).
Alternatively, a **deployment protocol with a genuine per-task advantage** is
required, since a 7 % per-task premium can never amortize to parity.

## 4. What this does and does not change

* It **confirms** the one surviving positive line of the cycle (board-selected
  2-generation successors beat the compute-matched nonrecursive control).
* It **does not** establish compute-matched superiority under full accounting.
* It **does not** revive exact Top-1 selection: the board that produced this
  winner had a 6-member δ-tier, consistent with HO-10P/11/13B.

## 5. Limitations

* One pool, one deployment protocol (5 domains, 2 generations).
* The compute gate is a policy choice (1.10 at N=5,000); the underlying numbers
  are all reported so the reader can apply another.
* External replication: **0**. Independent review: **not obtained**.

## 6. Measured compute

| Item | Runs | Ops |
|---|---:|---:|
| Selection board (10 × 24) | 240 | 6,731,159 |
| Deployment (3 arms × 48 seeds) | 144 | per-arm means in results |
| **Engine runs** | **384** | — |

## 7. Evidence index

* `RSI_HO13A_PREREGISTRATION.json` / `.tsr`
* `RSI_HO13A_RESULTS.json` — selection board, 144 raw deployment rows
* `verify_ho13a_offline.py`
* `cain/ho10_power/phase_ho13a_cm_primary.py`
