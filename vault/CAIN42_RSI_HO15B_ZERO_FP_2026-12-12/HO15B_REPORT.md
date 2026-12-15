# RSI-HO-15b — ZERO-FP REPLICATION OF META-DISCOVERY

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **`META_DISCOVERY_ZERO_FP_NOT_SUPPORTED`**
**Prereg:** `a4ea94ef…` · RFC-3161 verified · fresh seeds (offset 9.1M)

## 1. Result

| Arm | Held solve | FP | Beam | Two-stage | Meta ops |
|---|---:|---:|---:|---:|---:|
| A_DISCOVER | 0.7569 | **1** | 1.00 | 1.00 | 19,634 |
| B_PAIR | 0.7604 | **2** | 1.00 | 1.00 | 0 |
| B_BEAM | 0.0000 | 0 | 1.00 | 0.00 | 0 |
| B_TWOSTAGE | 0.2396 | 0 | 0.00 | 1.00 | 0 |
| C_ABLATED | 0.0000 | 0 | 0.00 | 0.00 | 9,995 |
| CM | 0.4861 | **2** | 0.00 | 0.00 | 0 |

Flags: H1 `0.995 ≥ 0.70` **true**; H2 `+0.7569 ≥ 0.15` **true**;
H3 `100%/100%` **true**; H4 `+0.271 ≥ 0.05` **true**.

**Zero-FP gate:** A's FP is `1`, so the preregistered `A FP == 0` condition fails.
Verdict: `META_DISCOVERY_ZERO_FP_NOT_SUPPORTED`.

## 2. The nuance that matters

- A's FP (`1`) is **lower** than both B_PAIR and CM (`2` each). The false positive
  is an **engine/evaluator property**, not a defect unique to the meta-loop.
- A **matches** the fixed pair (`0.995`) but does **not beat** it. The meta-loop
  recovers the known `{beam, two_stage}` composition; it does not discover a
  better one.
- Against the ablation and CM the effect is large and replicates
  (`+0.757` and `+0.271`), but those controls lack the composition pair.

## 3. Conclusion

- **Capability vs ablation/CM:** replicates.
- **Capability vs the fixed pair:** **no advantage** (0.995).
- **Zero-FP standard:** **not met** — by any non-trivial arm (B_PAIR/CM also have
  FPs). The strict gate was mis-specified relative to the engine's FP rate.

## 4. Exact next experiment

**HO-15c — FP-parity gate + "beat the pair" endpoint.**
1. Replace absolute zero-FP with **FP parity**: `A_FP ≤ min(B_PAIR_FP, CM_FP)`.
2. Add a primary endpoint `held(A) − held(B_PAIR) ≥ +0.03` (discovery must beat
   the known pair, not merely recover it).
3. Root-cause the engine FP (4/24 in HO-15, 1–2/24 here) and either fix it or
   report it as an engine-level rate with a confidence interval.
4. Fresh seeds, preregistered, independent verifier, versioned engine hash.

Falsifier: A still matches B_PAIR, or A's FP exceeds the baseline parity.

## 5. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
