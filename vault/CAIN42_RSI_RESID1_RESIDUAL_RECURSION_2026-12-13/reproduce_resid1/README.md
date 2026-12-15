# Standalone External Reproduction Kit — RSI-RESID-1

**Organization:** FIRME AI CORPORATION  
**Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Replications Completed:** `0` (this kit invites unaffiliated external runs; internal runs do not count as external replication).

## Requirements

- Python 3.10+ (standard library only; **zero** CAIN imports, **zero** pip packages, **zero** network access, **zero** LLM calls).
- ~30–50 seconds on a single CPU core.

## Reproduce the Exact Frozen Confirmatory Run

```bash
python3 -I reproduce_resid1.py
```

Expected key outputs on the frozen drand seeds:
- `Verdict: RESIDUAL_RECURSION_AND_DIAGNOSTIC_FORGETTING_SUPPORTED`
- `Flags: H1..H7 all True`
- `Soundness: n_accepted_ab=726, n_fp_ab=0, cp_95_upper=0.004118`
- `Module C`: `AMB|UNPROBED_RECUR` Gen-2 OOD `0.2292` vs `ADAPTIVE_DISAGREE_PROBE` `1.0` (`2` queries vs `36` for `FIXED_12_PROBE`; `0` queries on unambiguous controls).
- `Module D`: `DISTRACTOR_FLOOD` `LRU=0.4` vs `ADAPTIVE_META=1.0`; `REGIME_SHIFT` `LFU_SPAN=0.2` vs `ADAPTIVE_META=1.0`.

## Reproduce on Completely Independent Fresh Seeds

```bash
python3 -I reproduce_resid1.py --fresh-seed 20261214
```

## Verify the Sealed Evidence Bundle Offline

From the parent directory (`CAIN42_RSI_RESID1_RESIDUAL_RECURSION_2026-12-13/`):

```bash
python3 -I verify_resid1_offline.py
python3 -I verify_resid1_offline.py --tamper-test
```
