# NEW PRIMITIVE CLASS — RUN-LENGTH AND STATEFUL ATOMS CLOSE THE COVERAGE GAP

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Predeclared atoms

Motivated only by public domain descriptions (automata/pattern, information/coding,
dynamic/stateful), six new list->list atoms were declared **before** the run:

`rle_lengths`, `rle_values`, `ewma_3`, `ewma_5`, `cusum_pos`, `cusum_neg`

They are composed with the frozen reducers under the same train/val/adv/test and
hidden validation protocol. No `cain/meta_evo_v4/` file was modified.

## 2. Primary result (16 fresh seeds, 64 tasks)

| Arm | Solve | Ops | FP | New-atom solves |
|---|---:|---:|---:|---:|
| ALL (10 levers) | 0.9424 | 11,846 | 0 | 0 |
| **ALL + new atoms** | **0.9980** | 11,955 | 0 | 57 |

- **+0.0557** (95% CI +0.0482 to +0.0631), **16/16 wins**
- Ops ratio: **1.0092×**
- Zero false positives
- **`NEW_ATOMS_SUPPORTED`**

## 3. Replication (24 disjoint seeds)

| Arm | Solve | Ops | FP | New-atom solves |
|---|---:|---:|---:|---:|
| ALL | 0.9512 | 11,526 | 0 | 0 |
| **ALL + new atoms** | **0.9987** | 11,615 | 0 | 73 |

- **+0.0475** (95% CI +0.0410 to +0.0540), **24/24 wins**
- Ops ratio: **1.0077×**, 0 FP
- **`NEW_ATOMS_SUPPORTED`**

**Pooled 40 seeds: 0.947 → 0.998, +0.0507 at ~1.008× ops, 40/40 wins, 0 FP.**

## 4. Interpretation

The residual coverage gap identified in HO-17 was exactly run-length and stateful
structure. A small, predeclared, general atom class closes nearly all of it at
~1% extra cost. This is the first genuine capability gain in several cycles, and
it validates the "new atoms" direction over deeper recomposition.

## 5. Honest boundaries

- The atoms are **hand-specified and predeclared**, not discovered: a
  first-order capability result, not RSI.
- The 8-domain suite is now ~99.9% solved, so it is **saturated** for this
  architecture. Further capability claims require harder or new task families.
- Zero false positives across 2,560 task-instances; no hidden task IDs were used
  to design the atoms.
- External replication remains **0**.

## 6. Evidence

- `RSI_HO22_NEWATOMS_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO22_NEWATOMS_RESULTS.json`
- `RSI_HO22_NEWATOMS_REPLICATION_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO22_NEWATOMS_REPLICATION_RESULTS.json`
- `verify_ho22_newatoms.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/new_atoms.py`, `ho22_new_atoms_eval.py`
- External replication: **0**
