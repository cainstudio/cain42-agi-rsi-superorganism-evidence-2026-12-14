# HO5-E4 REPAIR — L4 BEATS THE COMPUTE-MATCHED CONTROL AT 0.923× OPS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. The frozen failure being repaired

The frozen RSI-HO-5 study reported:

- L4 − universal compute-matched nonrecursive control = **+0.5957**
- Ops ratio = **1.0508×**
- Frozen endpoint E4 required `sesoi ≥ 0.15`, `max_ops_ratio ≤ 1.00`, `0 FP`
- **E4: FAIL** — the compute parity gate was missed by **5.08%**.

That failure is unchanged and is **not** rewritten here. This report describes a
**new architecture variant** tested on fresh seeds under the same frozen E4
thresholds.

## 2. Hypothesis

L4 spends ~13.5k meta ops and ~14.3k eval ops per task. A first sweep showed
that *lowering* the meta budget backfires (fewer levers → more eval ops):

| Meta budget | Solve | Ops ratio |
|---:|---:|---:|
| 3,200 | 0.602 | 1.530 |
| 4,000 | 0.670 | 1.353 |
| 4,600 | 0.805 | 1.187 |
| 5,200 | 0.844 | 1.013 |
| 6,000 | 0.889 | 1.020 |

Meta compute is an **investment** that buys cheaper evaluation. The remaining
efficiency lever is the per-task search budget itself.

**H:** In a lever-rich architecture the per-task budget of 850 permits wasteful
search on hard tasks. Tightening it will truncate that waste without reducing
solve rate, because the discovered levers solve most tasks well below the cap.

Dev grid (seeds 7001–7008, not confirmatory), meta 5200:

| Task budget | Solve | Ops ratio | FP |
|---:|---:|---:|---:|
| 850 (frozen) | 0.8438 | 1.0125 | 0 |
| 780 | 0.8613 | 0.9795 | 0 |
| **720** | **0.8574** | **0.9505** | **0** |
| 650 | 0.8691 | 0.9430 | 0 |

The capability point estimates *rise* as the cap tightens. 720 was preregistered
as the primary variant (midpoint of the safe range).

## 3. Primary confirmation (32 fresh drand seeds)

| Arm | Unseen-8 mean | Meta ops | Eval ops | Full ops | FP |
|---|---:|---:|---:|---:|---:|
| **L4_AB720** | **0.9033** | 16,031 | 13,213 | **29,244** | 0 |
| COMPUTE_MATCHED | 0.2993 | 0 | 31,692 | 31,692 | 0 |

- L4_AB720 − CM: **+0.6040** (95% CI +0.5559 to +0.6521).
- **32/32 wins**, 0 losses.
- Ops ratio: **0.9227×**.
- False positives: **0**.
- **Verdict: `L4_AB720_E4_PASS`.**

## 4. Internal replication (32 disjoint seeds)

| Arm | Unseen-8 mean | Full ops | FP |
|---|---:|---:|---:|
| L4_AB720 | **0.9141** | 29,334 | 0 |
| COMPUTE_MATCHED | 0.2979 | 31,770 | 0 |

- **+0.6162** (95% CI +0.5894 to +0.6430).
- **32/32 wins**.
- Ops ratio: **0.9233×**, 0 FP.
- **Verdict: `L4_AB720_E4_REPLICATED`.**

**Pooled (64 seeds across two disjoint families): +0.6101 at 0.9230× ops,
64/64 wins, 0 false positives.**

## 5. Exact interpretation

| Claim | Status |
|---|---|
| Frozen L4@850 passes E4 | **NO** (1.0508×, unchanged) |
| **L4_AB720 passes E4 (SESOI 0.15, ops ≤1.00, 0 FP)** | **YES**, twice |
| L4_AB720 beats CM at 0.923× ops with 64/64 wins | **YES** |
| Tighter per-task budgets improve lever-rich search efficiency | **SUPPORTED** |
| L5 beats L4 | **NO** (L5−L4 = 0) |
| Higher-order claim is now fully compute-matched | **PARTIAL** — E4 is repaired, E1/E2/E3 status unchanged |
| External replication | **0** |

**Causal reading:** the extra ~14% of ops in the frozen L4 run was search that
the levers had already made unnecessary. A tighter cap removes that waste; it
does not add a new capability. This is a *compute-efficiency* discovery, and it
is why the capability point estimate moves up rather than down: hard-task
search was consuming budget without producing solves.

**Disclosure:** task budget 720 was selected on development seeds, then
confirmed on fresh seeds. The frozen 850 protocol and its FAIL result are
preserved untouched.

## 6. What this changes publicly

- The strongest **compute-matched** higher-order claim is now
  **L4 beats the universal nonrecursive control by +0.61 at 0.923× ops,
  64/64 wins, 0 FP** (new variant).
- The original frozen E4 result remains a documented failure.
- RSI remains **EXPERIMENTAL**: one repaired endpoint plus a Level-5 plateau is
  not full recursive self-improvement.
- AGI and Level E remain **NOT ESTABLISHED**.
- External replication remains **0**.

## 7. Evidence

- `RSI_HO5_E4_ADAPTBUDGET_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO5_E4_ADAPTBUDGET_RESULTS.json`
- `RSI_HO5_E4_ADAPTBUDGET_REPLICATION_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO5_E4_ADAPTBUDGET_REPLICATION_RESULTS.json`
- `RSI_HO5_E4_TASKBUDGET_DEV.json`, `RSI_HO5_E4_HIGHMETA_DEV.json`
- `verify_ho5_e4_adaptbudget.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v5/phase_rsi_ho5_e4_adaptbudget_confirm.py`,
  `…_replication.py`, `phase_rsi_ho5_e4_lowmeta.py`
