# WHY CHEAP SELECTION FAILS — A MEASUREMENT-POWER LIMIT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. The experiment

`SBAB` (Sequential Budget-Aware Board) ran the cheapest defensible staged
selector at the validated operating point (meta 2400, task 720):

- stage 1: 2 seeds × 12 arms → keep 8
- stage 2: +1 seed × 8 → keep 4
- stage 3: +2 seeds × 4 → keep 2
- stage 4: +3 seeds × 2 → select best with measured ops ≤ 1.10× CM
- total: 46 runs, **45.4%** of the full 96-run board's operations

Result: **Top-1 mismatch.**

- SBAB selected **V_K** (full-board solve 0.4821, 16,518 ops).
- The oracle best within budget was **V_A** (0.5744, 20,409 ops).
- Cost ratio: **0.4537**.

## 2. Why it failed

At stage 2 (3 seeds/arm), the ranking was:

| Arm | 3-seed solve | 8-seed solve |
|---|---:|---:|
| V_K | 0.5714 | 0.4821 |
| V_F | 0.5000 | 0.4554 |
| V_B | 0.4921 | 0.5536 |
| V_C | 0.4921 | 0.5536 |
| **V_A** | **0.4762** | **0.5744** |

V_A was **7th of 8** at 3 seeds and **1st overall at 8 seeds**. The elimination
was not a design flaw in the staging rule; it was sampling noise.

## 3. The variance floor

Measured from the full 12 × 8 board:

- Pooled **within-arm across-seed SD of solve: 0.181**.
- Binomial floor at 42 tasks and p≈0.55: **0.077** — so instance-difficulty
  heterogeneity is ~2.3× the Bernoulli floor.
- **Median paired-difference SD across arm pairs: 0.156.**
- Between-arm spread of 8-seed means: 0.247.

95% CI half-width for an arm mean:

| Seeds/arm | Half-width |
|---:|---:|
| 2 | 0.250 |
| 3 | 0.204 |
| 5 | 0.158 |
| 8 | 0.125 |
| 16 | 0.089 |
| 32 | 0.063 |

At the seed counts a cheap board can afford (2–8), the confidence interval is
**as large as the entire between-arm spread**. Ranking arms separated by
0.02–0.08 is not possible.

Approximate seeds needed per arm for 80% power (α=0.05, paired SD 0.156):

| Target gap | Seeds/arm |
|---:|---:|
| 0.02 | ~1,280 |
| 0.03 | ~569 |
| 0.05 | ~205 |
| 0.10 | ~52 |

## 4. The real conclusion

The failure of rounds 1, 3, 4, 6 and now SBAB is **one phenomenon**, not five:

> At the current 42-task evaluation, the seed-to-seed standard deviation of
> measured capability (0.18) is far larger than the gaps between competitive
> architectures (0.02–0.08). No selector — proxy, racing, or staged — can rank
> them from 2–8 seeds. Selection precision is a function of evaluation compute,
> not of selection cleverness.

This also explains the pattern of confirmed results: effects of +0.20 to +0.43
are resolvable with 48 seeds; effects near +0.07 (Q1 vs CM) are borderline.

The 1.10× compute gate and reliable selection are therefore in **direct
tension**: reliable selection of a 0.05 gap costs ~205 seeds per arm, which is
far beyond a 10% evaluation overhead.

## 5. What would actually work (next experiment)

Three honest options, in order of expected value:

1. **Enlarge the task suite per evaluation** (e.g., 8–16 specs per domain
   instead of 8/10 total) to cut instance-difficulty variance. This raises
   per-run cost, so it must be paired with a re-derived compute gate.
2. **Find a surrogate with correlation > 0.8 to held-out capability.** Four
   structural-proxy rounds failed to exceed ρ=0.81 once and fell to chance
   otherwise; the search so far does not support this route.
3. **Change the objective from Top-1 selection to portfolio allocation**:
   run a small ensemble of complementary architectures and route per task. This
   avoids ranking arms on noisy means, but changes the claim from "selection"
   to "allocation."

## 6. Status

| Claim | Status |
|---|---|
| SBAB cheap selection | **FAIL** (Top-1 mismatch, 0.454× cost) |
| Cheap blind selection | **FAIL** across 5 rounds |
| Cause identified | **Measurement power**, quantified |
| External replication | **0** |

## 7. Evidence

- `RSI_HO7_SBAB_ROUND7.json` (+ preregistration, RFC-3161)
- `RSI_HO7_SBAB_ROUND7_PREREGISTRATION.json` (+ `.tsr`)
- Code: `cain/meta_evo_v5/ho7_sbab_round7.py`
- External replication: **0**
