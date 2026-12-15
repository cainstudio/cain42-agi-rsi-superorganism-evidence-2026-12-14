# GENERIC FEATURE LAYER ON THE REAL 8-DOMAIN SUITE — 0.785

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

Can an automatic, type-generic sequence feature layer plus pair selection replace
the hand-built atom/composition engine on the original list→int tasks?

## 2. Result (8 fresh seeds, 64 tasks)

**Solve 0.7852, 33,748 ops, 0 FP → `REAL_UNIFY_PASS`.**

| Domain | Solve |
|---|---:|
| causal_counterfactual | 0.875 |
| optimization_scheduling | 0.859 |
| information_theory_coding | 0.859 |
| program_transformation | 0.844 |
| physics_conservation_ode | 0.813 |
| adversarial_nonstationary | 0.750 |
| automata_pattern | 0.641 |
| symbolic_logic_boolean | 0.641 |

## 3. Interpretation

- A generic feature layer (prefix sums, diff statistics, run lengths, counts,
  aggregates) plus **linear pair composition** already covers 78.5% of the real
  suite with zero false positives — without any hand-crafted atoms or multi-stage
  synthesis.
- It is **not compute-competitive**: 33.7k ops vs ~11.7k for the tuned all-lever
  engine. It is a coverage/unification result, not an efficiency win.
- The two weakest domains (automata, symbolic logic) require structure beyond
  scalar sequence pairs — consistent with earlier composition findings.

## 4. Status

| Claim | Status |
|---|---|
| Generic features reach ≥0.75 on the real suite | **YES (0.785)** |
| Zero false positives | **YES** |
| Competitive on compute | **NO** (33.7k vs 11.7k ops) |
| Replaces composition entirely | **NO** (weakest domains) |
| External replication | **0** |

## 5. Evidence

- `RSI_HO44_REAL_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO44_REAL_RESULTS.json`
- `verify_ho44_real.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho44_real_unify.py`
- External replication: **0**
