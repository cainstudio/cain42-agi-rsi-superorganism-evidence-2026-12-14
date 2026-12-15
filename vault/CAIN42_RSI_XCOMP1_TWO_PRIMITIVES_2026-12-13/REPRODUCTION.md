# Reproduction instructions

## Verify the sealed package (standard library only)

```bash
cd CAIN42_RSI_XCOMP1_TWO_PRIMITIVES_2026-12-13
python3 verify_xcomp1_offline.py
```

Expected: `XCOMP1 VERIFIED` (prereg SHA, 256 rows, per-family means, composed-vs-random sign
tests, program sets, fit cost, flags and verdict).

## Inspect the evidence

- `XCOMP1_PREREGISTRATION.json` — families, composition space, seeds, hypotheses.
- `XCOMP1_RESULTS.json` — 256 raw rows: engine 1×/8×, composed, gate-only, global-only,
  random, selected pair, fit ops, novelty, FP.
- `XCOMP1_DEV_ATTEMPT1_SCALE_INVISIBLE.json` — two rejected dev designs and why.
- `XCOMP1_LEDGER.json`, `XCOMP1_DISCLOSURE.md`.

## Re-execute from scratch (new preregistration; not the sealed result)

```bash
cd /root/cain-studio-platform
python3 -m cain.meta_evo_v10.xcomp1_two_primitives
```

Fresh drand beacon, new preregistration/results. Requires the repository modules; RFC-3161
stamping needs a public TSA (optional locally). No paid API calls. Runtime ~2–3 min.

## Independent replication

There are **0 unaffiliated external replications**. Submit the exact commit, Python/OS, commands,
full stdout and verifier output. Only an unaffiliated execution verified by the maintainers counts.
