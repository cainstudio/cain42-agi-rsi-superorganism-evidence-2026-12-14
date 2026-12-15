# ANYTIME BUDGET CASCADE — CAPABILITY SUPERSET, NO COMPUTE SAVING

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Idea

If a cheap search pass solves a task, skip the full pass. Run the full pass only
on failures. The full pass uses the **same RNG stream** as the direct arm, so its
outcome is reproduced exactly; the cascade is a capability superset of the direct
arm by construction. The hoped-for win was lower operations.

Arms (same meta phase, same seeds, same protected 42 tasks):

- `DIRECT600`: one pass at task budget 600
- `CASCADE`: pass at 300; unsolved tasks re-run at 600
- `CM`: universal nonrecursive control

## 2. Result

| Arm | Solve | Eval ops | Full ops | FP |
|---|---:|---:|---:|---:|
| DIRECT600 | 0.8065 | 9,217 | 25,682 | 0 |
| **CASCADE** | **0.8155** | 11,653 | **28,118** | **1** |
| CM | 0.3862 | 25,472 | 41,937 | 0 |

- **P1 capability superset: +0.0089** (95% CI +0.0037 to +0.0142; 10 wins, 0 losses) — confirmed.
- **P2 efficiency: ops ratio 1.0948× > 0.85 gate → FAIL.**
- **P3: 1 false positive → FAIL the zero-FP requirement.**
- **Verdict: `CASCADE_NOT_SUPPORTED`.**

(CM's 41,937 ops is high for this seed/RNG stream; the clean comparison is
CASCADE vs DIRECT600, which share meta and tasks.)

## 3. Why it failed

Per-task cost is **difficulty-dominated, not cap-dominated**:

- Solvable tasks terminate quickly at any budget; the cap almost never binds.
- The cap binds mainly on tasks that will fail anyway.
- A cheap-first pass therefore adds a *second* attempt on the hardest tasks,
  duplicating their cost, while saving almost nothing on easy tasks where the
  direct pass was already cheap.

`low_only` = 30.3 of 42 tasks solved in the cheap pass, yet total eval ops still
rose 26%. The cheap pass is not cheaper per solved task in this regime.

The single false positive occurred in the cheap pass (seed 4327334). A shorter
budget can lower the evidence bar for a positive, which is exactly the wrong
direction for a zero-FP protocol.

## 4. Consequence

Scheduling tricks — renaming, retrying, cascading, routing — do **not** create
compute headroom here. The only mechanism that has produced real efficiency in
this program is finding **better levers** per unit meta compute (the adaptive
budget and meta-budget cuts both worked by changing search depth, not by
re-ordering the same work).

This is consistent with the causal control: capability tracks lever identity,
and the placebo shows scheduling/count alone does nothing.

## 5. Status

| Claim | Status |
|---|---|
| Cascade is a capability superset of direct | **YES** (+0.0089) |
| Cascade saves ≥15% ops | **NO** (1.0948×, worse) |
| Cascade preserves zero FP | **NO** (1 FP) |
| Scheduling tricks create headroom | **NO** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO7_CASCADE_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_CASCADE_RESULTS.json`
- Code: `cain/meta_evo_v5/phase_rsi_ho7_cascade.py`
- External replication: **0**
