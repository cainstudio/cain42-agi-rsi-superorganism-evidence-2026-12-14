# RSI-AST-1 Standalone External Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External replications recorded so far:** `0`

This directory is a completely self-contained, zero-dependency Python 3.10+ reproduction package for **RSI-AST-1** (`RSI-AST-1-ALGORITHMIC-LGG-SCHEMA-RECURSION`). It imports **only** the Python standard library and requires **no CAIN repository code, no GPU, and no API keys**.

## Files

- `ast1_engine_standalone.py` — exact byte-for-byte copy of `cain/meta_evo_v10/ast1_algorithmic_lgg.py` (pure stdlib).
- `reproduce_ast1.py` — self-contained runner testing all 6 protected families (`F1`–`F6`), including an inline re-implementation of the 8 `HO-11` fifth-family constraint/scheduling functions.

## Quick Verification (~15–60s on any CPU)

```bash
# 1. Fast fresh-seed replication check (4 brand-new seeds, ~20s):
python3 reproduce_ast1.py --fresh-seeds 4

# 2. Full frozen-seed reproduction (exact 12 drand seeds, ~60s):
python3 reproduce_ast1.py --frozen

# 3. Independently verify the sealed study bundle (from parent directory, 0 CAIN imports):
cd ..
python3 verify_ast1_offline.py --tamper-test
```

## Invitation for Unaffiliated External Replication

Independent researchers are invited to run `reproduce_ast1.py --fresh-seeds 12` and `verify_ast1_offline.py --tamper-test` on their own hardware, inspect `ast1_engine_standalone.py` for any hidden priors or leakage, and publish pass/fail results independently. Only genuinely completed unaffiliated runs will be counted as external replications.
