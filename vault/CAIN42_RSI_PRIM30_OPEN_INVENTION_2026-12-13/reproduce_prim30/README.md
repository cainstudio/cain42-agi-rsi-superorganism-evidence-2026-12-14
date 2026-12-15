# RSI-PRIM-30 — Zero-CAIN-Import Reproduction Kit

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
**External replications recorded so far:** `0`

This directory is self-contained. It requires **Python 3.10+ standard library only** — zero
`pip install`, zero network calls, zero CAIN repository imports. It re-implements the base
features, expression/program semantics, task generators, bounded-residual quotient, relation
miner, operator composition, primitive selection, efficiency controls and statistics.

## 1. Exact reproduction of the frozen confirmatory numbers (~55 s)

```bash
cd reproduce_prim30
python3 -I reproduce_prim30.py --frozen
```

Expected values for the 12 frozen confirmatory seeds (`770001..770012`):

- **Gate A.** `BRQ` solves `1.000` on dense-constant, dense-linear and sparse-corruption
  families; exact quotient solves `0.000`; the permissive threshold makes `48` false accepts;
  `BRQ` accepts `0` on the dense unmodelled residual. Unseen parameterizations are `1.000`.
- **Gate B.** Relation miner `1.000` on all 8 novel families; two-template, exact quotient and
  brute force `0.000` on those families; 7 `NEW_SCHEMA_FAMILY` + 1 `NEW_TERM`.
- **Gate E.** Recursive library `1.000` on depth-4, depth-5, mixed `AFF∘SQ` and stateful
  `AFF(prefix_max_sum)`; depth-limited and nonrecursive controls `0.000`.
- **Gate F.** System-selected primitive `1.000` on all 7 gap tasks; catalog exact/brute/3×
  search `0.000`.
- **Gate G.** Matching-lineage transfer `1.000` with `207–217` ops vs `781–784` for
  same-compute rediscovery (`3.6–3.8×`).
- **Gate H.** `BRQ` uses `~0.53×` the ops of a naive all-pairs residual scan at equal solve.
- **Gate I.** `4/4` string families solved by exact-then-BRQ, including additive and residual.

The kit prints the full per-family JSON. Small differences beyond the third decimal are
floating-point/rounding only.

## 2. Fresh-seed stress test

```bash
python3 -I reproduce_prim30.py --fresh-seed 20261214
```

A fresh seed is a robustness test on the same code. It is **not** an unaffiliated replication
and it is **not** a new confirmatory study.

## 3. What this kit does not include

The online regime stream (Gates C/D) needs the `prim30_regime` module and is not bundled here.
Its raw per-task × per-strategy outcome matrix is `../PRIM30_REGIME_OUTCOMES.json`; the
zero-CAIN-import verifier `../verify_prim30_offline.py` regenerates the stream tasks and
recomputes the controller metrics.

## 4. If you are an unaffiliated researcher

Run the frozen command on your own machine and report the output, positive or negative. Internal
FIRME AI CORPORATION runs, same-organization machine execution and fresh-seed runs are never
counted as external replication. External replications remain zero until an unaffiliated party
actually completes the work.
