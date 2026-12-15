# Generational evolution: what successive generations inherited, and whether it helped

**Central question:** is CAIN-42 developing the ability to improve the mechanisms that improve it?

**Answer at the cutoff:** *within a single run*, a system that updates its own policy and carries state forward does better than its static and ablated twins. *Across independent generations evaluated on protected tasks*, inheritance has not yet beaten its controls, and no study shows gains that grow from one generation to the next.

## Generation-to-generation comparisons

### RSI-SO-2: six generations, ten arms, 24 seeds each

![generations](figures/rsi_so2_generations.svg)

| Arm | G1 | G2 | G3 | G4 | G5 | G6 | G6 − G1 | Pure mechanism G1 → G6 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| FULL_RECURSIVE_META_V3 | 0.9375 | 0.8785 | 0.9028 | 0.8264 | 0.8646 | 0.8785 | −0.059 | 0.532 → 0.556 |
| FIRST_ORDER_STATIC_V3 | 0.9375 | 0.8785 | 0.8889 | 0.7292 | 0.8125 | 0.8264 | −0.111 | 0.532 → 0.532 |
| NO_INHERITANCE | 0.9375 | 0.8924 | 0.8681 | 0.6701 | 0.6806 | 0.6354 | −0.302 | 0.532 → **0.583** |
| NO_PRIMITIVE_INVENTION | 0.9375 | 0.9062 | 0.9444 | 0.8125 | 0.8021 | 0.7813 | −0.156 | 0.532 → 0.528 |
| RANDOM_META_UPDATES | 0.9375 | 0.8646 | 0.8437 | 0.6146 | 0.7083 | 0.7014 | −0.236 | 0.532 → 0.546 |
| FROZEN_META_NO_UPDATES | 0.9375 | 0.8611 | 0.8264 | 0.6042 | 0.6667 | 0.6146 | −0.323 | 0.532 → 0.514 |
| COMPUTE_MATCHED_SEARCH_CONTROL | 1.0000 | 0.9445 | 0.9201 | 0.6910 | 0.7118 | 0.6667 | −0.333 | 0.532 → 0.514 |

These are development solve means per generation, taken from `gen_curve` in `RSI_SO2_RESULTS.json`.

What the table shows:
- **What was inherited:** the library, the meta-policy (mean 1.54 policy versions by G6) and the enabled levers (5.62 of the levers on, against 3.2 for first-order).
- **What improved:** the *rate of decline* as generations got harder. FULL loses 0.059, NO_INHERITANCE loses 0.302.
- **What did not improve:** the solve rate itself. The pure-mechanism quality of the inheriting arm (0.556) ends *below* the no-inheritance arm (0.583). The preregistered progression endpoint (E3) **failed**.
- **Did it survive controls?** Yes against first-order (+0.040), random meta-updates (+0.117) and compute-matched search (+0.129). No against no-failure-memory (−0.010) or no-meta-diagnosis (+0.021, not significant).
- **Did it transfer?** The cold-start meta-policy transferred (E2 +0.042). On the unseen `dynamic` domain, transfer was 0.800 for FULL against 0.783 for first-order.

### LINEAGE-1 (2026-12-14): inherit, then compete

| | G0's successor | G1 | G2 | Verdict |
|---|---|---|---|---|
| LINEAGE-1 | discovery 0.348 → 0.913 (but at 2.66× ops) | never beat G0's successor | never beat G0's successor | `OUTCOME_B_FIRST_ORDER_ONLY`; witness ablation −0.174 |
| LINEAGE-1 Stage 2b | dev 1.000 | 0.5 | 0.125 | `NOT_SUPPORTED`: protected 0.125 vs baseline 0.625; P1 gain −0.500 at 1.323× ops; withheld 0.0 vs 1.0 |
| LINEAGE-1 bench | — | — | — | `C_COMPUTE`: compute explains the gain |

[package](vault/CAIN42_RSI_LINEAGE1_2026-12-14/) · [Stage 2b](vault/CAIN42_RSI_LINEAGE1_STAGE2B_2026-12-14/) · [bench](vault/CAIN42_RSI_LINEAGE1_BENCH_2026-12-14/)

### Higher-order lineage (HO series, 92 packages, Dec 12–13)

The HO series is CAIN's longest run of successors: V6 → V7 → V8 → V9 → SO-4. Each step's verdict is in the [registry](RESEARCH_REGISTRY.md).

| Step | Verdict | Meaning |
|---|---|---|
| RSI-HO-7 / V6 successor (6 generations) | `RSI_HO7_PARTIALLY_SUPPORTED` (3/4); V6 6-gen `PARTIALLY_SUPPORTED` (2/4); `LEVEL5_BEATS_LEVEL4` | Partial |
| RSI-HO-8 / V7 | `RSI_HO8_PARTIALLY_SUPPORTED_3_OF_4`, 0 FP across 360 runs | Partial |
| RSI-HO-9 / V8 | `RSI_HO9_PARTIAL_2_OF_4` | Partial |
| RSI-HO-10 / V9 | `RSI_HO10_PARTIAL_3_OF_4`; `REPRESENTATION_BOUNDED` | Partial, bounded by representation |
| SO-4 successor (V8-GATE-K) | `FAMILY_SPECIFIC`: "the SO-4 successor does not transfer to unseen families" | Not transferred |
| HO-56 carryover | `CARRYOVER_NOT_SUPPORTED` | Not carried over |
| HOE-1 / HOE-2 third order | `NOT_SUPPORTED` / `PARTIAL` (5/7) | Third order not established |

## Summary

| Requirement for "generational compounding" | Met? |
|---|---|
| Repeated per-generation gains | ❌ (every arm declines; E3 failed) |
| Inheritance shown to cause the gain | ◐ (H6 within a run ✅; LINEAGE studies ❌) |
| Compute-matched controls | ✅ (RSI-SO-2 H4 at 0.807× ops) |
| Transfer to protected, unseen families | ◐ (cold-start ✅; Stage 2b, V8-GATE-K ❌) |

**Generational compounding: NOT ESTABLISHED.** LINEAGE-2 and LINEAGE-3 (2026-12-15, after the cutoff, not counted here) tested this again and did not establish it either.
