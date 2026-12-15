# RSI-META3-2 (`CDME-3.2`) — Standalone External Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
**External replications completed:** `0`

Pure Python 3 standard library only (zero external packages, zero CAIN imports). Tested under `python3 -I` isolated mode:

```bash
# 1. Exact reproduction of frozen drand seeds (prereg 62d773e4...)
python3 -I reproduce_meta3_2.py

# 2. Independent fresh-seed replication across all 4 domains
python3 -I reproduce_meta3_2.py --fresh-seed 20261215

# 3. Full zero-CAIN offline verification + 6-mutation tamper test
python3 -I ../verify_meta3_v2_offline.py --tamper-test
```
