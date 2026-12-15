# RSI-HO-12 — EFT DEPLOYMENT TRIAL: REFUTED, WITH A SEPARATE COMPUTE-MATCHED SIGNAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-12-EFT-DEPLOYMENT`
**Preregistration SHA-256:** `c9504112335dc77b…` (full value in `RSI_HO12_PREREGISTRATION.json`)
**RFC-3161 timestamp:** verified
**Primary verdict:** **`EFT_DEPLOYMENT_NOT_SUPPORTED`**
**Integrity:** independent offline verifier **PASS** (full recomputation from raw rows + tamper test)

---

## 1. What was tested

HO-11 reported, in simulation on a held-out pool, that picking the
measured-cheapest member of the δ-tier costs ~0.006–0.008 capability for
~12–15 % less compute (`EFT_SUPPORTED`). Simulation is not deployment.

This study ran the loop end to end:

1. measured a **fresh 24-draw board** over the 10 P_C architectures;
2. **ARGMAX** arm = board's best architecture; **EFT** arm = cheapest in the
   board's δ=0.03 tier;
3. deployed both, plus static Q1 and the compute-matched nonrecursive control
   (CM), on **48 fresh seeds** across the 5 untouched domains.

Frozen rule: `EFT_DEPLOYMENT_SUPPORTED` iff capability(EFT) − capability(ARGMAX)
≥ −0.03 with CI low > −0.05, **and** ops(EFT)/ops(ARGMAX) ≤ 0.90, **and** zero
false positives.

## 2. Primary result — EFT is refuted

Board tier had 7 members. ARGMAX selected `G8_RS_TS_C7_A2_S4`; EFT selected the
cheapest tier member, `G6_RS_C4_A1_S1`.

| Arm | capability | ops/task | FP |
|---|---:|---:|---:|
| ARGMAX (`G8`) | **0.6791** | 26,456 | 0 |
| EFT (`G6`) | **0.1186** | 11,624 | 0 |

* EFT − ARGMAX = **−0.5605** (95 % CI −0.612 to −0.509); **0 wins, 3 ties, 45
  losses** out of 48.
* Ops ratio = **0.439** — EFT really is 56 % cheaper, and it destroys capability.
* Flags: P1 (non-inferiority) **FAIL**, P2 (cheaper) **PASS**, P3 (no FP) **PASS**.

**Why it fails, mechanistically.** `G6` (arity 1, screen_k 1, cand_cap 4) is
cheap because it searches less. On the *graded* board it sat within 0.03 of the
best, but on the *deployment* family it collapses to 0.12. The board's
within-family equivalence is **not** an equivalence in deployment. A rank
correlation of ρ=0.84 across families (HO-10P) is enough to order architectures
but not enough to certify that two specific arms are interchangeable.

**Consequence for the record.** HO-11's `EFT_SUPPORTED` is hereby **bounded to
within-family selection and is not a deployment mechanism**. The claim is
downgraded, not deleted: the within-family measurement stands, the deployment
interpretation is retracted.

## 3. Secondary result (exploratory) — a real compute-matched capability signal

The study was powered for EFT non-inferiority, not for this contrast, so it is
reported as **secondary and exploratory**, with Holm correction over the three
secondary contrasts.

| Contrast | Δ capability | 95 % CI | wins / losses | Holm p | ops ratio vs CM |
|---|---:|---|---:|---:|---:|
| **ARGMAX − CM** | **+0.3150** | +0.254 to +0.376 | **44 / 4** | **< 1e-20** | **1.0246** |
| Q1 − CM | +0.0799 | +0.007 to +0.153 | 28 / 20 | 0.047 | 0.9328 |
| EFT − CM | −0.2455 | −0.265 to −0.226 | 0 / 48 | 1.0 | 0.4502 |

The ARGMAX arm is a **2-generation graded-board argmax** (Thompson + entropy
strata). Against the compute-matched nonrecursive control it gains **+0.315
(44/48 wins) at 1.0246× per-task ops with zero false positives**. That passes
the lineage's long-standing per-task gate (≥ +0.03, CI > 0, ops ≤ 1.10, 0 FP).

### But the compute accounting must include the board

The 24-draw × 10-architecture board costs **7,779,372 measured ops**. Including
it, the full-lifecycle ratio for a stream of N tasks is

```
ratio(N) = (7,779,372 + N * 26,456) / (N * 25,822)
```

| Stream N | full-lifecycle ratio | vs 1.10 gate |
|---:|---:|---|
| 48 | **7.31×** | fail |
| 500 | 1.60× | fail |
| 1,000 | 1.30× | fail |
| **3,995** | **1.10×** | break-even |
| 12,257 | 1.00× | exact parity |

So the honest statement is: **a +0.315 capability advantage at a 2.5 % per-task
compute premium, amortizing at ≈4,000 tasks for the 1.10 gate (≈12,300 tasks for
exact parity).** It is a long-stream claim, not a short-stream one, and it is not
the primary endpoint. It is a materially better position than HO-7's M2
(+0.418 at 1.1206× per-task, which failed the gate), because here the per-task
premium is 2.5 % rather than 12 %.

## 4. What this cycle now establishes

1. **EFT as a deployment mechanism: refuted.** Narrow, cheap arms can be
   within-family equivalent and deployment-inferior. Cheapness is a proxy for
   under-search, and under-search does not transfer.
2. **A genuine compute-matched signal exists** for a simple 2-generation board
   argmax: +0.315 over the nonrecursive control at 1.0246× per-task ops, 0 FP,
   44/48 wins — but full-lifecycle compute only matches at ~4,000 tasks.
3. The HO-10P conclusion is unchanged and now better grounded: architecture
   choice cannot be certified from a small board because the equivalence class
   is real *within* a family and does not transfer *between* families.

## 5. Limitations

* The ARGMAX−CM contrast is secondary; it was not the preregistered primary
  endpoint and should be replicated as a primary endpoint before being promoted.
* One architecture pool, one deployment protocol (5 domains, 2 generations).
* Board cost is real and is reported; per-task ratios alone would be misleading.
* External replication: **0**. Independent review: **not obtained**.

## 6. Measured compute

| Item | Runs | Measured ops |
|---|---:|---:|
| Selection board (10 × 24) | 240 | 7,779,372 |
| Deployment (4 arms × 48 seeds) | 192 | — (per-arm means in results) |
| **Engine runs** | **432** | — |

Wall time 61 s on 6 workers.

## 7. Evidence index

* `RSI_HO12_PREREGISTRATION.json` / `.tsr`
* `RSI_HO12_RESULTS.json` — selection board, all 192 raw deployment rows
* `verify_ho12_offline.py` — independent verifier (recomputes selection, arm
  summaries, paired contrast, flags, verdict; tamper test)
* `cain/ho10_power/phase_ho12_eft_deploy.py`
