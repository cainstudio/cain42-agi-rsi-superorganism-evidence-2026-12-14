# RSI-RESID-4 — Depth-2 Basis Lifting: Partial Pilot

**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Pilot class:** development-only, no preregistration, no confirmatory claim
**Parent:** RSI-RESID-3 (`cc05d83d0`)
**Evidence:** `PILOT_RESULTS.json`
**External replications:** `0`

---

## 1. Why this pilot existed

RESID-3's H1 failed because the static noise-robust arm was already cheap on clean phases. The real gap was **solve-rate on Lineage B**: the promoted pool lacks the terms needed for BN7/BN10. The pilot asked whether **failure-triggered depth-2 basis lifting** — quotient factorization over all products of two declared terms (1,478 terms, up to 4 factors each) — closes that gap.

## 2. Result

Across 3 seeds and the 33 P4/P5 stream tasks:

| metric | value |
|---|---:|
| static misses | 9 |
| misses solved by depth-2 lifting | **3** |
| BN7 misses | 3/3 solved |
| BN10 misses | **0/6 solved** |
| P2 terms | 1,478 |
| P2 ops on BN7 | ~1,494 |
| P2 ops on BN10 | ~4,434 |

**Pilot verdict:** depth-2 lifting closes **all BN7 misses** but **none of the BN10 misses**. It is a partial mechanism, not a solution to the static ceiling.

## 3. Interpretation

- BN7 = `B1 * (max*sum_sq)^2`; the 3-factor `B1` and the 4-factor square are both products of two declared terms, so P2 finds them.
- BN10 = `B1 * (max*range)^2` is also 3+4 factors; P2 still fails, indicating that the simple anchor-divisibility search is not sufficient (anchor zeros, canonical dedup, or a factorization that requires a different split). The failure is **search/factorization**, not factor depth alone.
- Static misses are concentrated in two families, so the static ceiling is narrow but real.

## 4. Exact next objective — RSI-RESID-5

**Depth-adaptive lifting with multi-anchor factorization and a hard cost cap.**

1. **Multi-anchor quotient.** Try all nonzero anchors, not the first three; charge every anchor.
2. **P2 × P2 (depth-3) lifting.** Compose two P2 terms to reach 8 factors; test BN10.
3. **Factorization search.** When the anchor quotient is ambiguous, search alternate splits (B1 × square vs B1×max × max×range).
4. **Cost cap and cache.** Build P2 once per lineage; cap failed-candidate verification; charge all preprocessing.
5. **Held-out B families.** Confirm on new seeds and a new B-family parameterization; compare static, P2, P3, compute-matched brute force.

A new preregistration is required. The pilot must not be counted as defeating the static ceiling.

## 5. Evidence

- `PILOT_RESULTS.json`: 33 tasks, 9 static misses, 3 solved by P2, per-miss rows and ops.
- `cain/resid4/lift_pilot.py`: P2 construction and search.
- No preregistration, no Merkle seal, no gate table.

**Status remains:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
