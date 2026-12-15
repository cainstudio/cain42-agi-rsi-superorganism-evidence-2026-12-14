# RSI-HO-15c — FP-PARITY + "BEAT THE PAIR" — REPORT

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Run verdict:** **`META_DISCOVERY_BEATS_PAIR_WITH_FP_PARITY`**
**Robustness verdict:** **`NOT REPLICATED ACROSS SEED SETS`** (provisional)
**Prereg:** `dbdee57f…` · RFC-3161 verified · fresh seeds (offset 9.2M)

## 1. Result

| Arm | Held solve | FP | Beam | Two-stage |
|---|---:|---:|---:|---:|
| A_DISCOVER | **0.7812** | 2 | 1.00 | 1.00 |
| B_PAIR | 0.7083 | 2 | 1.00 | 1.00 |
| B_BEAM | 0.0000 | 0 | 1.00 | 0.00 |
| B_TWOSTAGE | 0.2465 | 1 | 0.00 | 1.00 |
| C_ABLATED | 0.0000 | 0 | 0.00 | 0.00 |
| CM | 0.4653 | 2 | 0.00 | 0.00 |

| Test | Value | Pass |
|---|---|---:|
| H1 A/B_PAIR ≥ 0.70 | 1.103 | **YES** |
| H2 A − C ≥ +0.15 | +0.7813 | **YES** |
| H3 both levers ≥ 70% | 100%/100% | **YES** |
| H5 A − B_PAIR ≥ +0.03 | **+0.0729** (CI +0.0038…+0.1420, p=0.0145) | **YES** |
| FP parity A ≤ min(B_PAIR, CM) | 2 ≤ 2 | **YES** |

Per the frozen rule, this run supports `META_DISCOVERY_BEATS_PAIR_WITH_FP_PARITY`.

## 2. Why it is still provisional

The same comparison on the **previous fresh-seed run (HO-15b)** gave:

| Run | A_DISCOVER | B_PAIR | Difference |
|---|---:|---:|---:|
| HO-15b (seed set B) | 0.7569 | 0.7604 | **−0.0035** |
| HO-15c (seed set C) | 0.7812 | 0.7083 | **+0.0729** |

The advantage is **seed-dependent**: one fresh set shows no advantage, the next
shows +0.073 with a CI low of +0.004. A single nominal pass is not a stable
capability. Pooled evidence is **mixed**.

## 3. Other honest caveats

- 24 seeds, 12 held-out pairs; small n.
- All non-trivial arms have FPs (2/24 for A, B_PAIR, CM); the FP is
  **engine-level**, not discovery-specific.
- Constructed compositional pairs; internal evaluation; no external replication.
- This is first-order composition discovery, not RSI.

## 4. Conclusion

- **This run:** beats the fixed pair under FP parity.
- **Across seed sets:** **not replicated**.
- Therefore the result is **provisional**, not a promoted capability.

## 5. Exact next experiment

**Pooled multi-beacon replication.**
- 3 fresh drand beacons × 24 seeds = 72 seeds; same arms and endpoints.
- Primary: pooled `A − B_PAIR ≥ +0.03` with CI low > 0 and a by-beacon
  heterogeneity check (no single beacon driving the effect).
- FP parity per beacon.
- Independent verifier; versioned engine hash.

Falsifier: pooled CI includes 0, or the effect is explained by one beacon.

## 6. Standing status

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
External replications: **0**.
