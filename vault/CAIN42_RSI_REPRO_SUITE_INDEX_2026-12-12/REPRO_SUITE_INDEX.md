# RSI Active-Probing Reproduction Suite — Index

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**External replications recorded:** 0

| kit | claim | kit SHA-256 (first 16) | internal | signature |
|---|---|---|---|---|
| `v1_integer_lists` | entropy-guided probes beat a passive order on 12 integer-list atoms | `f225f4175046a5bc` | PASS | True |
| `v2_adversarial` | the gain is information-guided, not merely adaptive or fixed | `b14f50e985828e50` | PASS | True |
| `v3_strings` | the mechanism transfers to string inputs and a new atom catalog | `0acd8dfc7ae686a2` | PASS | True |
| `v4_noisy20` | the mechanism survives 20 atoms and observation noise | `dc1e313f5403696d` | PASS | True |

## Run the whole suite

```bash
python3 -I verify_suite.py
```

Each kit is also independently runnable: `python3 -I <kit_dir>/verify_kit*.py`.

## What counts as replication

Only an unaffiliated party running a kit and recording the output hash in the
canonical append-only ledger (`CAIN42_EXTERNAL_REPRODUCTIONS.json`). A local
suite run, operator-controlled CI, or CAIN-internal execution is internal
validation. The ledger currently records **0** external replications.
