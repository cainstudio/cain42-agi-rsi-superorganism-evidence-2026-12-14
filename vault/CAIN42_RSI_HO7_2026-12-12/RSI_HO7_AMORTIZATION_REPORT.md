# RSI-HO-7 — AMORTIZATION ANALYSIS AND ROUND-4 PROXY FALSIFIER

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Round-4 rule proxy — Top-1 falsified

A simple structural rule was frozen before the round-4 board:

```
cap_rule = agnostic + 0.5*thompson + 0.3*(not racing)
         + 0.05*screen_k − 0.03*cand_cap + 0.1*plateau
eligible = cand_cap <= 10 and screen_k <= 6 and max_arity <= 2
```

Round-4 board (8 seeds, 10 new architectures):

- Proxy Top-1: **S_B**
- Board best within compute budget: **S_G**
- Top-1 match: **False**
- Capability-proxy Spearman: **0.719** (moderate rank signal, wrong Top-1)
- No confirmatory run (predeclared stop on Top-1 mismatch).

The rule proxy is better than chance at ranking but not reliable at Top-1 selection. The fully blind end-to-end selector remains **not established**.

## 2. Amortization of board-based selection

The confirmed compute-constrained candidate R2_G beats CM by **+0.1925** at
**0.9674×** per-task ops. Its selection used a 10-architecture × 8-seed board.

Measured board cost (round 2): **2,187,715 operations** across 80 evaluation
runs (mean 27,346 per run).

Full-lifecycle ratio for a stream of N downstream tasks:

```
ratio(N) = (board_cost + N * 25,010) / (N * 25,852)
```

| Stream length N | Full-lifecycle ratio vs CM |
|---:|---:|
| 10 | 9.430× |
| 50 | 2.660× |
| 100 | 1.814× |
| 200 | 1.391× |
| 500 | 1.137× |
| **639** | **1.100×** |
| 700 | 1.088× |
| 1,000 | 1.052× |
| 2,000 | 1.010× |

**Break-even: N ≈ 639 tasks.**

For streams shorter than ~639 tasks, board-based selection is not
compute-matched, even though the selected architecture is more capable per task.
This is the exact amortization boundary.

## 3. What this means

- **Capability:** R2_G is a genuine compute-constrained architecture: +0.1925
  vs CM at 0.9674× per-task ops, 0 FP.
- **Selection:** the board that found it costs 2.19M ops; it only amortizes over
  long streams (N≥639).
- **Blind proxy:** round-2 succeeded (ρ=0.813), round-3 failed (ρ=−0.093),
  round-4 had ρ=0.719 but wrong Top-1. The proxy is not robust across
  architecture distributions.
- **No fully blind, short-stream, compute-matched selector is established.**

## 4. Next experiment

A **cheap screening proxy** that reduces board cost by an order of magnitude
(e.g., 2 architectures × 4 seeds, sequential halving) while preserving Top-1
accuracy, tested on a fresh architecture distribution and confirmed against CM.
That is the only path to short-stream compute parity without changing the gate.

## 5. Evidence

- `RSI_HO7_RULE_PROXY_ROUND4.json`
- `RSI_HO7_PROXY_ROUND2.json` (board cost, R2_G selection)
- `RSI_HO7_R2G_RESULTS.json` (confirmed +0.1925 at 0.9674×)
- External replication: **0**
