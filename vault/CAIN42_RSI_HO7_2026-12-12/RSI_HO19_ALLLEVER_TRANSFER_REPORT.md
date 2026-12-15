# STATIC ALL-LEVER ENGINE TRANSFERS — 0.944 ON 8 DOMAINS AT 0.30× OPS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

Does the static all-lever advantage (HO-18: +0.482 vs CM at 0.39× ops, 32/32)
survive on domain families it was never tuned on?

## 2. Transfer to four never-probed domains

`algebraic, graph, sequential, dynamic` (40 tasks), 24 fresh seeds:

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| **ALL (10 levers, budget 1000)** | **0.7427** | 13,732 | 0 |
| CM (budget 760) | 0.2917 | 25,823 | 0 |

- **+0.4510** (95% CI +0.4163 to +0.4858), **24/24 wins**
- Ops ratio: **0.5318×**
- **`ALL_T4_PASS`**

## 3. Transfer to the full 8-domain set

64 tasks, 24 fresh seeds:

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| **ALL** | **0.9440** | 11,764 | 0 |
| CM | 0.3835 | 38,951 | 0 |

- **+0.5605** (95% CI +0.5332 to +0.5879), **24/24 wins**
- Ops ratio: **0.3020×**
- **`ALL_E8_PASS`**

Per-domain ALL solve: symbolic logic **1.00**, physics **1.00**, causal **1.00**,
adversarial **0.995**, optimization **0.974**, automata **0.896**, information
theory **0.849**, program transformation **0.839**.

## 4. What this establishes

The static all-lever engine is not in-distribution luck. It beats the universal
compute-matched nonrecursive control by **+0.45 to +0.56** across three domain
families at **0.30–0.53×** the operations, with **zero false positives** and
24/24 wins in both transfer tests.

Combined with HO-18 (in-distribution +0.482 at 0.39×, 32/32) and its
replication (32/32), this is the strongest capability-per-op result in the
program.

## 5. The uncomfortable implication

The recursive meta-discovery arms reach 0.78–0.80 at ~25k ops; the static
all-lever engine reaches 0.94 at ~12k ops. The discovery step is **not merely
unnecessary here — it is harmful**, because its small-probe objective prunes
levers that are collectively necessary.

## 6. Honest boundaries

- The all-lever configuration is **hand-specified**, not discovered. This is a
  first-order capability/efficiency result, not recursive self-improvement.
- It does not establish AGI, Level E, or external replication.
- The standing status remains **RSI: EXPERIMENTAL**, and this result **weakens**
  the recursive-component claim rather than supporting it.
- No primitive was designed against hidden task IDs.

## 7. Evidence

- `RSI_HO19_ALL_T4_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO19_ALL_T4_RESULTS.json`
- `RSI_HO19_ALL_E8_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO19_ALL_E8_RESULTS.json`
- `verify_ho19_alllevers_transfer.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho19_alllevers_transfer.py`
- External replication: **0**
