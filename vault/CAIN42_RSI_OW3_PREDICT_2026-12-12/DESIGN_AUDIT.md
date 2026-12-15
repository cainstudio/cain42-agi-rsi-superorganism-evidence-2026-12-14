# OW-3 design audit — identification depth is not a controllable axis here

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Class:** pre-data design audit. No confirmatory data exist for OW-3.

## Why this audit exists

OW-2 reported a post-hoc association between identification depth `k` and
near-miss detection (ρ = +0.50, n = 8) and proposed the model
`P(false accept) ≈ (1−q)^k`. OW-3 was designed to test that model prospectively,
stratified by `k`. Before freezing the third preregistration I measured the
actual depth distribution of the catalog.

## Measurement

Development pools: seeds 7301–7308, 200 probes each. ACTIVE identification of
each of the 103 catalog atoms, cap 20, readout `sum(atom(x))`.

| singleton rate | count | identification depth `k` |
|---|---:|---|
| 1.00 | 70 | 1.00 – 2.50 |
| 0.00 | 33 | never (cap 20) |

There are **no parents with k between 2.5 and 20**. The distribution is
bimodal: either the atom is identified in one to two queries, or the readout
collapses it with another atom and it is never identified.

Repeating the measurement with the **full-list readout** (`atom(x)` itself)
gives all 103 atoms a singleton rate of 1.00 and `k` between 1.00 and 2.33.
The substrate is too small for a deep-but-identifiable stratum in either case.

## Consequence for OW-2's interpretation

The apparent `k` spread in OW-2 (1–2 vs 9–11) was not a spread of
identifiability difficulty. It was the difference between **identifiable** and
**unidentifiable** parents: the k ≈ 9–11 atoms were cases where the candidate
set never collapsed, so the procedure kept querying and eventually hit the
exception. The post-hoc `k` correlation is therefore confounded with
unidentifiability, and the analytic model cannot be tested by stratifying on a
continuous `k`.

## Design response

A depth-stratified confirmatory test is **infeasible on this substrate** and is
not run. OW-3 is revised to a feasible prospective test: hold the identifiable
depth in its actual range (1–2.5) and vary the exception frequency `q` across
low, mid and high strata. This still tests whether the risk model predicts
held-out false-accept and whether a risk-calibrated validation budget meets a
target, but it does **not** test the depth term. Any depth claim remains
post-hoc and confounded.

## What would make the depth test possible

A substrate with a genuine difficulty gradient — for example thousands of
depth-3 atoms, or a readout that makes some parents require 5–15 queries
without making others unidentifiable. That is a new environment, not a
re-analysis of this one.
