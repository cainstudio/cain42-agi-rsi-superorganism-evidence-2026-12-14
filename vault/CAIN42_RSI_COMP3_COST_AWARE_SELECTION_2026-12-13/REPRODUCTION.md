# Reproduction instructions

## Verify the sealed package (standard library only)

```bash
cd CAIN42_RSI_COMP3_COST_AWARE_SELECTION_2026-12-13
python3 verify_comp3_offline.py
```

Expected: `COMP3 VERIFIED` (prereg SHA, 504 raw rows, per-family means, selection costs,
total-cost ratios, the five flags and the verdict).

## Inspect the evidence

- `COMP3_PREREGISTRATION.json` — families, selector rule, dev/confirm seeds, hypotheses.
- `COMP3_RESULTS.json` — 504 raw rows, selection traces (hard tasks, removal drops,
  candidate vs ALL10 solve/ops, accept/decline), selection ops, contrasts, flags, verdict.
- `COMP3_LEDGER.json` — claim-level and gate-level status.
- `COMP3_DISCLOSURE.md` — public draft.

## Re-execute from scratch (new preregistration; not the sealed result)

```bash
cd /root/cain-studio-platform
python3 -m cain.meta_evo_v10.comp3_cost_aware_selection
```

This draws a fresh drand beacon and writes a new preregistration/results. It requires the
repository modules and, for RFC-3161 stamping, network access to a public TSA; the stamp is
optional for local re-execution. No paid API calls. Runtime on the reference host: ~2–3 min.

## Independent replication

There are **0 unaffiliated external replications**. To submit one, provide the exact commit,
Python/OS, commands, full stdout and the verifier output. Only an execution by an unaffiliated
party, verified by the maintainers, counts as external replication.
