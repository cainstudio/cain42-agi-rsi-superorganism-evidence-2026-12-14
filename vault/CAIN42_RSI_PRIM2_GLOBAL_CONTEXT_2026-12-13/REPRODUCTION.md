# Reproduction instructions

## Verify the sealed package (standard library only)

```bash
cd CAIN42_RSI_PRIM2_GLOBAL_CONTEXT_2026-12-13
python3 verify_prim2_offline.py
```

Expected: `PRIM2 VERIFIED` (prereg SHA, 384 rows, per-family means, synth-vs-random sign tests,
selected programs, novelty counts, fit cost, flags and verdict).

## Inspect the evidence

- `PRIM2_PREREGISTRATION.json` — gap, synthesis space, families, seeds, hypotheses.
- `PRIM2_RESULTS.json` — 384 raw rows: engine 1×/8×, synthesized, random, ablation, selected
  program, fit ops, engine ops, catalog novelty matches, FP.
- `PRIM2_LEDGER.json` — claim and gate status.
- `PRIM2_DISCLOSURE.md` — public draft.

## Re-execute from scratch (new preregistration; not the sealed result)

```bash
cd /root/cain-studio-platform
python3 -m cain.meta_evo_v10.prim2_global_context
```

Fresh drand beacon, new preregistration/results. Requires the repository modules; RFC-3161
stamping needs a public TSA (optional locally). No paid API calls. Runtime ~2–3 min.

## Independent replication

There are **0 unaffiliated external replications**. Submit the exact commit, Python/OS, commands,
full stdout and verifier output. Only an unaffiliated execution verified by the maintainers counts.
