# CAIN-42 Independent Reproduction Kit v2

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Unaffiliated external replications to date: 0**

This kit reproduces and verifies the two strongest verified results:

1. **HO5-E4 repair** — `L4_AB720` beats the universal compute-matched
   nonrecursive control by +0.6040 at 0.9227× ops (32/32 wins), replicated
   +0.6162 at 0.9233× (32/32), pooled 64/64, zero false positives.
2. **HO7-M2 repair** — `M2_AB600` beats CM by +0.4355 at 0.9621× ops (46/48),
   replicated +0.4221 at 0.9774× (46/48), pooled 92/96, zero false positives.

Both are **new variants**; the frozen L4@850 (1.0508×) and M2@850 (1.1206×)
E4/M2 failures are preserved.

## 1. Offline integrity check (seconds, zero CAIN imports)

```bash
bash CAIN42_RSI_HO7_2026-12-12/CAIN_REPRODUCTION_KIT_V2/verify_all.sh
```

Runs every standalone verifier, recomputes the statistics from the shipped raw
rows, verifies preregistration hashes and RFC-3161 timestamps, and prints
`ALL VERIFIERS PASS` only if every check succeeds.

## 2. Full re-execution (CPU minutes)

```bash
bash CAIN42_RSI_HO7_2026-12-12/CAIN_REPRODUCTION_KIT_V2/reproduce_strongest.sh
```

Re-runs both confirmations with their preregistered drand seeds into
`/tmp/cain42_reproduction_*` (never overwriting frozen evidence), then compares
the reproduced effect sizes, ops ratios, and verdicts against the frozen values.
It prints `REPRODUCTION MATCH` on success.

Requirements: Python 3.11+, `openssl` CLI, no third-party packages. No network
access is needed for the offline check; the re-execution reuses the seeds frozen
in the preregistrations.

## 3. Docker

```bash
docker build -f CAIN42_RSI_HO7_2026-12-12/CAIN_REPRODUCTION_KIT_V2/Dockerfile -t cain42-kit .
docker run --rm cain42-kit
```

## 4. Reporting

External reviewers should post results (including discrepancies or failures) at
https://github.com/cainstudio/cain-42-meta-evolution-2026-12-12/issues and use
`REPLICATION_REPORT_TEMPLATE.md`. Only genuinely completed, unaffiliated runs
will be recorded as external replications.
