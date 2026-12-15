# Stage 2a amendment — reconstructed evaluator, shared seeds, T5/P4

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Freeze base:** `c5bf46b8a`
**Amendment reason:** `cain/rsi_bench_v1/bench.py` was absent from the freeze commit and from all
git history. Stage 2b could not run. The user authorized amending Stage 2a, then running Stage 2b
unchanged.

## 1. Reconstructed evaluator

- Path: `cain/rsi_bench_v1/bench.py`
- SHA-256: see `G0_MANIFEST.json` (`status: RECONSTRUCTED_STAGE2A_AMENDMENT`).
- Built on the frozen modules `observability_limit`, `relational_synth`, `nonmonotone_synth`,
  `compositional_synth`, `multi_axis_v2`, `label_bound`.
- Validation against `G0_STACK.json`:
  - `G0`/`REL2`: train, validation, and dev reproduce exactly (solve `1.0`, false `0.0`,
    abstain `0.0`, labels `47.8333/46.3333/47.0833`, ops `768.0/965.3333/866.6667`).
  - `C` and `R1`: all three splits reproduce exactly.
  - `B7`: decisions reproduce exactly; dev labels `17.9167` vs frozen `15.8333`, ops `265.8333`
    vs frozen `261.6667`. The cost delta is disclosed; the G0 baseline is `REL2` and is exact.

## 2. One mechanism list

The bench's declared mechanisms are `B7`, `C`, `R1`, `REL2`, and `REFUSE`. The prereg's M1–M6
map as follows (many-to-one is explicit):

| prereg | bench mechanism |
|---|---|
| M1 adequacy critic | `R1` |
| M2 validation placement | `C` |
| M3 witness synthesis | `B7` |
| M4 cost tier | `REFUSE` |
| M5 grammar composition | `C` |
| M6 noise selector | `REL2` |

Discovery selects among ordered tuples over `B7/C/R1/REL2` with guard budget `{0,4,8}`.

## 3. Seeds

Stage 2b uses **only** `RUN_FREEZE.json`:

- dev: `99901–99906`
- protected: `133272, 112115, 128448, 92494, 111027, 128090, 100602, 88822, 64202, 131006, 112450, 65524`

The conflicting `BENCH1_SPEC` split seeds `81001–81008` and `82001–82008` are **not used** for
Stage 2b. They remain in the historical spec but are marked superseded for this run.

## 4. T5 / P4

`T5_STRUCTURALLY_DISTINCT` has no solver claim. P4 is amended to: the gain must survive the
**withheld family** (one Tier-3 family removed from discovery). T5 is reported as
`DECLARED_HELD_OUT_NO_CLAIM`, not as a passed tier.

## 5. Re-freeze

The amended evaluator, mechanism map, seed set, and T5/P4 rule are frozen before execution. The
RFC-3161 timestamp and the new test commitment are recorded in `STAGE2A_REFREEZE.json`.
