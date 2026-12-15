# RSI External Reproduction Kit — Active Probing (Reduced)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External replications to date: 0.**
**Local execution in this repository is internal validation, not replication.**

## What this kit is

A **dependency-free, reduced reimplementation** of the active-probing mechanism
studied in RSI-HO-21, written in plain Python 3 (standard library only). Twelve
list→int atoms form the hypothesis space; a hidden atom is observed through
scalar outputs on probe inputs the policy chooses.

- `passive`: fixed shuffled probe order.
- `active`: probe maximizing the entropy of the current candidate partition.

It is **not** the CAIN engine and does **not** reproduce the original numbers.
It tests whether the qualitative mechanism — information-guided probe selection
identifies the hidden atom with fewer observations than a passive order — holds
in a clean independent implementation.

## Run it

```bash
python3 active_probe_repro.py --out run_output.json
python3 verify_kit.py
```

`verify_kit.py` re-runs the kit in an isolated interpreter and checks the output
against `EXPECTED_OUTPUT.json`.

## Expected result (internal validation)

| K | passive success | active success |
|---|---:|---:|
| 1 | 0.393 | **0.723** |
| 2 | 0.797 | **1.000** |
| 3 | 0.940 | **1.000** |

Claim checks: active − passive at K=1 = **0.330** (gate ≥0.20); active@2 = 1.000;
passive@2 = 0.797.

## What it does and does not show

- **Shows:** the mechanism is not an artifact of one codebase; a minimal
  independent implementation reproduces the qualitative advantage.
- **Does not show:** the original effect sizes, any AGI/RSI capability, or
  external validity. A local run by the same operator is not independent.

## How to contribute an external replication

Only a run by an unaffiliated party counts. Fill in
`REPRODUCTION_REPORT_TEMPLATE.md` and return it with:

1. the exact command and Python version,
2. `run_output.json`,
3. the SHA-256 of `run_output.json`,
4. whether all claim checks passed, and any deviations.

Do not edit `EXPECTED_OUTPUT.json` or the kit; report deviations instead.

## Integrity

`SHA256SUMS.txt` and `MERKLE_MANIFEST.json` cover every file; the manifest is
signed with the operator-held evidence key. Cryptographic integrity establishes
record integrity, not scientific truth.
