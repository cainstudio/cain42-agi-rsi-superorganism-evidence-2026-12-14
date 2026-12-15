# STATIC ALL-LEVER ENGINE DOMINATES THE RECURSIVE DISCOVERY ARMS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. The finding

A **fixed, hand-specified configuration with all ten levers enabled** and no meta
phase beats the meta-discovered recursive arm and the compute-matched control,
at a fraction of the cost.

Primary (32 fresh seeds, 42 protected tasks):

| Arm | Solve | Ops | Ops vs CM | FP |
|---|---:|---:|---:|---:|
| **ALL (10 levers, budget 1000, no meta)** | **0.8534** | **10,027** | **0.39×** | 0 |
| M2 (meta 5200, eval 600) | 0.7775 | 25,126 | 0.98× | 0 |
| CM (universal nonrecursive) | 0.3713 | 25,691 | 1.00× | 0 |

- **ALL − M2 = +0.0759** (95% CI +0.0283 to +0.1234; 20 wins, 4 losses), ops **0.3991×**.
- **ALL − CM = +0.4821** (95% CI +0.4519 to +0.5124; **32/32 wins**), ops **0.3903×**.
- Zero false positives.

## 2. Internal replication (32 disjoint seeds)

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| ALL | **0.8475** | 9,939 | 0 |
| M2 | 0.7954 | 24,817 | 0 |
| CM | 0.3720 | 25,849 | 0 |

- ALL − M2: **+0.0521** (95% CI +0.0137 to +0.0904; 20/6), ops **0.4005×**.
- ALL − CM: **+0.4754** (95% CI +0.4496 to +0.5013; **32/32**), ops **0.3845×**.
- Zero false positives.

**Pooled 64 seeds: ALL ≈ 0.850, CM ≈ 0.372 → +0.479 at ~0.39× ops, 64/64 wins, 0 FP.**

## 3. What this means

This is the strongest **capability-per-op** result in the program. It is also a
direct negative for the recursive-selection machinery:

- The meta phase *discovers* 4–6 levers and reaches 0.78–0.80 at ~25k ops.
- Simply enabling all 10 levers reaches **0.85 at ~10k ops**.

So the discovery process is **pruning levers that are collectively necessary**.
Its validation objective (solve on a small probe batch) rewards a sparse map that
does not maximize held-out capability.

## 4. Honest boundaries

- The all-lever configuration is **hand-specified**, not discovered. This is a
  first-order capability/efficiency result, not evidence of recursive
  self-improvement.
- It is measured on the same 5-domain protected set as the other arms.
- It does not establish AGI, Level E, or external replication.
- The standing status remains **RSI: EXPERIMENTAL**, but this result **weakens**
  the claim that the recursive component adds value on this benchmark.

## 5. What would make it stronger

1. **A learned selector that reproduces the all-lever map**: if a cheap
   procedure can recover "all levers" (or an equally good map) from data, the
   recursive machinery can be repaired. Until then, the static configuration is
   the better architecture.
2. **A new atom class** to address the residual ~15% coverage gap (identified in
   HO-17), chosen from public domain-level structure only — no peeking at hidden
   task IDs.
3. **External replication** of this result by an unaffiliated team.

## 6. Evidence

- `RSI_HO18_ALLLEVER_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO18_ALLLEVER_RESULTS.json`
- `RSI_HO18_ALLLEVER_REPLICATION_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO18_ALLLEVER_REPLICATION_RESULTS.json`
- `verify_ho18_alllevers.py` → INTEGRITY PASS (both families)
- Code: `cain/meta_evo_v10/ho18_alllevers.py`
- External replication: **0**
