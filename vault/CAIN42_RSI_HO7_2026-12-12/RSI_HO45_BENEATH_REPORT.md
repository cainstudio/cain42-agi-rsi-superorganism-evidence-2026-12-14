# FEATURE LAYER BENEATH COMPOSITION — +1.37 PT, BELOW THE 2 PT SESOI

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

- **ALL**: all 10 levers, engine budget 1000 (the tuned ceiling).
- **ALL_FEAT**: same engine; if unsolved, the generic sequence feature layer
  (HO-44) may use up to 200 extra ops.

8 fresh seeds, 64 tasks, 8-domain suite.

## 2. Result

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| ALL | 0.9316 | 11,690 | 0 |
| ALL_FEAT | **0.9453** | 11,722 | 0 |

- Δ = **+0.0137** (95% CI +0.0053 to +0.0220), **6 wins / 0 losses**.
- Ops ratio: **1.0028×**.
- **Verdict: `BENEATH_NOT_SUPPORTED`** — the effect is positive and statistically
  distinguishable, but below the preregistered **2-point SESOI**.

The threshold was not lowered.

## 3. Interpretation

The feature layer is **complementary but marginal**: it adds ~1.4 points at 0.3%
extra compute, with no losses. Composition already captures most of what the
features provide. Two domains remain weakest (automata, symbolic logic).

## 4. Status

| Claim | Status |
|---|---|
| Feature layer adds ≥2 points beneath composition | **NO (+1.37)** |
| Effect is positive | **YES** (CI > 0, 6/0) |
| Compute overhead acceptable | **YES (1.003×)** |
| External replication | **0** |

## 5. Evidence

- `RSI_HO45_BENEATH_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO45_BENEATH_RESULTS.json`
- `verify_ho45_beneath.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v10/ho45_beneath.py`
- External replication: **0**
