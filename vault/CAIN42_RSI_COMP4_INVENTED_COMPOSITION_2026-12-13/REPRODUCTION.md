# Reproduction instructions

## Verify the sealed package (standard library only)

```bash
cd CAIN42_RSI_COMP4_INVENTED_COMPOSITION_2026-12-13
python3 verify_comp4_offline.py
```

Expected: `COMP4 VERIFIED` (prereg SHA, 256 rows, per-family means, composed-vs-random sign
tests, selected pairs, fit cost, flags and verdict).

## Inspect the evidence

- `COMP4_PREREGISTRATION.json` — composition space, families, seeds, hypotheses.
- `COMP4_RESULTS.json` — 256 raw rows: engine 1×/8×, composed, oracle, ablations, random,
  selected pair, fit ops, engine ops, FP.
- `COMP4_LEDGER.json` — claim and gate status.
- `COMP4_DISCLOSURE.md` — public draft.

## Re-execute from scratch (new preregistration; not the sealed result)

```bash
cd /root/cain-studio-platform
python3 -m cain.meta_evo_v10.comp4_invented_composition
```

Fresh drand beacon, new preregistration/results. Requires the repository modules; RFC-3161
stamping needs a public TSA (optional locally). No paid API calls. Runtime ~2–3 min.

## Independent replication

There are **0 unaffiliated external replications**. Submit the exact commit, Python/OS, commands,
full stdout and verifier output. Only an unaffiliated execution verified by the maintainers counts.
