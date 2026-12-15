# RSI-RESID-7 Standalone Reproduction Kit

Python 3.10+ standard library only. No network, no CAIN repository imports; the `cain` subset is bundled locally.

```bash
cd reproduce_resid7
python3 -I reproduce_resid7.py
```

Expected (~32 s):

- `STATIC`: solve `0.852941`, `14,362` ops/step
- `BUDGET3`: solve `0.941176`, `15,179` ops/step
- `BEAM`: solve `0.852941` (same cap, gains nothing)
- delta `+0.088235`, ops ratio `1.0569`, efficiency delta `+0.0817`

The kit reproduces the frozen confirmatory numbers on seeds 33–48. It is not an independent
scientific replication unless an unaffiliated operator runs it on an independently controlled
machine. External replications remain `0` until then.
