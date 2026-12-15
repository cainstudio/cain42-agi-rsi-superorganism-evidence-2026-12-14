# RSI-CERT-1 supplementary control — the PRIOR gap is probe coverage, not the revision budget

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Post-hoc control for the one replicated contrast in RSI-CERT-1 (`PRIOR` 18/256 vs declared-
domain 3/256 on masquerade). `PRIOR` differs from the declared-domain arms in two ways: it uses
the previous generation's narrow task `check` set **and** it disables the post-expansion revision
budget. This control gives the narrow check set the **same revision budget** (4 extra labels
after expansion) to test whether labels, rather than coverage, explain the gap.

## Result (same 8 test seeds as RSI-CERT-1, 256 tasks per kind)

| arm | MASQUERADE false commits | solve | mean labels |
|---|---:|---:|---:|
| PRIOR (sealed, no revision) | 18 / 256 | 0.9219 | 2.24 |
| **PRIOR + revision (this control)** | **18 / 256** | 0.9297 | 2.25 |
| CERT (sealed, declared domain) | 3 / 256 | 0.9883 | 2.18 |

`AMBIGUOUS_IN_BASE`: PRIOR + revision 0/256 (solve 1.000).

## Conclusion

Adding the revision budget to the narrow check set changes nothing on masquerade (18 → 18).
The replicated 6× gap is therefore attributable to **which domain the probes cover**, not to the
label budget. This is consistent with RSI-CERT-1's `RANDOM3_L8` result (labels never bind) and
with RSI-CERT-2's independent replication (26/256 vs 3/256).

## Scope

Post-hoc supplementary control, not a preregistered endpoint. It reads the frozen CERT-1 test
seeds and does not alter CERT-1's preregistration or results. Replays 512 tasks; no model calls.
`CONTROL_RESULTS.json` records the numbers; `run_control.py` is the exact script.
