# Corrections and additions, 15 December 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet). Neither covers the studies on this page, which are internal studies**

Six additive items. No original evidence file, recorded result or status has changed. This was internal work by FIRME AI CORPORATION, not an independent review.

| # | Item | Where |
|---|---|---|
| 1 | Why 22 of 771 sealed-bundle checks did not pass | [CHECKS_ERRATUM.md](CHECKS_ERRATUM.md), [checks.json](checks.json) |
| 2 | EXTBENCH-RSI-1 H2 should be read as inconclusive | [below](#2-extbench-rsi-1-h2) |
| 3 | KSR-81R shows no second-order gain at equal compute | [below](#3-ksr-81r) |
| 4 | Missing HDA-1 timestamp files | [below](#4-hda-1-timestamp-files) |
| 5 | Evidence-level table and preflight gate | [evidence-levels](evidence-levels/README.md), [preflight](preflight/README.md) |
| 6 | One replication target to start with | [START_HERE.md](START_HERE.md) |
| Added later the same day | Ninth correction: recursive studies compared with every supplied option switched on | [all-options-on](all-options-on/README.md) |

## 2. EXTBENCH-RSI-1 H2

H2 compares the governed first-level arm with random search on public datasets. It was published as `SUPPORTED`.

- **The label followed its preregistered rule:** a mean difference above 0.005 and wins on at least 4 of 6 datasets. The result was +0.0062 and 4 of 6.
- **The rule did not test uncertainty.** Over the 18 paired runs, the 95% bootstrap interval is about −0.003 to 0.016, which includes zero.
- **Read it as inconclusive.** It does not establish an advantage over random search.

Raw rows: [`RAW_TRIALS.jsonl`](https://github.com/cainstudio/cain-42-rsi-lab/tree/main/experiments/extbench_rsi1). The sealed report is unchanged.

## 3. KSR-81R

The controls described as compute-matched or larger-budget (P7, P8) and the compounding contrast (P13) used arms that reset their library every generation. They are no-inheritance controls, so they do not show a gain at equal compute.

KSR-143R ran the missing control on 40 fresh seeds, with the library kept:

| Contrast | Compute | Difference | 95% interval |
|---|---:|---:|---|
| Recursive vs frozen improver | 1.001x | +0.0433 | +0.0208 to +0.0659 |
| Recursive vs frozen improver, larger budget | 1.162x | −0.0067 | −0.0325 to +0.0191 |

The first is below the study's 0.05 bar. Verdict: `NO_SECOND_ORDER_GAIN_AT_EQUAL_COMPUTE`. Transfer at equal compute was +0.0550 (+0.0211 to +0.0889), a secondary result.

The published engine, raw seeds and 14 recomputed contrasts are unchanged. Re-running them reproduces the numbers and the control problem. [Earlier disclosure](https://github.com/cainstudio/cain42-public-disclosure/blob/main/EXPERIMENTAL_FAILURES_AND_NULL_RESULTS.md). A short notice now points here from the pages that present KSR-81R.

## 4. HDA-1 timestamp files

[`cain42-hda1-stream-v2-rsi-evidence`](https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence) was published without its HDA-1 preregistration and RFC-3161 token, so its verifier reported 15 of 16. Both files have been added from [`cain-42-meta-evolution-2026-12-12`](https://github.com/cainstudio/cain-42-meta-evolution-2026-12-12/tree/main/artifacts_hda).

The timestamp check now passes (11 December 2026, 20:57:43 UTC). The verifier now reports **16 of 17, so it still fails overall**. The added file enables one more check, which needs eight frozen source files that are not in that package. Five have exact copies in [`cain-43-independent-reproduction`](https://github.com/cainstudio/cain-43-independent-reproduction). The other three (`core.py`, `mechanisms.py`, `confirm.py` under `cain/hda/`) were not found in the public repositories checked.
