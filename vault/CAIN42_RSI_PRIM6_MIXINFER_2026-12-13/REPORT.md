# PRIM-6 mix inference — label-free statistics do not recover the mix-specific policy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Label:** `MIX_INFERENCE_FALSIFICATION` · **Verdict: `NOT_SUPPORTED`** (H1 ✅ H2 ❌ H3 ❌ H4 ✅)
**External replications: 0**

## Why
The boundary test showed P*=(G3,G2,G1,0.7) is solve-safe but costs +3.0% ops on a G1-only
mix, and that a G1-first policy is cheaper there. That implies a learnable mix distinction
exists. The open question: can a controller **infer the mix from observable, label-free
statistics** — grammar fit success and validation accuracy on the task's visible splits — and
switch policy online?

## Design
Stream of **80 tasks per seed** (40 G1-only + 40 G3-only, seeded shuffle), 8 fresh seeds
10061–10068. Batches of 5. For each batch the controller reads only visible fit/validation
statistics and chooses the order:
`G1-first if visible G1 success ≥ visible G3 success, else G3-first` (threshold fixed at 0.7,
isolating the order decision). `hidden_eval` is never read by the controller.

Arms: ADAPTIVE, fixed P*, fixed G1-first, random order per batch, ORACLE_MIX (family known),
ORACLE_TASK (best of 24 policies per task).

## Result (8-seed aggregate; solve / mean ops)

| arm | solve | ops |
|---|---:|---:|
| ADAPTIVE | 0.9828 | **40,354** |
| PSTAR (fixed) | 0.9828 | **39,819** |
| G1FIRST (fixed) | 0.9828 | 43,184 |
| RANDOM | 0.9828 | 41,398 |
| ORACLE_MIX | 0.9828 | 38,776 |
| ORACLE_TASK | 0.9828 | 38,776 |

- **H1 ✅** no solve loss (all arms 0.9828).
- **H2 ❌** ADAPTIVE uses **1.3% more ops** than fixed P* (40,354 vs 39,819), not ≤0.85×.
- **H3 ❌** it captures **−51%** of the oracle's saving (it moves in the wrong direction).
- **H4 ✅** it does switch order (68 switches across 8 seeds), so it is not a constant policy.
- **Verdict: `NOT_SUPPORTED`.**

## Interpretation

1. **The label-free statistics do not separate the mixes.** G1's grammar often fits and
   validates well even on G3-only tasks, so the rule frequently chooses G1-first where P* is
   better. The per-mix distinction found retrospectively in the boundary test is **not
   accessible through these observations**.
2. **Switching is not free.** The adaptive controller pays 1.3% more than the fixed P*, so a
   weak classifier is worse than no classifier. This is the strongest form of the PRIM-7
   collapse under a cleaner design: the controller *does* switch, but misclassifies.
3. **The invariant policy remains the best practical fixed policy** in this substrate. P* is
   solve-safe everywhere and only 2.7% above the oracle on the mixed stream.

## Honest limits
One observation set, one classification rule, a simulated grammar table, 8 seeds, constructed
G1/G3 stream; the oracle knows the family label. A richer observation model (e.g., per-task
grammar difficulty distributions, sequential Bayesian updating, or a learned classifier with a
larger dev sample) might recover the signal; this study does not rule that out. One host, one
team; **0 external replications**.

## What this changes
It removes the simplest path to a mix-conditioned third-order controller: reading off grammar
fit/validation rates and switching. Any future claim of third-order mix conditioning must
either (a) demonstrate a classifier that separates mixes from observable data, or (b) show a
gain over the invariant P* on a mixed stream.

## Evidence
`infer.py` (imports the frozen PRIM-5 table; no new tasks) · `PRIM6_MIXINFER.json` (per-seed
arms, capture, switches, flags, verdict). Seal: RFC-6962 Merkle + internal Ed25519.
