# ADDENDUM — THE EQUIVALENCE CLASS IS REAL, NOT A SMALL-SAMPLE ARTIFACT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Class:** post-hoc discriminator (exploratory). The hypothesis was formed *after*
seeing the HO-10P power curve. It is labelled as such and not counted as a
preregistered confirmation.

## Why this test exists

The main report states that exact Top-1 identification stays at chance even at
1.13 M measured ops. A serious alternative explanation had to be ruled out:

> **H_UNDERPOWER** — the arms *are* distinguishable; the observed "tier" is a
> noise artifact. With more board draws the estimated tier would shrink toward 1.

If H_UNDERPOWER were true, the correct fix would be more compute, and the main
conclusion ("stop buying selector compute") would be wrong.

## Test

For a board of M draws sampled from the pool, compute the **local** tier size on
the board's *own* means at δ=0.03, as a function of M.

* H_UNDERPOWER predicts: local tier → 1 as M grows.
* H_TRUE_EQUIVALENCE predicts: local tier → the full-sample tier size, because
  small M *understates* the tier — the board maximum is inflated by the
  winner's curse, so fewer arms fall within 0.03 of it.

2,000 deterministic resamples per (pool, M); scores read from the already
published matrices; no new engine runs.

## Result

| Pool | M=4 | M=8 | M=16 | M=32 | M=64 | M=96 | full sample |
|---|---:|---:|---:|---:|---:|---:|---:|
| P_A (HO-8 pool) | 1.88 | 2.56 | 3.55 | 5.22 | 7.18 | **8.00** | 8 / 10 |
| P_B (fresh) | 1.74 | 2.35 | 3.28 | 4.88 | 6.59 | **7.00** | 7 / 10 |
| P_C (holdout) | 1.96 | 2.88 | 3.98 | 5.36 | 6.50 | **6.95** | 8 / 10 |

The local tier size **increases monotonically** with board size in all three
pools and converges to the full-sample tier. The board maximum falls from
~0.40 at M=4 to ~0.336 at M=96 (P_A), exactly the winner's-curse signature.

**Classification: `TRUE_EQUIVALENCE` for all three pools.** H_UNDERPOWER is
rejected.

## What this corrects

1. **"Exact Top-1 ≈ 1/n" is a consequence, not a tautology to hide.** It follows
   from a *real* n-member equivalence class, and the tier measurement is the
   substantive finding.
2. **More board compute makes the tie more visible, not less.** The earlier
   observation that P(exact Top-1) does not improve with M now has a mechanism:
   as M grows the board's maximum stops being inflated, and more arms are
   revealed as equivalent.
3. **The practical conclusion is unchanged and strengthened**: there is no
   affordable board size at which a unique winner exists at the programme's own
   SESOI (δ=0.03). The fix cannot be more evaluation; it must be a pool with
   genuinely separated capability.

## Caveat (important)

This analysis is defined *at* δ=0.03. It shows the architectures are equivalent
at that resolution; it does not show they are literally identical. If the
programme adopted a smaller SESOI (e.g. δ=0.01), the tier would shrink and
identifiability would partly return — at the cost of requiring capabilities that
differ by less than the measurement noise. That trade-off is a **policy choice
about SESOI**, not a property of the selector, and should be preregistered
before any future selection study.

## Reproduction

```
python3 cain/ho10_power/analysis_local_tier.py
```

Writes `RSI_HO10P_ADDENDUM_LOCAL_TIER.json` with per-M means, spreads, board
maxima, the full-sample tier, the classification rule, and the SHA-256 of the
analysis code.
