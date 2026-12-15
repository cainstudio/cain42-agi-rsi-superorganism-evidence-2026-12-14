# RSI-RESID-3 Standalone Reproduction Kit

Python 3.10+ standard library only. No network, no CAIN repository imports; the `cain` subset is bundled locally.

```bash
cd reproduce_resid3
python3 -I reproduce_resid3.py
```

Expected (~22 s):

- H1: `STATIC_NOISE` solve `0.852941`, `11,262.48` ops, eff `0.762841`; `STATIC_EXACT` `0.647059`, `3,377.61`, `0.620038`; `V3_INSTEP` `0.852941`, `12,845.80`, `0.750175`.
- H2: traps `40`, detected `36` (`0.90`), certificate `20`, clean `499`, false rejections `51` (`0.102204`).

The kit reproduces the frozen confirmatory numbers. It is not an independent scientific replication unless run by an unaffiliated operator on an independently controlled machine. External replications remain `0` until then.
