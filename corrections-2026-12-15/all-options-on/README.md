# Ninth correction: recursive studies compared with everything switched on

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet). Neither covers the studies on this page, which are internal studies**

RSI-SO-2 to RSI-HO-10 (V4 to V9) start from an engine whose hand-written improvements, called levers, are switched off. The recursive system then searches for which ones to switch on. Their reports do not compare against the obvious fixed alternative: switch all of them on and skip the recursion.

We ran that control on the same code, seeds and tasks. **The fixed engine scored higher in eight of nine studies and tied in one, and the recursive arms used 1.9 to 6.8 times more operations.**

| Study | Recursive arm | All on | Difference | 95% interval | Operations, recursive ÷ all on |
|---|---:|---:|---:|---|---:|
| RSI-SO-2 | 0.921 | 0.964 | −0.043 | −0.068 to −0.022 | 6.6 |
| RSI-SO-3 | 0.948 | 0.960 | −0.013 | −0.027 to −0.002 | 5.2 |
| V4, RSI-ELC-4 | 0.527 | 0.856 | −0.329 | −0.444 to −0.215 | 2.3 |
| V4, RSI-HO-4 | 0.626 | 0.854 | −0.228 | −0.324 to −0.137 | 2.8 |
| V5, RSI-HO-5 | 0.891 | 0.947 | −0.057 | −0.094 to −0.025 | 2.8 |
| V6, RSI-HO-7 | 0.877 | 0.891 | −0.015 | −0.037 to +0.002 | 1.9 |
| V7, RSI-HO-8 | 0.915 | 1.000 | −0.085 | −0.110 to −0.064 | 6.8 |
| V8, RSI-HO-9 | 0.823 | 0.993 | −0.170 | −0.227 to −0.115 | 4.2 |
| V9, RSI-HO-10 | 0.357 | 0.534 | −0.177 | −0.279 to −0.076 | 6.2 |

Scores are solve rates on each study's own final tasks. Intervals are paired bootstraps over seeds.

## How to read the original results

- **The recorded numbers stand.** The recursive arms did beat the weaker controls they were tested against.
- **The gains are partly rediscovery of the designers' configuration.** They are not evidence of invention, or of an improver that gets better at improving.
- **No status changes.** RSI was EXPERIMENTAL before this and still is.

## This was already in our own records

[RSI-HO-18 ALL-LEVER](../../vault/CAIN42_RSI_HO7_2026-12-12/RSI_HO18_ALLLEVER_REPORT.md) (12 December) found that the fixed engine dominates, and RSI-COMP-2 and RSI-COMP-3 agree. We did not carry that finding over to the main pages. This correction does, and extends it to each study's own seeds and tasks.

## Limits

- Exploratory and designed after the results were known. Not preregistered, and not corrected for nine comparisons.
- Internal work by FIRME AI CORPORATION, not an independent replication.
- The fixed engine benefits from its designers knowing which levers help. A search could still win where some levers hurt.
- RSI-SO-4, RSI-ELC-5 and RSI-HO-6 were not tested.

## Reproduce

```bash
./run.sh /path/to/new-empty-folder
```

It fetches nine public repositories at pinned commits, first checks that sampled published rows reproduce, then runs the control and compares the output with [`results/`](results/). It took about four minutes on two shared processor cores, using only git and the Python standard library (tested on Python 3.14).

One statistics module imports unpublished code, so the scripts replace it with a stub that fails if called. Rows for RSI-SO-2 contain two detail fields (`final_mech`, `final_policy`) that its published file omits; every published field matches.
