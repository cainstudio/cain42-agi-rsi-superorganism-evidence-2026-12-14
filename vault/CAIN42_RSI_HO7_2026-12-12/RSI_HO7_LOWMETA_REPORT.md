# RSI-HO-7 — META-BUDGET REDUCTION: MORE CAPABILITY PER OP

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Why this experiment

The previous cycle ended with a concrete blocker: the confirmed architecture
`R2_G` beat the compute-matched nonrecursive control, but selecting it with a
cold-start board cost 2,187,715 operations, so board-based selection only paid
back after **N ≈ 639** downstream tasks.

The break-even is set by the *per-task* ops ratio:

```
ratio(N) = (board_cost + N * per_task) / (N * cm_ops)
break_even = board_cost / (1.10 * cm_ops - per_task)
```

Cutting `per_task` is therefore the highest-leverage way to make selection
viable, and it is an architecture question, not a selector question: the meta
phase of `R2_G` was spending 17,245 ops per task versus 7,741 for evaluation.

## 2. Hypothesis

**H:** The meta budget above ~2,400 ops buys no held-out generalization; it is
spent searching for marginal levers that do not transfer. Cutting the meta
budget from 5,200 to 2,400 will preserve the advantage over the compute-matched
control while cutting total ops and roughly halving the selection break-even.

Dev sweep (seeds 999901–999908, 8 seeds, not confirmatory):

| Meta budget | Solve | Full ops |
|---:|---:|---:|
| 2,400 | 0.4524 | 16,135 |
| 4,000 | 0.5208 | 21,565 |
| 5,200 | 0.5685 | 26,329 |

The dev sweep did **not** clearly favor 2,400 on capability. The confirmatory
test was preregistered on fresh drand seeds regardless.

## 3. Confirmatory result (48 fresh seeds)

Preregistered: `R2_G_2400 − COMPUTE_MATCHED ≥ 0.03`, CI95 lower bound > 0,
measured ops ratio ≤ 1.10, zero false positives.

| Arm | Unseen mean | Meta ops | Eval ops | Full ops | FP |
|---|---:|---:|---:|---:|---:|
| **R2_G_2400** | **0.6324** | 9,929 | 11,442 | **21,371** | 0 |
| R2_G_5200 | 0.5704 | 17,245 | 7,741 | 24,986 | 0 |
| COMPUTE_MATCHED | 0.3447 | 0 | 26,261 | 26,261 | 0 |

- **R2_G_2400 − CM: +0.2877** (95% CI +0.2160 to +0.3594; 40/48 wins).
- Ops ratio: **0.8138×**.
- False positives: **0**.
- **Verdict: `R2G_2400_SUPPORTED`.**

The 2,400-budget arm also has a higher point estimate than the 5,200-budget arm
at lower cost, but that within-study difference is not significant:

- R2_G_2400 − R2_G_5200: **+0.0620** (95% CI −0.0242 to +0.1482; 26/48 wins).

## 4. Internal replication on a disjoint seed family

A second preregistration drew 48 new seeds from a fresh drand round with a
different derivation tag. This is internal replication, **not** external.

| Arm | Unseen mean | Full ops | FP |
|---|---:|---:|---:|
| R2_G_2400 | **0.5749** | 19,266 | 0 |
| COMPUTE_MATCHED | 0.3686 | 25,960 | 0 |

- **+0.2063** (95% CI +0.1274 to +0.2853; 34/48 wins).
- Ops ratio: **0.7421×**.
- False positives: **0**.
- **Verdict: `R2G_2400_REPLICATED`.**

Pooled descriptive (96 seeds across two disjoint families):
**+0.2470 effect at 0.7780× ops, 74/96 wins, 0 FP.**

## 5. Effect on the amortization boundary

Board cost is the measured round-2 cold-start board (2,187,715 ops).

| Architecture | Per-task ratio | Lifecycle at N=100 | Break-even N |
|---|---:|---:|---:|
| R2_G_5200 | 0.9514× | 1.7845× | 561 |
| **R2_G_2400** | **0.8138×** | **1.6469×** | **292** |

The meta-budget cut nearly halves the break-even (639 → 292 when compared to the
earlier 0.9674× figure), without losing held-out capability.

## 6. What this does and does not establish

| Claim | Status |
|---|---|
| Meta budget can be cut to 2,400 without losing the CM advantage | **PASS**, twice |
| R2_G_2400 beats CM at ≤1.10× per-task ops | **PASS** (0.814× / 0.742×) |
| Selection break-even falls below ~300 tasks | **PASS** (292) |
| Selection is compute-matched for *arbitrary short streams* | **FAIL** (N<292 still costs more) |
| A fully blind, cheap proxy selector exists | **FAIL** (rounds 1/3/4/6) |
| External replication | **BLOCKED** (0) |
| Higher-order beyond L4 | **FAIL** (L5−L4=0) |

**Causal reading:** the extra 2,800 meta ops per task were not buying transfer.
They were spent on marginal lever search whose gains did not survive the
protected held-out domains. The efficiency gain is therefore an architectural
discovery about *where* meta compute stops paying off, not a threshold change.

## 7. Evidence

- `RSI_HO7_R2G_LOWMETA_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_R2G_LOWMETA_RESULTS.json`
- `RSI_HO7_R2G_LOWMETA_REPLICATION_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO7_R2G_LOWMETA_REPLICATION_RESULTS.json`
- `verify_ho7_lowmeta.py` → `python3 -I …` → INTEGRITY PASS, 30/30 checks
- External replication: **0**
