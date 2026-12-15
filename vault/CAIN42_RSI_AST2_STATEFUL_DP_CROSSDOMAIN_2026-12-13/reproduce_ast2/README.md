# RSI-AST-2 Standalone External Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External replications recorded so far:** `0`

Zero-dependency Python 3.10+ reproduction package for **RSI-AST-2** (`RSI-AST-2-STATEFUL-DP-LGG-CROSS-DOMAIN`). Uses ONLY the Python standard library; requires no CAIN repository code, no GPU, and no API keys.

## Commands

```bash
# 1. Fresh-seed independent check (3 brand-new seeds, ~30s):
python3 reproduce_ast2.py --fresh-seeds 3

# 2. Full frozen-seed reproduction (exact 12 drand seeds, ~120s):
python3 reproduce_ast2.py --frozen

# 3. Independently verify the sealed study bundle (from parent dir, 0 CAIN imports):
cd ..
python3 verify_ast2_offline.py --tamper-test
```

Note that the frozen confirmatory study recorded **`Verdict: NOT_SUPPORTED`** (`6/8` hypotheses passed; `H3` and `H5` failed two specific preregistered sub-clauses — both preserved honestly without post-hoc threshold edits). Unaffiliated researchers are invited to reproduce both the positive transfers (`H1, H2, H4, H6, H7, H8`) and the exact diagnosed failures (`H3, H5`).
