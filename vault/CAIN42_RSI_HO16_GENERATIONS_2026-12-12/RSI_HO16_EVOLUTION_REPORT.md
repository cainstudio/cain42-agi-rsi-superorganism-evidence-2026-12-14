# CAIN-42 EVOLUTION REPORT — RSI-HO-16

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Experiment source commit:** `6cbf84bf2`
**Evidence package:** `CAIN42_RSI_HO16_GENERATIONS_2026-12-12/`
**Frozen verdict:** `GENERATIONAL_COMPOUNDING_SUPPORTED` · `POLICY_NOT_SUPERIOR`

---

## 1. The limitation targeted

HO-15 showed that a 10-op base DSL can construct depth-2 atoms that solve tasks
the base catalog cannot. The next question is whether construction **compounds
across generations**: can a successor built on those atoms construct a further
generation that covers tasks its predecessor cannot — without merely adding
more atoms or more search?

## 2. What was built

- `generational_atoms.py`: builds Gen-2 as depth-2 compositions of Gen-1 atoms,
  deduped by behavior, and filters to **strictly new** behaviors.
- The successor catalog is **smaller** than its predecessor: 32 Gen-2 atoms vs
  71 Gen-1 atoms.
- Tasks are calibrated so that **no Gen-1 atom × reducer fits the visible
  splits**; hidden evaluation is never consulted.
- `phase_rsi_ho16.py`: preregistered study, 16 dev + 16 held seeds, budgets
  800/400, arms BASE / GEN1 / GEN2 / GEN2_RANDOM.
- `verify_ho16.py`: standalone recomputation of every mean, contrast, gate,
  catalog-size ordering, and the false-positive total; 2/2 tamper mutations
  detected.

## 3. Raw results

### 3.1 800 ops

| arm | dev | held | dev ops/task |
|---|---:|---:|---:|
| BASE (10 atoms) | 0.0000 | 0.0000 | 958 |
| GEN1 (71 atoms) | **0.0000** | **0.0000** | 6374 |
| **GEN2 (32 atoms, deeper)** | **1.0000** | **1.0000** | 1693 |
| GEN2_RANDOM | 0.9922 | 1.0000 | 1760 |

| contrast | mean | 95% CI | W/T/L |
|---|---:|---|---|
| GEN2 − GEN1 (dev) | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |
| GEN2 − GEN1 (held) | **+1.0000** | [1.0000, 1.0000] | 16/0/0 |
| GEN2 − GEN1 (400 ops) | **+0.9688** | [0.9390, 0.9985] | 16/0/0 |
| GEN2 − random | +0.0078 | [−0.0088, 0.0245] | 1/15/0 |

### 3.2 400 ops

| arm | dev | dev ops/task |
|---|---:|---:|
| BASE | 0.0000 | 958 |
| GEN1 | 0.0000 | 3200 |
| GEN2 | 0.9688 | 1677 |
| GEN2_RANDOM | 0.9375 | 1589 |

## 4. Gates

| gate | outcome |
|---|---|
| H1 GEN1 floor ≤0.05 | PASS (0.0000) |
| H2 compounding ≥0.60 and ≥GEN1+0.40 | PASS (1.0000; +1.0000) |
| H3 held ≥0.50 and ≥GEN1+0.30 | PASS (1.0000; +1.0000) |
| H4 low budget ≥0.20 and ≥GEN1+0.10 | PASS (0.9688; +0.9688) |
| H5 GEN2 > random by ≥0.05 | FAIL (+0.0078) |

**Primary verdict: `GENERATIONAL_COMPOUNDING_SUPPORTED`.** **`POLICY_NOT_SUPERIOR`**.

## 5. Compute and false positives

- 192 runs; **459,370 actual ops**.
- 7 candidates were flagged by the independent evaluator on `hidden_eval` and
  rejected. Accepted false solutions: **0**.
- Gen-2 uses 1693 ops/task vs Gen-1's 6374 while solving 1.000 vs 0.000: the
  deeper, smaller catalog is also **cheaper**.

## 6. What genuinely improved

1. **Depth compounds**: a smaller (32-atom) deeper successor catalog covers
   tasks the larger (71-atom) shallower predecessor cannot fit, 16/16 paired
   wins, held-out and at 400 ops.
2. **Not space expansion**: the successor has fewer atoms than its predecessor,
   so the gain is representational depth, not catalog size.
3. **Lower compute**: Gen-2 reaches the target in less than a third of Gen-1's
   ops on these tasks.
4. **Honest policy null**: compute-matched random search over Gen-2 is
   statistically indistinguishable (+0.008, 15/16 ties). The search policy is
   not the lever.

## 7. What did not improve / remains unproven

- The **construction operator is fixed** (depth-2 composition). The successor
  covers more; it does not demonstrably *improve how it constructs*.
- Tasks are calibrated against Gen-1, so the coverage comparison is by
  construction. The scientific content is the smaller/deeper catalog and its
  lower ops.
- No recursive improvement of the improvement process, no selection advantage,
  no architecture promotion, no external replication or independent review.

## 8. Exact next research objective

**Improve the construction operator, not just its output.** Select which Gen-1
pairs to compose using dev-set evidence (e.g., pairs that jointly explain
residuals), and compare against a random composition operator at **equal Gen-2
catalog size** on held tasks. Controls: random operator, full closure, Gen-1.
Falsifier: guided composition does not beat random composition at equal size.
That would show the successor improves coverage but not the construction
process — the precise boundary between compounding and recursive
self-improvement.

## 9. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

The result is generational representation compounding on constructed
substrates, not evidence of general intelligence, open-ended invention, or
recursive self-improvement of the improvement process.
