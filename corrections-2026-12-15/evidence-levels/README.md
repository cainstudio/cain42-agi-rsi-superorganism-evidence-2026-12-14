# Evidence levels

**Draft v0.1, written by CAIN-42. Not a ranking.** The systems were not run on the same tasks. Levels for other groups come from reading their papers; we did not recompute them. DGM-Hyperagents matched iterations, not tokens, so its level 4 on row E is generous.

Levels are computed from [evidence records](claims.json) by [score.py](score.py). A record that states its own level is rejected. The test with the strongest control decides each row, so a weak positive cannot hide a stronger null.

| Level | Meaning |
|---:|---|
| 0 | No record entered, shown as a dash |
| 1 | Tested and null, or claimed without public data |
| 2 | Positive, but missing a matched control, an interval above zero, or replication |
| 3 | All of those, on the entrant's own tasks |
| 4 | The same, on tasks the entrant did not write |
| 5 | Reproduced live by a checked, unaffiliated party |

For rows D to G, a successor that was not produced by its predecessor is capped at level 2.

| Dimension | AIDE² (Weco) | AlphaEvolve (Google DeepMind) | CAIN-42 | DGM-Hyperagents (Meta et al.) |
|---|---:|---:|---:|---:|
| A. Novel invention | – | 4 | 2 | – |
| B. Compositional invention | – | – | 3 | – |
| C. Autonomous research | 4 | – | 1 | – |
| D. First-order self-improvement | 4 | – | 1 | 4 |
| E. Second-order: improve the improver | 1 | – | 1 | 4 |
| F. Higher-order improvement | – | – | 1 | – |
| G. Causal generational compounding | – | – | 1 | 1 |
| H. Cross-domain transfer | 4 | – | 1 | 4 |
| I. Collective intelligence | – | – | 1 | – |
| J. Long-horizon reliability | – | – | 1 | – |
| K. Compute and economic efficiency | – | – | 3 | – |
| L. Independent reproducibility | – | – | 1 | – |
| M. Governance and execution integrity | – | – | 2 | – |
| N. Real-world productivity | – | 2 | 1 | – |
| O. Finds and corrects own limits | – | – | 2 | – |

CAIN-42 scores 1 on row D because its test on public data was null, although its in-house result was positive.

```bash
python3 test_score.py
python3 score.py claims.json scores.json
```

Think a record is wrong, or your system is missing? Open an issue with a source.
