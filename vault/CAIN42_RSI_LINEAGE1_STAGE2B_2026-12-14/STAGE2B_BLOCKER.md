# RSI-LINEAGE-1 · Stage 2b — execution blocker

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Freeze commit:** `c5bf46b8a` — "Stage 2a: freeze RSI-LINEAGE-1 dev/protected seeds and per-generation compute ceiling (no run)"
**Stage 2b status:** **BLOCKED — frozen bench module missing**
**Results claimed:** none. No generation, raw rows, statistics, or seal exists for Stage 2b.

---

## What is frozen and present

`CAIN42_RSI_BENCH1_2026-12-14/` at `c5bf46b8a` contains:

- `RSI_LINEAGE1_PREREGISTRATION.json` — mechanisms M1–M6, arms, endpoints P1–P5, decision rule.
- `RUN_FREEZE.json` — dev seeds `99901–99906`; 12 protected seeds; 2 lineages; G0/G1/G2; 100M
  charged-op ceiling per generation.
- `BENCH1_SPEC.json` — tiers, family-disjoint splits, 192 candidate policies, compute ceilings.
- `G0_STACK.json` / `G0_MANIFEST.json` — frozen `REL2` baseline and module hashes.
- `BENCH_SPEC.md` — protocol.
- `freeze_bench1.py` — the freeze script.

## What is missing

`freeze_bench1.py` imports:

```python
from cain.rsi_bench_v1 import bench as B
```

`cain/rsi_bench_v1/bench.py` is **not present** in `c5bf46b8a`, in `HEAD`, or anywhere in git
history.

Evidence:

```text
$ git log --all --oneline -- cain/rsi_bench_v1/bench.py
(no output)

$ git rev-list --all --objects | grep rsi_bench_v1
(no match)

$ find /root -path '*rsi_bench_v1*'
(no match)
```

The frozen spec records the expected hash of the missing module:

```
cain/rsi_bench_v1/bench.py
sha256 0982ada0b95813fdf791c4e16f29b88eea054ed69b70b1c7604e546131197b8d
```

It also records the frozen spec hash `65099bc0b441050667c3a0cb6dca03474cd0c3e8cb165c19ef33d8b5387d71c4`
and the bench-code hash `4f3c3e55a1ca8dc0904a821a5564110c3429f15733e49e25c53fd096130e97f2`.

## Why Stage 2b cannot start now

The protocol forbids changes. Reconstructing `cain/rsi_bench_v1/bench.py` after the freeze —
even with the same intent — would be a **post-hoc reimplementation**, not the frozen code. Any
run produced from it would not be the preregistered Stage 2b and could not be reported as such.

`G0_STACK.json` contains baseline numbers (dev solve `1.0`, ops `866.67`) but not the task
builder or policy evaluator that produced them. Without the module, the frozen numbers cannot be
replayed.

## Exact next step

1. Recover `cain/rsi_bench_v1/bench.py` (and the synth modules it imports) from the authoring
   session or worktree.
2. Verify its SHA-256 equals `0982ada0b95813fdf791c4e16f29b88eea054ed69b70b1c7604e546131197b8d`.
3. Commit it at or after `c5bf46b8a` without changing the frozen protocol.
4. Implement and freeze the Stage 2b runner and independent verifier.
5. Execute 2 lineages × G0–G2 within `100,000,000` charged ops per generation.
6. Replay every row, seal, and publish — including a negative.

Until steps 1–2 are done, Stage 2b is **BLOCKED**, not failed and not passed.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
