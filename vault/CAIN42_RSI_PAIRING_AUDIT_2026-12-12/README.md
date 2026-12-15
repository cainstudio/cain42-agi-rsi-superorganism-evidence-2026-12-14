# RSI Pairing Audit — Active-Probing Reproduction Suite

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** adversarial internal audit. **External replications: 0.**

## What this tests

The kits pair the hidden atom with the probe-pool seed deterministically
(`hidden = NAMES[seed % len]`). If the reported advantage depended on that
pairing, the kit would be confounded. This audit re-runs the key endpoints with
an **independent hidden-atom draw**.

Independent rule:
`random.Random(0x9E3779B9 ^ seed*2654435761).choice(NAMES)`.

## Result

| endpoint | passive | active | gap | original active |
|---|---:|---:|---:|---:|
| v2, K=1 | 0.387 | 0.703 | +0.317 | 0.723 |
| v3, K=1 | 0.327 | 0.600 | +0.273 | 0.593 |
| v4, K=4 | 0.383 | 0.747 | +0.363 | 0.720 |
| v4, K=6 | 0.577 | 0.887 | +0.310 | 0.840 |

All five preregistered checks pass:

- C1 v2 gap ≥0.20
- C2 v3 gap ≥0.15
- C3 v4 gap ≥0.20
- C4 independent active within 0.06 of original
- C5 independent passive within 0.06 of original

## Reading

The deterministic pairing is a **limitation of the kit**, not the cause of the
effect. The active–passive gap survives independent hidden-atom sampling across
both modalities, the larger noisy space, and the adversarial controls.

## Verify

```bash
python3 verify_pairing_audit.py
```

This re-runs the audit and recomputes every condition; it does not trust the
stored summary.

## Limits

Internal audit only. It does not create an external replication. Independent
scientific validation remains 0.
