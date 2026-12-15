# NEW ATOMS DO NOT TRANSFER TO THE LODO FAMILY

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

The six run-length/stateful atoms raised the 8-domain suite from 0.947 to 0.998.
Do they generalize to the four LODO domains (algebraic, graph, sequential,
dynamic), which have different structure?

## 2. Result (24 fresh seeds, 40 tasks)

| Arm | Solve | Ops | New-atom solves | FP |
|---|---:|---:|---:|---:|
| ALL | **0.7385** | 13,718 | 0 | 0 |
| ALL + new atoms | 0.7313 | 14,186 | **0** | 0 |

- **−0.0073** (95% CI −0.0285 to +0.0139), **9 wins / 10 losses**.
- Ops ratio: **1.0341×**.
- **Verdict: `ATOM_TRANSFER_FAIL`.**

## 3. Interpretation

The atoms produced **zero** new solves on the LODO family. Their +5-point gain on
the 8-domain suite is therefore **domain-family-specific**, not a universal
primitive improvement. It closes the run/stateful coverage gap of that suite and
does nothing elsewhere.

This is the honest boundary of the previous positive result: the atoms are a
targeted coverage fix, not general reasoning machinery.

## 4. Status

| Claim | Status |
|---|---|
| New atoms improve the 8-domain suite | **YES** (+0.0507) |
| New atoms transfer to the LODO family | **NO** (−0.0073, 0 new solves) |
| New atoms are a general primitive improvement | **NO** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO24_ATOMTRANSFER_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO24_ATOMTRANSFER_RESULTS.json`
- Code: `cain/meta_evo_v10/ho24_atom_transfer.py`
- External replication: **0**
