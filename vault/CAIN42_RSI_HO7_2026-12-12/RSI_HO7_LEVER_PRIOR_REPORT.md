# LEARNED LEVER PRIOR — NEGATIVE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Hypothesis

If the meta search proposes high-value lever families first, a smaller meta
budget should find the same useful levers. Priors were estimated on 8 development
seeds from the family adoption frequency of the M2 meta phase:

| Family | Dev adoptions / 8 | Prior (α, β) |
|---|---:|---:|
| composition | 5 | (5.0, 1.0) |
| abstraction | 4 | (4.5, 1.5) |
| grammar | 4 | (4.0, 2.0) |
| efficiency | 2 | (2.5, 3.5) |
| allocation / cegis / diagnosis | 0–1 | (1.0, 5.0) |

## 2. Confirmatory test (32 fresh seeds)

| Arm | Solve | Meta ops | Full ops | Levers | FP |
|---|---:|---:|---:|---:|---:|
| BASE (shuffled, meta 2400) | **0.5580** | 10,667 | 25,760 | 3.25 | 0 |
| PRIOR (Thompson + priors, meta 1600) | 0.5164 | 9,949 | 24,669 | 2.62 | 0 |

- PRIOR − BASE: **−0.0417** (95% CI −0.0845 to +0.0012).
- **1/32 wins** — PRIOR is worse, not merely non-inferior.
- Ops ratio: **0.9576×** (only 4.2% cheaper).
- **Verdict: `LEVER_PRIOR_NOT_SUPPORTED`.**

## 3. Interpretation

The learned family prior does not transfer to fresh seeds. This is consistent
with the earlier finding that lever discovery is strongly discovery-set
dependent: families that were valuable on the development seeds are not
preferentially valuable on new ones, and forcing the order starves the search of
the diversification that found the good levers.

The 4.2% op saving is far below the 8% threshold and is bought with a
statistically meaningful capability loss.

## 4. Cycle summary of interventions tested

| Intervention | Result |
|---|---|
| 4× larger task suite | SD exponent ≈ 0 (−0.5% for 4× compute) |
| Equal-budget meta-ensemble (3×800) | capability collapse (0.12; 0.38 levers) |
| Fixed discovery set (CRN) | SD 8.7× lower, but rankings flipped (n=2 sets) |
| Anytime 300→600 cascade | +0.0089 capability, 1.095× ops, 1 FP |
| **Learned lever prior** | **−0.0417 capability, 0.958× ops** |

All five are negative. None produced a defensible efficiency or capability gain.

## 5. What this establishes

The discovery process's value is **not** captured by a simple family prior, a
fixed probe set, a retry schedule, or a bigger evaluation suite. The only
interventions that have worked remain the two that change search depth per run
(meta-budget cut, adaptive task budget), and even those do not generalize their
*selection* advantage across discovery sets.

## 6. Status

| Claim | Status |
|---|---|
| Learned family prior improves ops/capability | **NO** |
| Capability preserved at meta 1600 with prior | **NO** (−0.042) |
| External replication | **0** |

## 7. Evidence

- `RSI_HO7_LEVER_PRIOR_DEV.json`
- `RSI_HO7_LEVER_PRIOR_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_LEVER_PRIOR_RESULTS.json`
- Code: `cain/meta_evo_v5/ho7_lever_prior.py`
- External replication: **0**
