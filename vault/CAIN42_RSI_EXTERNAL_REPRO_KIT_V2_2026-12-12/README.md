# RSI External Reproduction Kit v2 — Adversarial Validation of Active Probing

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External replications to date: 0.**
**Local execution is internal validation, not replication.**

## What v2 adds

v1 showed that entropy-guided probes beat a passive order. v2 tests whether the
gain is specifically **information-guided**, not merely adaptive:

- `passive`: shuffled fixed order.
- `fixed`: first K probes.
- `random`: a random probe each step (adaptive, not information-guided).
- `active`: maximum entropy of the candidate partition.
- `reversed`: minimum entropy (deliberately anti-informative).

## Preregistered falsifiers (`PREDICTIONS.json`)

| id | prediction |
|---|---|
| P1 | active@1 ≥ 0.60 |
| P2 | active@1 − random@1 ≥ 0.20 |
| P3 | active@1 − fixed@1 ≥ 0.25 |
| P4 | reversed@1 ≤ passive@1 |
| P5 | active@2 ≥ 0.95 |

Any false prediction means this kit does not reproduce the mechanism.

## Run

```bash
python3 active_probe_repro_v2.py --out run_output_v2.json
python3 verify_kit_v2.py
```

## Internal validation result

| policy | success@1 | success@2 |
|---|---:|---:|
| passive | 0.393 | 0.797 |
| fixed | 0.373 | 0.797 |
| random | 0.430 | 0.827 |
| **active** | **0.723** | **1.000** |
| reversed | 0.187 | 0.187 |

All five predictions pass: the gain over adaptive random is **+0.293**, over a
fixed order **+0.350**, and anti-informative selection is worse than passive.
This is evidence that the mechanism is specifically information-guided.

## What it does and does not show

- **Shows:** the qualitative mechanism survives a clean independent
  implementation and is distinguishable from adaptive/fixed/anti-informative
  policies.
- **Does not show:** the original effect sizes, any AGI/RSI capability, or
  external validity. A run by the operator is not independent.

## External replication

Only an unaffiliated run counts. Fill in
`REPRODUCTION_REPORT_TEMPLATE_V2.md` with the command, Python version, output
hash, and whether all predictions passed. Do not edit the kit or predictions;
report deviations.

## Integrity

`SHA256SUMS.txt` and `MERKLE_MANIFEST.json` cover every file; the manifest is
signed with the operator-held evidence key. Integrity is not truth.
