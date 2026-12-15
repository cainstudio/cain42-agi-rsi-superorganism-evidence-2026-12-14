# PRIM-6 mix-shift audit — the learned third-order policy is mix-invariant, not mix-adaptive

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Label:** `ADVERSARIAL_MIX_SHIFT_FALSIFICATION` (independent audit of PRIM-6's PARTIAL claim)
**External replications: 0**

## Why
PRIM-6 learned `(G3→G2→G1, threshold 0.7)` on a deliberately G3-heavy dev mix, beat the frozen
policy on a fresh G3-heavy test mix, and lost to the human policy by 44 ops (PARTIAL). It never
tested a **deployment-mix shift**. If the gain is a third-order *adaptation* to the mix, it
should change with the mix; if it is one dominant policy, it should not.

## Design
Same PRIM-5 grammar table and 24-policy space (6 orders × 4 thresholds), fresh seeds
(dev 10021–10028, test 10031–10038), four mixes of 10 tasks per seed:

| mix | G3 | G2 | G1 |
|---|---:|---:|---:|
| M1 G3-heavy | 6 | 2 | 2 |
| M2 G1-heavy | 2 | 2 | 6 |
| M3 G2-heavy | 2 | 6 | 2 |
| M4 balanced | 3 | 3 | 4 |

For each mix a dev-learned policy, the frozen policy `(G1,G2,G3,1.0)`, the human policy
`(G3,G2,G1,0.9)`, the per-task oracle and the random-policy mean were evaluated on fresh test
seeds.

## Result (test solve / ops)

| mix | P learned on M1 | FROZEN | HUMAN | mix's own dev policy | ORACLE |
|---|---|---|---|---|---|
| M1 G3-heavy | **1.000 / 16,921** | 0.975 / 23,652 | 1.000 / 16,921 | 1.000 / 16,921 | 1.000 / 16,435 |
| M2 G1-heavy | **1.000 / 47,107** | 0.950 / 48,915 | 1.000 / 47,107 | 1.000 / 47,107 | 1.000 / 45,752 |
| M3 G2-heavy | **1.000 / 17,811** | 0.975 / 26,317 | 1.000 / 17,811 | 1.000 / 17,811 | 1.000 / 17,227 |
| M4 balanced | **1.000 / 26,495** | 0.975 / 31,372 | 1.000 / 26,495 | 1.000 / 26,495 | 1.000 / 25,553 |

The dev-learned policy is **identical on all four mixes**: `(G3→G2→G1, 0.7)`. There is no
mix-conditioned policy.

- **H1 ✅** M1 replicates: solve 1.000 vs 0.975, ops 0.716× frozen.
- **H2 ❌** the ≥10% ops gain does **not** hold on every shifted mix: M2 saves only **3.7%**
  (47,107 vs 48,915); M3 saves 32.3%; M4 saves 15.5%.
- **H3 ✅** per-mix dev learning finds the same policy and no solve loss; headroom exists on
  M1/M3/M4.
- **H4 ❌** there is no mix-specific alternative that dominates it — because every mix learns
  the same policy.
- **Verdict: `MIX_INVARIANT_SINGLE_POLICY`.**

## Interpretation

1. **The gain is real but not adaptive.** One learned policy transfers to every mix, improves
   solve (1.000 vs 0.950–0.975) and cuts ops by 3.7–32.3%, with the size set by how badly the
   frozen order is misaligned. It is not evidence of mix-conditioned third-order control.
2. **This corroborates PRIM-7** ("mix-conditioning collapses to one cheap-first policy"): when
   the meta-level is asked to choose a policy for a mix, it converges to the same cheap-first,
   soft-threshold policy regardless of the mix.
3. **The PRIM-6 H4 failure is explained.** The learned policy is not Pareto-dominated by the
   human policy; it *is* the human policy's order with a softer threshold, trading 44 ops for
   one extra solved task. The 0.25% difference is a threshold choice, not a different
   architecture.

## Honest limits

Simulated policy selection over the PRIM-5 grammar table; 8 seeds per mix; the four mixes are
constructed, not discovered; one host, one team; **0 external replications**. This audit does
not re-run PRIM-6's engine and does not establish a general third-order capability.

## Evidence

`mixshift.py` (imports the frozen PRIM-5/6 modules; no new task definitions) ·
`PRIM6_MIXSHIFT.json` (learned policies, per-mix arm results, flags, verdict). Seal: RFC-6962
Merkle + internal Ed25519.
