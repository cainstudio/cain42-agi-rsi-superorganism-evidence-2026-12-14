# Reproduction instructions

## Verify the sealed package (standard library only)

```bash
cd CAIN42_RSI_COMP2_COMPOSITION_EXPOSING_2026-12-13
python3 verify_comp2_offline.py
```

Expected: `COMP2 VERIFIED` (checks the prereg SHA, dev gates, 24 seeds, all arm means,
the FWD–LODO sign test, the frozen flags/verdict, selection-cost accounting, and the
corrected random control).

## Inspect the evidence

- `COMP2_DEV.json` — dev-salt validity gates V1–V8 and the separate-salt marginal gain.
- `COMP2_DEV_ATTEMPT1_T2_REDUNDANT.json` — rejected first family (preserved).
- `COMP2_PREREGISTRATION.json` — frozen design, seeds, hypotheses, decision rule.
- `COMP2_RESULTS.json` — 216 raw arm–seed rows, forward steps, selection cost, flags.
- `COMP2_RAND_CORRECTION.json` — post-hoc repair of the defective random control (D2).
- `COMP2_DEVIATIONS.json` — all deviations, including the two recipe rejections.
- `COMP2_LEDGER.json` — claim-level pass/partial/fail/not-tested ledger.

## Re-execute from scratch (new preregistration; not the sealed result)

```bash
cd /root/cain-studio-platform
python3 -m cain.meta_evo_v10.comp2_composition_exposing
```

This draws a fresh drand beacon, writes a new preregistration and new results, and **is not
a replication of the sealed run**. It requires the repository modules
(`cain/meta_evo_v4`, `cain/meta_evo_v5`, `cain/meta_evo_v10`) and, for RFC-3161 stamping,
network access to a public TSA; the stamp is optional for local re-execution.

Runtime on the reference host: ~10 s for the confirm phase plus ~1–2 min for dev gates and
forward selection. No paid API calls.

## Independent replication

This package has **0 unaffiliated external replications**. To submit one, provide: the exact
commit, your Python/OS, the commands, the complete stdout, and the verifier output. A result
counts as an external replication only after an unaffiliated party has executed it and the
maintainers have verified the report. Stars, downloads and invitations do not count.
