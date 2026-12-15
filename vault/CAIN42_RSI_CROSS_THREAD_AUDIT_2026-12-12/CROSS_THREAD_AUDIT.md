# RSI CROSS-THREAD AUDIT — REPRESENTATION, IDENTIFIABILITY, ACTIVE DESIGN

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Provenance:** 38 metrics checked against sealed source files; **0 mismatches**.

## 1. Verified records

| id | thread | class | claim | source |
|---|---|---|---|---|
| `HO13_two_stage|beam` | representation | representation | two-stage composition given beam lifts solve | `CAIN42_RSI_HO13_COMPOSE_2026-12-12/RSI_HO13_POSTHOC_ADDENDUM.json` |
| `HO14_depth3` | representation | representation | hand-added depth-3 primitives lift solve over v4 | `CAIN42_RSI_HO14_DEPTH3_2026-12-12/RSI_HO14_RESULTS.json` |
| `HO15_atoms` | representation | representation | constructed depth-2 atoms lift solve over the base catalog | `CAIN42_RSI_HO15_PRIMITIVES_2026-12-12/RSI_HO15_RESULTS.json` |
| `HO16_gen2` | representation | representation | Gen-2 deeper catalog covers what the larger Gen-1 cannot | `CAIN42_RSI_HO16_GENERATIONS_2026-12-12/RSI_HO16_RESULTS.json` |
| `HO20_identifiable` | representation | representation | under separability, discovered vocabulary beats equal-size random | `CAIN42_RSI_HO20_IDENTIFIABLE_2026-12-12/RSI_HO20_RESULTS.json` |
| `HO19_nonidentifiable` | boundary | boundary | aliased dev tasks defeat frequency discovery (recovery of 6) | `CAIN42_RSI_HO19_PILOT_2026-12-12/RSI_HO19_PILOT_RESULTS.json` |
| `HO14_policy300` | boundary | boundary | structured policy does not beat random at a tight budget | `CAIN42_RSI_HO14_DEPTH3_2026-12-12/RSI_HO14_RESULTS.json` |
| `HO15_policy800` | boundary | boundary | structured policy does not beat random at 800 ops | `CAIN42_RSI_HO15_PRIMITIVES_2026-12-12/RSI_HO15_RESULTS.json` |
| `HO21_active` | mine_active | consensus | active probes raise success@5 and cut queries | `CAIN42_RSI_HO21_ACTIVE_2026-12-12/RSI_HO21_RESULTS.json` |
| `HO22_unknown_readout` | mine_active | consensus | active probes scale to an unknown readout (1,133 hypotheses) | `CAIN42_RSI_HO22_UNKNOWN_2026-12-12/RSI_HO22_RESULTS.json` |
| `HO23_cost_aware` | mine_active | conflict | simple entropy/cost active selection beats passive under noise | `CAIN42_RSI_HO23_NOISY_2026-12-12/RSI_HO23_RESULTS.json` |
| `HO25_bayes` | mine_active | conflict | joint noise averaging is cheaper but not more accurate than passive | `CAIN42_RSI_HO25_BAYES_2026-12-12/RSI_HO25_RESULTS.json` |
| `HO16E_active` | concurrent | consensus | targeted discrimination uses fewer evaluations | `CAIN42_RSI_HO16E_ACTIVE_2026-12-12/ACTIVE_RESULTS.json` |
| `HO16F_scaled` | concurrent | consensus | scaled active design reaches success@1 = 1.0 | `CAIN42_RSI_HO16F_ENTROPY_2026-12-12/ENTROPY_RESULTS.json` |
| `HO16G_cost_not_superior` | concurrent | conflict | cost-aware targeted selection is NOT superior to random | `CAIN42_RSI_HO16G_COST_2026-12-12/COST_RESULTS.json` |
| `HO16H_MI_superior` | concurrent | resolution | mutual-information-per-cost selection is superior | `CAIN42_RSI_HO16H_MI_2026-12-12/MI_RESULTS.json` |

## 2. Synthesis

**Representation.** Large, consistent effects across five independent studies: two-stage (+0.615), hand depth-3 (+0.938), constructed atoms (+0.892), generational depth (+1.000), identifiability (+0.977).

**Boundary.** Aliased dev tasks defeat discovery (HO-19, 3.5/6); structured search order does not beat random at tight budgets (HO-14/15).

**Consensus.** Active/targeted probe selection reduces evaluations or cost and often improves low-budget success (HO-21, HO-22, HO16E, HO16F, HO16H).

**Conflict.** Simple entropy/cost selection is not universally superior: HO16G finds it worse than random on success and cost; HO-25 finds cost savings but lower accuracy than passive; HO-23 finds it superior under a known noise model with short informative probes.

**Resolution.** Mutual-information-per-cost selection restores superiority (HO16H: 1.000 @1.82 vs 0.958 @5.93). The correct claim is conditional: cost-aware selection wins only when the metric preserves discriminability per unit cost.

**Program Limitation.** All records are constructed-substrate results. No independent replication (0), no external task generator, and multiple concurrent loops have overlapping active-design experiments. The binding limitation is external validity and cross-thread coordination, not another internal variant.

## 3. Recommendation

Freeze further internal active-design cycles until a canonical register reconciles threads and an external reproduction package is executed by an unaffiliated party.

## 4. What this audit does not do

It does not create a new capability claim, does not promote any successor,
and does not count the verification of numbers as independent replication.
Cryptographic integrity of the source records is established elsewhere; this
audit checks numerical provenance and reconciles conclusions.
