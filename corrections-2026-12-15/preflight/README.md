# Preflight gate

Run this on development data **before** freezing a preregistration. It blocks a study whose endpoints cannot answer its question. The statistics are standard; only the packaging is ours.

| Gate | Blocks when |
|---|---|
| G1 Responsive | The endpoint cannot move by the smallest effect of interest |
| G2 Headroom | The control is already too close to the maximum |
| G3 Arms differ | Treatment and control run the same procedure |
| G4 Fair start | One arm starts ahead |
| G5 Reachable p | The sample is too small for any result to be significant |
| G6 Power | The planned sample is too small for the effect |
| G7 Strong baseline | Warns only: the strongest rival method was not declared |

**Retrospective test.** It blocks 6 of 8 endpoints from LINEAGE-1b, 2 and 3 ([details](RETROSPECTIVE_LINEAGE123.json)). Those faults were [already known](https://github.com/cainstudio/cain42-rsi-post-lineage3-forensics-2026-12-15), so this shows that the gate catches them, not that it finds new ones. The gates were written after seeing those faults.

```bash
python3 test_preflight.py
```
