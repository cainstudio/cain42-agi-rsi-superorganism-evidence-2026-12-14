# RSI-PRIM-29 Standalone External Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External replications recorded so far:** `0`

This directory is completely self-contained. It requires **only Python 3.10+ standard library**
(zero `pip install`, zero network calls, zero CAIN repository dependencies).

## 1. Exact reproduction of the frozen confirmatory run (~4–5 s)

```bash
python3 reproduce_prim29.py
```

Expected reference values (exact match on the 12 drand-derived seeds):
- Lineage A schema: `SELF_DIAG`, Lineage B schema: `FIXED_FACTOR:sum_sq`
- G1 discovery ops: `quotient=1568` vs `precomp_brute=2115` (`0.7414x`) vs `prim28=21801` (`0.0719x`)
- `T1`: `QUOTIENT_G1` `1.0000 (72/72)` vs `BASELINE` `0.0000 (0/72)`
- `T2`: `G1_LINEAR_TRANSFER` `1.0000 (72/72)` vs `BASELINE_LIN` / `SINGLE_TERM_G1` / `WRONG_LINEAGE_PRIM` `0.0000 (0/72)`
- `T3`: `SCHEMA_GUIDED` `1.0000 (96/96)` @ `96.6` ops vs `QUOTIENT_COLD` `190.8` ops vs `PRECOMP_BRUTE` `292.6` ops; `G1_TERMS_ONLY` `0.0000`; `CROSS_LINEAGE_SCHEMA_ONLY` `0.0000`
- `T4`: `SCHEMA_GUIDED` `1.0000 (72/72)` @ `258.3` ops vs `QUOTIENT_COLD` `200.8` ops vs `PRECOMP_BRUTE` `577.8` ops; `SCHEMA_ONLY` `0.0000`
- `T5`: `RECURSIVE_G2_QUOTIENT` `1.0000 (72/72)` @ `201.2` ops vs `NONREC_D3_1X_MATCHED` `0.0139 (1/72)` vs `NONREC_D3_5X_COMPUTE` `0.0833 (6/72)` vs `RANDOM_COMPOSE_C1_1X` `0.0556 (4/72)` vs `NONREC_G1_QUOTIENT` / `WRONG_LINEAGE_G2` `0.0000`
- `T6`: `0.0000 (0/36)` across all 5 arms
- Total accepted: `827` | False positives: `0`

## 2. Independent fresh-seed stress test on your own machine

```bash
python3 reproduce_prim29.py --fresh-seed 20261214
```

## 3. Offline verification of the full sealed bundle (from parent directory)

```bash
python3 ../verify_prim29_offline.py
```

If you are an unaffiliated researcher and complete an independent run, your results (positive or
negative) are welcomed as the first external replication. Internal runs by FIRME AI CORPORATION
are never counted as external replications.
