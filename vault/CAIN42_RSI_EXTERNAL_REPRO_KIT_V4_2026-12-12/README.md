# RSI External Reproduction Kit v4 — Larger Space + Noise

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External replications to date: 0.**
**Local execution is internal validation, not replication.**

## What v4 tests

v3 transferred the mechanism to strings. v4 makes the problem harder: **20**
string→int atoms (10 from v3 + 10 more) and **observation noise** uniform on
`{-1,0,+1}`. The policy keeps a Bayesian posterior over atoms.

Policies: `passive`, `fixed`, `random` (adaptive), `active` (posterior
predictive entropy), `reversed` (minimum entropy).

## Preregistered falsifiers (`PREDICTIONS_V4.json`)

| id | prediction |
|---|---|
| P1 | active@4 ≥ 0.65 |
| P2 | active@4 − passive@4 ≥ 0.20 |
| P3 | active@4 − random@4 ≥ 0.20 |
| P4 | active@6 ≥ 0.75 |
| P5 | reversed@4 ≤ passive@4 |

Any failure weakens the robustness claim.

## Run

```bash
python3 active_probe_repro_v4.py --out run_output_v4.json
python3 verify_kit_v4.py
```

## Internal validation result

| policy | success@2 | success@4 | success@6 |
|---|---:|---:|---:|
| passive | 0.143 | 0.360 | 0.593 |
| fixed | 0.153 | 0.373 | 0.577 |
| random | 0.157 | 0.360 | 0.540 |
| **active** | **0.393** | **0.720** | **0.840** |
| reversed | 0.033 | 0.053 | 0.057 |

All five predictions pass. At K=4, active beats passive by **+0.360** and
adaptive random by **+0.360**; at K=6, active reaches **0.840** vs passive
0.593. Anti-informative selection remains near floor.

## What it does and does not show

- **Shows:** the active-probing advantage survives a larger hypothesis space and
  noisy observations in a clean independent implementation.
- **Does not show:** the original effect sizes, external validity, or any
  AGI/RSI capability. An operator run is not independent.

## External replication

Only an unaffiliated run counts. Fill in
`REPRODUCTION_REPORT_TEMPLATE_V4.md` with the command, Python version, output
hash, and whether all predictions passed.

## Integrity

`SHA256SUMS.txt` and `MERKLE_MANIFEST.json` cover every file; the manifest is
signed with the operator-held evidence key. Integrity is not truth.
