# REPRODUCTION KIT v2 — REPAIRED AND END-TO-END TESTED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Unaffiliated external replications: 0** (this kit enables them; it does not count as one)

## 1. What was broken

The previous kit (`CAIN_HO7_EXTERNAL_REPRODUCTION_KIT`) could not run:

- `reproduce_all.sh` pointed at `src/cain_meta_evo_v6/...`, a path that does not exist.
- It re-drew fresh drand seeds, so it could not reproduce the frozen numbers.
- No offline verifier covered the new results (E4 repair, M2 repair, composition,
  placebo, transfer, ablation).

## 2. What v2 does

`CAIN_REPRODUCTION_KIT_V2/`

1. **`verify_all.sh`** — runs every standalone verifier offline (zero CAIN imports):
   E4, L5, low-meta, M2, R2G-comp, R2G, final, placebo, transfer, cascade, and the
   legacy HO7 offline verifier. Prints `ALL VERIFIERS PASS` only if all succeed.
2. **`reproduce_strongest.sh`** — re-executes the two strongest confirmations
   (HO5-E4 `L4_AB720`, HO7-M2 `M2_AB600`) with the **frozen drand seeds** into a
   sandbox directory (never overwriting evidence), then compares effect size,
   ops ratio, and verdict against the frozen files.
3. **`Dockerfile`**, `requirements.txt` (stdlib only), replication report template.

Frozen-seed reuse is gated by `CAIN_REUSE_FROZEN_SEEDS=1` and
`CAIN_FROZEN_DIR`; default behaviour is unchanged, so prior preregistrations
remain exactly reproducible.

## 3. End-to-end test (this cycle)

```
bash CAIN42_RSI_HO7_2026-12-12/CAIN_REPRODUCTION_KIT_V2/verify_all.sh
→ ALL VERIFIERS PASS

bash CAIN42_RSI_HO7_2026-12-12/CAIN_REPRODUCTION_KIT_V2/reproduce_strongest.sh
→ E4: 0.6040 / 0.9227x / PASS
→ M2: 0.4355 / 0.9621x / PASS
→ REPRODUCTION MATCH
```

Exact reproduction of the two headline metrics from the frozen seeds.

## 4. What this does and does not establish

| Claim | Status |
|---|---|
| The shipped evidence passes independent offline verification | **YES** |
| The two headline results re-execute bit-for-bit from frozen seeds | **YES** |
| An unaffiliated team has run the kit | **NO** (0) |
| External replication | **STILL 0** |

A runnable kit is a precondition for external replication, not a substitute for
it. The count remains **0** until an unaffiliated reviewer actually executes it
and reports.

## 5. Evidence

- `CAIN_REPRODUCTION_KIT_V2/verify_all.sh` (tested: ALL VERIFIERS PASS)
- `CAIN_REPRODUCTION_KIT_V2/reproduce_strongest.sh` (tested: REPRODUCTION MATCH)
- `CAIN_REPRODUCTION_KIT_V2/compare_reproduction.py`
- `CAIN_REPRODUCTION_KIT_V2/README.md`, `Dockerfile`, template
