# RSI External Reproduction Kit v3 — Cross-Modality Transfer (Strings)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External replications to date: 0.**
**Local execution is internal validation, not replication.**

## What v3 tests

v1/v2 used integer-list inputs. v3 changes the **input modality and the atom
catalog**: ten string→int atoms over an alphabet of letters, digits and
brackets. If the active-probing advantage survives, the mechanism is not tied to
the original integer-list substrate.

Policies: `passive`, `fixed`, `random` (adaptive), `active` (entropy),
`reversed` (anti-informative).

## Preregistered falsifiers (`PREDICTIONS_V3.json`)

| id | prediction |
|---|---|
| P1 | active@1 ≥ 0.50 |
| P2 | active@1 − passive@1 ≥ 0.15 |
| P3 | active@1 − random@1 ≥ 0.15 |
| P4 | active@2 ≥ 0.95 |
| P5 | reversed@1 ≤ passive@1 |

Any failure restricts the claim to integer-list inputs.

## Run

```bash
python3 active_probe_repro_v3.py --out run_output_v3.json
python3 verify_kit_v3.py
```

## Internal validation result

| policy | success@1 | success@2 |
|---|---:|---:|
| passive | 0.343 | 0.763 |
| fixed | 0.327 | 0.750 |
| random | 0.383 | 0.750 |
| **active** | **0.593** | **1.000** |
| reversed | 0.127 | 0.127 |

All five predictions pass. Active beats passive by **+0.250**, adaptive random by
**+0.210**, and anti-informative selection is worse than passive. The mechanism
**transfers across input modality and atom catalog** in this reduced
implementation.

## What it does and does not show

- **Shows:** the qualitative active-probing advantage is not specific to
  integer-list atoms; it survives a string modality and a new atom set.
- **Does not show:** the original effect sizes, external validity, or any
  AGI/RSI capability. An operator run is not independent.

## External replication

Only an unaffiliated run counts. Fill in
`REPRODUCTION_REPORT_TEMPLATE_V3.md` with the command, Python version, output
hash, and whether all predictions passed.

## Integrity

`SHA256SUMS.txt` and `MERKLE_MANIFEST.json` cover every file; the manifest is
signed with the operator-held evidence key. Integrity is not truth.
