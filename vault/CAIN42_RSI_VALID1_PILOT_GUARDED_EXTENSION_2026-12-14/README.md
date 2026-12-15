# UNSEALED PILOT — guarded extension from a falsification record (2026-12-14)

**This is not a confirmatory result and must not be cited as evidence.**
Dev seeds only (99601–99603, previously used elsewhere), n = 96, one host.

## Question

RSI-VALID-1's gate learns that the base class is wrong and then abstains (100 % on Family B).
Can the directed residual — a labelled input the class cannot explain — be converted into a
class extension instead?

## Grammar (declared, deliberately small)

`g(x) = base(x) if max|x| <= theta else const`, with
`base ∈ {id:sum, id:max, id:last, id:abs_max}`, `theta ∈ 0..64`, `const ∈ {0, 1, -1}`.
Selection among programs consistent with the visible data plus the falsifying example:
minimal `theta`, then simplest base.

## Numbers (raw in `PILOT_RESULTS.json`)

| quantity | value |
|---|---:|
| tasks | 96 |
| gate produced a falsifying example | 85 |
| BASE abstained before any falsification | 11 |
| solve, all tasks | 0.8854 |
| **solve, conditional on a falsifying example** | **85 / 85 = 1.000** |
| false commits, all tasks | **0.000** |
| RSI-VALID-1 GATE_EXT on the same family | solve 0.000, abstain 1.000 |

Mean number of grammars consistent with visible + the falsifying example: 53.1. The minimal-
threshold bias is what selects the correct one; exhaustive consistency alone is ambiguous.

## What this does and does not show

- It shows the falsification record is *usable*: on this family, the minimal guarded extension
  solves every task on which the gate fired, with no wrong commits.
- It does **not** show a general capability gain. The grammar was chosen for this family's axis
  (`max|x|`), the sample is 96 dev tasks, and the 11 tasks where the base space was already
  empty are not addressed by the falsification-triggered path.
- The honest comparison for the next study is not "gate vs no gate" alone but
  gate-triggered extension vs always-extend vs blind enumeration, compute-matched, with a
  withheld-falsifying-example negative control, on fresh seeds.

## Relation to the concurrent RSI-ADEQ-1 cycle

`EXT_ALWAYS` (fit `R = BASE+INV` from the start) is cheaper on the in-`R` coverage family
(post-hoc on VALID-1 seeds: 523 vs 735 ops) but **fails on this family**: 87.7 % false commits,
0 solve, because `sum if max|x| <= M else 0` is outside `R`. The guarded extension is the tier
that handles structure outside the declared rich class. See
`../CAIN42_RSI_VALID1_FALSIFICATION_GATE_2026-12-14/ADDENDUM_CONCURRENT_ADEQ1.md`.

## Next preregistration (not yet run)

A cost-aware tiered controller: `fit R → extremal gate → guarded-extension synthesis → abstain`.
Trigger the extension on **either** (a) gate falsification or (b) an empty version space; use all
accumulated labels. Primary endpoint: mixed-tier protected family, solve ≥ 0.90 at
false-commit ≤ 0.01, beating the best fixed policy (`RICH`, `GATE_EXT`, `EXTRA_LABELS`) on
held-out families at a preregistered cost/safety objective. Controls: blind enumeration,
`RICH`, withheld falsifying example, and the hidden-only coincident boundary. See
`../EVOLUTION_VALID1_COORDINATION.md`.
