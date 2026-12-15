# RSI Pairing Audit — Active-Probing Reproduction Suite

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Result:** PASS — the advantage does not depend on the deterministic hidden-atom/pool-seed pairing.

## Independent hidden-atom results

| endpoint | passive | active | gap | original active |
|---|---:|---:|---:|---:|
| v2_K1 | 0.387 | 0.703 | +0.317 | 0.723 |
| v3_K1 | 0.327 | 0.600 | +0.273 | 0.593 |
| v4_K4 | 0.383 | 0.747 | +0.363 | 0.720 |
| v4_K6 | 0.577 | 0.887 | +0.310 | 0.840 |

## Checks

| check | result |
|---|---|
| C1_v2_gap_ge_0.20 | PASS |
| C2_v3_gap_ge_0.15 | PASS |
| C3_v4_gap_ge_0.20 | PASS |
| C4_active_within_0.06_of_original | PASS |
| C5_passive_within_0.06_of_original | PASS |

## Reading

The suite's hidden atom was paired with the probe-pool seed. Re-running with
an independent hidden draw leaves the active-passive gap intact (v2 +0.316,
v3 +0.273, v4 +0.364 at K=4). The deterministic pairing is a limitation of
the kit, not the cause of the effect.

This is an internal audit. External replication remains 0.
