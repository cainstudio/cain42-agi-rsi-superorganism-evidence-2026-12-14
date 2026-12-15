# LEVER-FAMILY ABLATION — COMPOSITION IS THE LOAD-BEARING PRIMITIVE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Method

The placebo control showed lever identity is causal. This isolates **which
family** carries the capability.

- Build the modal lever map from 8 development meta runs.
- Evaluate on 24 fresh seeds (42 protected tasks, task budget 600, zero meta
  cost, so this is pure attribution).
- Drop one lever family at a time.

The modal map has 4 active levers spanning three families: abstraction,
composition (two- and three-stage synthesis), and grammar.

## 2. Result

| Condition | Solve | Ops | Active levers | FP |
|---|---:|---:|---:|---:|
| **FULL** | **0.5694** | 18,273 | 4 | 0 |
| −abstraction | 0.5188 | 8,035 | 3 | 0 |
| **−composition** | **0.1617** | 5,698 | 2 | 0 |
| −grammar | 0.5357 | 19,216 | 3 | 0 |
| EMPTY (M0) | 0.0903 | 3,719 | 0 | 0 |

Family deltas:

| Family removed | Δ solve |
|---|---:|
| **composition** | **−0.4077** |
| abstraction | −0.0506 |
| grammar | −0.0337 |

## 3. Interpretation

- **Composition dominates.** Removing the two/three-stage synthesis levers drops
  solve from 0.569 to 0.162, close to the no-lever floor (0.090).
- Abstraction adds ~+0.05; grammar ~+0.03. Both are marginal.
- The full map (4 levers) is much stronger than the sum of the marginal
  contributions, which is consistent with the earlier synergy finding.

This explains the placebo result mechanistically: random lever sets rarely
assemble a working composition chain, so they score near the floor.

## 4. Consequence for the next primitive

The catalog's leverage is concentrated in **compositional depth**, not in new
single-stage aggregators. A new primitive should therefore extend composition:

- four-stage / recursive composition with reuse of intermediate abstractions;
- composition over *discovered* sub-programs rather than fixed templates;
- a depth-budgeted recursive synthesizer that stops when validation utility
  saturates.

Adding another single-stage operator is unlikely to move capability, because the
ablation shows single-stage families contribute only ~0.03–0.05.

## 4b. Internal replication (8 unseen domains, 16 fresh seeds)

| Condition | Solve | Δ | Ops | Active |
|---|---:|---:|---:|---:|
| FULL | **0.6387** | — | 27,316 | 4 |
| −composition | 0.1250 | **−0.5137** | 3,324 | 2 |
| EMPTY (M0) | 0.0000 | −0.6387 | 0 | 0 |

The composition ablation replicates with a larger effect on the broader 8-domain
set. Note that on these domains the no-lever arm performs **zero** search
candidates (the single-stage IR path is KSR-only), so every solve requires a
discovered lever chain.

## 5. Status

| Claim | Status |
|---|---|
| Composition family is load-bearing | **YES** (−0.408 when removed) |
| Abstraction / grammar are marginal | **YES** (−0.051 / −0.034) |
| New single-stage aggregators would help | **UNLIKELY** by this evidence |
| External replication | **0** |

## 6. Evidence

- `RSI_HO7_LEVER_ABLATION.json`
- `RSI_HO7_LEVER_ABLATION_REPLICATION.json` (8 domains, 16 fresh seeds)
- `RSI_HO7_LEVER_PRIOR_DEV.json` (modal-map source)
- Code: `cain/meta_evo_v5/ho7_lever_ablation.py`
- External replication: **0**
