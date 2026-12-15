# RSI-HO-15d — POOLED MULTI-BEACON REPLICATION — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`POOLED_META_DISCOVERY_NOT_SUPPORTED`**
**Prereg:** `904a788a…` · RFC-3161 verified · 3 beacons × 24 seeds = **72 seeds**

## 1. Result

| Arm | Held solve | By beacon | FP |
|---|---:|---|---:|
| A_DISCOVER | 0.7847 | 0.7917 / 0.7813 / 0.7813 | 8 |
| B_PAIR | 0.7500 | 0.7500 / 0.7569 / 0.7431 | 7 |
| B_BEAM | 0.0000 | 0 / 0 / 0 | 0 |
| B_TWOSTAGE | 0.2454 | 0.2500 / 0.2465 / 0.2396 | 0 |
| C_ABLATED | 0.0000 | 0 / 0 / 0 | 0 |
| CM | 0.4803 | 0.4896 / 0.5069 / 0.4444 | 4 |

**Primary (pooled A − B_PAIR):** **+0.0347**, 95% CI `[−0.0117, +0.0812]`,
one-sided p = 0.0715, wins/ties/losses 33/16/23.

| Gate | Result |
|---|---|
| pooled mean ≥ +0.03 | **pass** (+0.0347) |
| pooled CI low > 0 | **FAIL** (−0.0117) |
| all beacon effects > 0 | pass (0.0417 / 0.0243 / 0.0382) |
| all leave-one-out CI lows > 0 | **FAIL** (all three include 0) |
| FP parity A ≤ min(B_PAIR, CM) | **FAIL** (8 vs 7 / 4) |

Verdict: **`POOLED_META_DISCOVERY_NOT_SUPPORTED`**.

## 2. What this closes

The HO-15 line:

| Study | A vs B_PAIR | Outcome |
|---|---:|---|
| HO-15 | 0.875 vs 0.778 | supported per rule, 4 FPs |
| HO-15b (fresh seeds) | 0.7569 vs 0.7604 | no advantage |
| HO-15c (fresh seeds) | 0.7812 vs 0.7083 | nominal pass (+0.073) |
| **HO-15d (72 pooled seeds)** | **0.7847 vs 0.7500** | **+0.0347, CI includes 0 → not supported** |

The meta-loop **recovers** the composition pair (large vs ablation `0.0` and CM
`0.48`) but does **not reliably beat the fixed pair**. The "meta-discovers a
superior representation" claim is **closed as not supported**; the narrower
claim "the meta-loop can recover the composition pair from task evidence" is
supported against ablation/CM.

## 3. Honest caveats

- The pooled effect is small (+0.035) and the CI includes zero.
- All three beacon effects are positive but the leave-one-out intervals include
  zero; the effect is not robust to beacon composition.
- FP parity fails (A 8 vs B_PAIR 7 vs CM 4 pooled); the engine-level FP is not
  equal across arms.
- Constructed pairs, internal evaluation, no external replication, no RSI.

## 4. Exact next objective

The meta-discovery advantage is not supported. The supported result from this
line is **representation, not discovery policy** (HO-14: new depth-3 primitives
reach 1.0 held-out vs 0.0 frozen; at 300 ops structured loses to random).

Next: **primitive synthesis**, not another meta-loop variant.
1. Synthesize a reusable primitive family from failing tasks (pair-state,
   event-sweep, threshold accumulators, reset-run, min/max emits).
2. Verify under the frozen gate; no task ids; no per-task lookup.
3. Pass: ≥50% of the unsupported family at matched ops.
4. Preregister with fresh seeds and a versioned engine artifact.

Falsifier: the synthesized family is a lookup or cannot exceed 2/8.

## 5. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
