# PROVENANCE CORRECTION — expanded_engine.py versioning

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## What was found

The integrity sweep found two historical verifiers failing:

- `verify_prior_acquisition.py` (3-domain prior): **INTEGRITY FAIL (1)**
- `verify_prior_transfer.py` (4-domain prior): **INTEGRITY FAIL (1)**

Cause: after both preregistrations were frozen, `cain/meta_evo_v7/expanded_engine.py`
was extended with `el_constraint_schema` for the five-domain test. The live file
hash changed:

| Version | Frozen hash | Used by |
|---|---|---|
| 3-domain | `9fc7e12c51621626…` | `PRIOR_ACQUISITION_PREREGISTRATION.json` |
| 4-domain | `42eb37e0900046d2…` | `PRIOR_TRANSFER_PREREGISTRATION.json` |
| live (5-domain) | `49a28d30ee822200…` | `PRIOR_5DOM_PREREGISTRATION.json` |

The original verifiers correctly compare against the **live** file, so they fail.
This is expected, not a data corruption.

## What was done

1. Recovered the historical engine snapshots from git:
   - `historical/expanded_engine_3dom.py` (`b6d73d770`) — hash `9fc7e12c…`
   - `historical/expanded_engine_4dom.py` (`491c2aa06`) — hash `42eb37e0…`
2. Added `verify_historical_provenance.py`, which checks every frozen hash
   against the repo **except** `expanded_engine.py`, which it checks against the
   archived snapshot, then recomputes H1/H2 from the raw rows.
3. Result: **STATUS PASS** (16/16 checks across both studies).

## What was not done

- No historical result, preregistration, raw row, or timestamp was altered.
- The original verifiers were **not** weakened; they still fail against the live
  file, which is the correct behaviour.
- No threshold was changed.

## Reproduction guidance

- **5-domain result:** fully reproducible against the live tree with
  `verify_prior_5dom.py`.
- **3-domain / 4-domain results:** use the archived engine snapshot (or check out
  the commit) and run `verify_historical_provenance.py`. The raw rows and TSA
  tokens are unchanged.

## Lesson for the architecture

Every preregistration must pin a **versioned** engine artifact, not a live path.
Future cycles should write `expanded_engine_vN.py` and hash that, so extending the
engine cannot invalidate prior evidence.

## Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
