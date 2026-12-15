# HO-7 CM GATE ADDENDUM

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

This updates the HO-7 gate table with the CM-primary confirmation. It does not
overwrite the earlier cold-start or complexity-selector records.

| Gate | Before | Now | Evidence |
|---|---|---|---|
| C. Successful cold-start selection | PARTIAL (compute fail vs Q1) | **PASS (confirmation-only)** | 2GEN `0.7341` vs CM `0.3790`, +0.3552, CI [+0.2970,+0.4133], ops `0.9886×` CM, 0 FP |
| D. Predictive meta-discovery | PARTIAL | **PASS (bounded)** | Cold-start adaptation selects M2, which then beats CM on unseen domains |
| E. Superior future-successor prediction | PARTIAL | **PASS (confirmation-only)** | Selected M2 beats CM by +0.3552 and Q1 by +0.2550 |
| M. Compute-matched superiority | PARTIAL | **PARTIAL (lifecycle)** | Confirmation-only pass (0.9886×); one-time selection costs 15.8× a run and needs ~156 uses to amortize |
| P. Intelligence-production improvement | PARTIAL / positive | **PARTIAL / positive** | Selection failure solved in capability and confirmation compute; lifecycle cost remains |

## Exact remaining boundary

The selector now passes the preregistered **confirmation-only** gate against the
compute-matched nonrecursive control. It does **not** pass a full-lifecycle
compute gate for a single use: the cold-start board costs 406,352 ops
(15.8× one confirmation run; break-even ≈156 uses).

The next experiment must make selection **amortized or streaming** — reuse the
board across many successor decisions, or validate a cheap proxy against the
board. That is a new preregistration, not a threshold change.

External replications: **0**. No claim of AGI, Level E, or independent
replication is made.
