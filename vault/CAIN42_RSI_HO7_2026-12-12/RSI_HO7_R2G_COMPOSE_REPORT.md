# R2G_COMP — COMPOSING TWO EFFICIENCY PRIMITIVES

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. New composition

Two independently validated primitives:

1. **Meta-budget cut** 5200 → 2400 (validated on R2_G, replicated).
2. **Adaptive per-task budget** 850 → 720 (validated on HO5 L4 and HO7 M2).

This experiment composes them on the `R2_G` architecture and measures the
effect on capability and on the selection amortization boundary.

Dev grid (seeds 7301–7308, meta 2400):

| Task budget | Solve | Ops ratio |
|---:|---:|---:|
| 550 | 0.4167 | 0.5971 |
| 600 | 0.6042 | 0.7085 |
| 650 | 0.5030 | 0.6561 |
| **720** | **0.7173** | **0.6789** |
| 850 | 0.5298 | 0.6959 |

Selection rule (preregistered): largest dev solve among configurations at
≤ 0.75× dev ops → **720**. The dev ranking is noisy and disclosed.

## 2. Primary confirmation (48 fresh drand seeds)

| Arm | Unseen-5 mean | Meta ops | Eval ops | Full ops | FP |
|---|---:|---:|---:|---:|---:|
| **R2G_COMP** | **0.5437** | 9,099 | 8,182 | **17,281** | 0 |
| COMPUTE_MATCHED | 0.3537 | 0 | 26,401 | 26,401 | 0 |

- R2G_COMP − CM: **+0.1900** (95% CI +0.1145 to +0.2654).
- **33/48 wins**, 14 losses.
- Ops ratio: **0.6546×**.
- False positives: **0**.
- Selection break-even: **N ≈ 187 tasks**.
- **Verdict: `R2G_COMP_PASS`.**

## 3. Internal replication (48 disjoint seeds)

| Arm | Unseen-5 mean | Full ops | FP |
|---|---:|---:|---:|
| R2G_COMP | **0.5878** | 18,749 | 0 |
| COMPUTE_MATCHED | 0.3735 | 25,776 | 0 |

- **+0.2143** (95% CI +0.1430 to +0.2856).
- **39/48 wins**, 7 losses.
- Ops ratio: **0.7274×**, 0 FP.
- Selection break-even: **N ≈ 228 tasks**.
- **Verdict: `R2G_COMP_REPLICATED`.**

**Pooled 96 seeds: +0.2021 at 0.6910× ops, 72/96 wins, 0 FP.**

## 4. Efficiency frontier

| Configuration | Capability vs CM | Per-task ops | Break-even N |
|---|---:|---:|---:|
| R2_G_5200, tb850 | +0.1925 | 0.9674× | 561 |
| R2_G_2400, tb850 | +0.2877 | 0.8138× | 292 |
| **R2G_COMP (2400 + tb720)** | **+0.2021** | **0.6910×** | **187–228** |

The composition trades some raw capability (+0.29 → +0.20) for a **40% lower
per-task cost**, cutting the selection break-even by about **2.5×** relative to
the original confirmed R2_G. For short streams this is the first configuration
whose board-based selection can plausibly amortize.

## 5. Annealed budgets — negative dev result

A per-generation schedule (850 → 720 → 600) was also tested on M2 dev seeds:

| Schedule | Solve | Ops |
|---|---:|---:|
| fixed 850 | 0.8452 | 25,777 |
| fixed 600 | 0.8065 | 26,495 |
| anneal 850/720/600 | 0.8036 | 26,184 |
| anneal 720/600/500 | 0.8036 | 24,331 |

Annealing showed **no capability advantage** and was not promoted to a
confirmatory run. Preserved as a negative result.

## 6. What remains

| Claim | Status |
|---|---|
| Composed primitives beat CM at ≤1.10× | **PASS**, twice |
| Break-even below 250 tasks | **PASS** (187–228) |
| Break-even below 100 tasks | **NO** |
| Fully blind cheap selector | **FAIL** |
| Level 5 beats Level 4 | **NO** |
| External replication | **0** |

## 7. Evidence

- `RSI_HO7_R2G_COMPOSE_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_R2G_COMPOSE_RESULTS.json`
- `RSI_HO7_R2G_COMPOSE_REPLICATION_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO7_R2G_COMPOSE_REPLICATION_RESULTS.json`
- `RSI_HO7_R2G_COMPOSE_DEV.json`, `RSI_HO7_ANNEAL_DEV.json`
- `verify_ho7_r2g_compose.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v5/phase_rsi_ho7_r2g_compose.py`,
  `cain/meta_evo_v5/ho7_annealed_runner.py`
- External replication: **0**
