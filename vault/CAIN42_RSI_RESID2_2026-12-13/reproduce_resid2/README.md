# Standalone External Reproduction Kit — CAIN-42 `RSI-RESID-2`

**Organization:** FIRME AI CORPORATION  
**Standing Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Replications Completed:** `0` (internal tests do not count as external replication).

## Environment & Dependencies

- Python 3.10+ standard library **only** (`0` pip dependencies, `0` external APIs, `0` model calls, `0` network access).
- Full frozen confirmatory reproduction takes ~2 minutes on 1 CPU core (`--quick` takes ~30s).

## One-Command Reproduction (Isolated Python Mode)

```bash
# Exact frozen confirmatory drand seeds (~2 min):
python3 -I reproduce_resid2.py

# Quick 4-seed isolated check (~30 s):
python3 -I reproduce_resid2.py --quick

# Completely independent fresh seeds:
python3 -I reproduce_resid2.py --fresh-seed 20261214 --quick
```

## Expected Frozen Confirmatory Outputs
- `Obj A (all 9 regimes): COMP=0.9185 (false_sh=0.0) vs RESID1=0.837 (false_sh=0.6)`
- `Obj B (noise/unseen): UNIFIED=128/128 fp=0 trap_acc=0`
- `Obj C (3 typed domains): FUNC=1.0 SEQ=1.0 TREE=1.0 fp=0`
- `Obj D (7-phase stream): L3_META eff=0.8064 vs CM_L2=0.6821 vs HUMAN=0.7378 vs FROZEN_L2=0.8206`
- `Obj E (Fresh L3): INHERITED=0.8081 vs COLD=0.6842 vs FROZEN_L2=0.7908`
- `Soundness: fp=0/272 (CP95 upper=0.010953)`

## Known Limitations
- Gate `H7` is honestly classified `PARTIAL` (beats `COMPUTE_MATCHED_L2_ADAPT`, `HUMAN_DESIGNED_META`, and transfers to Fresh `L3`, but `STATIC_BEST_ARM`/`FROZEN_RESID2_L2` retained a `0.0142` efficiency edge on the 7-phase stream).
- Gate `H10` remains `FAIL (0 unaffiliated external replications)` until an independent operator runs this package on their own machine.
