# RSI-SO-3R-H — V8 third-order protocol (PROTOCOL ONLY: NOT YET FROZEN OR EXECUTED)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

This document is a **preregistration protocol**, not a result. It is written before execution
and must be frozen (SHA-256 + RFC-3161) immediately before the confirmatory seeds are drawn.
No number in this file is a finding.

## 1. Why this experiment

RSI-SO-3 tested a meta-meta-improver (`Q1`) against a frozen meta (`Q0`) on a family already at
~94 % solve. The observed end-to-end effect was **+0.0104** against a preregistered SESOI of
**0.03**; the correct paired-t p is 0.048 (Holm 0.096) and the 95 % CI includes 0
(`CAIN42_RSI_SO3R_AUDIT_2026-12-13/SO3_AUDIT.md`). A larger n cannot make a sub-SESOI effect
cross the SESOI. The only informative next test is one with **headroom**: a protected family
whose baseline solve is far from ceiling, so a 0.03 third-order effect can actually appear.

## 2. Hypotheses

- **H1 (primary, third-order capability).** On the protected headroom family, the mean
  per-seed paired difference `Q1 − Q0` in final end-to-end solve rate is **≥ 0.03**, with the
  95 % CI lower bound > 0, Holm-adjusted one-sided p < 0.05, `ops(Q1)/ops(Q0) ≤ 1.10`, and
  0 OOD false positives.
- **H2 (mechanism, secondary).** `Q1` improves the *quality of the meta-improver* independent
  of the object library: higher final policy version and higher cold-start policy transfer
  than `Q0`. Reported, but it **cannot rescue H1**.
- **H3 (compute honesty).** All selection, meta-validation, and probe operations are charged
  to `full_ops`; no phase is exempt.

## 3. Design

- **Family.** A new protected family of deep compositional tasks with calibration target
  baseline solve in **[0.40, 0.70]** for `Q0`. Construction and calibration seeds are disjoint
  from the confirmatory seeds. The family must not be the SO-3 family and must not reuse its
  task instances.
- **Partitions.** P1 curriculum; P2 meta-validation (used only by `Q1`/meta arms); P3 protected
  confirmatory (never visible to any selector or meta-selector). P3 is scored once.
- **Arms.** `Q1` (meta-meta), `Q0` (frozen meta), `P0` (first-order), `NONREC` (compute-matched
  non-recursive), `RANDOM_MM` (random meta-meta changes), `HUMAN_META` (strong static).
- **Seeds.** Fresh drand public beacon draw **after** the freeze; 48 seeds (4 blocks of 12).
  No seed is reused from SO-2/SO-3 or from any pilot.
- **Compute.** Full-ledger ops (candidate evaluations + meta-probes + selection + validation +
  transfer). Budget cap per seed recorded in the freeze. Checkpoint after each seed.

## 4. Power analysis (before execution)

From SO-3 the per-seed paired sd was 0.0235 on a near-ceiling family. A headroom family is
expected to have **larger** variance; the protocol assumes sd = 0.05 (conservative) and
δ = 0.03, one-sided α = 0.05, power 0.80:

`n ≈ ((z₀.₉₅ + z₀.₈₀) · sd / δ)² = ((1.645 + 0.842) · 0.05 / 0.03)² ≈ 17.2`

With Holm across 5 contrasts and a 25 % inflation for non-normality, the minimum is **n = 24**;
the protocol uses **n = 48** to preserve ≥80 % power if the realized sd is 0.08 and to estimate
the variance for future cycles. If the pilot sd exceeds 0.09, execution stops before freezing
and the protocol is revised **before** any confirmatory seed is drawn.

## 5. Statistics and decision rule

- Paired Student-t, df = n−1, one-sided, on per-seed `Q1 − Q0` final solve rate.
- 95 % t-CI; Holm–Bonferroni across the five preregistered contrasts.
- **SUPPORTED** iff H1 is satisfied in full.
- **NOT_SUPPORTED** otherwise. There is **no** "PARTIALLY_SUPPORTED" escape for the primary.
  Secondary process results are reported separately and cannot change the primary verdict.
- No interim analysis; one look at the end. No seed exclusion after seeing outcomes.

## 6. Falsification and what closes the gate

If H1 fails, Gate I (third-order improvement) is recorded **FAIL** and the third-order claim is
closed for this substrate. The negative is published with its CI and the exact headroom
estimate, so a future architecture must beat this bound rather than relabel it.

## 7. What this experiment is not

- Not an external replication: same team, new seeds and a new family.
- Not a claim of AGI, general intelligence, or open-ended invention.
- Not a claim that `Q1` improves arbitrary source code; the mechanism space is bounded.

## 8. Freeze checklist (to be completed at execution time)

1. Write the family builder and its calibration log; hash both.
2. Draw the drand round; record it.
3. Write the final prereg JSON with seeds, arms, endpoints, SESOI, n, ops cap.
4. RFC-3161 stamp the prereg; record the token and SHA-256.
5. Only then run the 48 confirmatory seeds.
6. Publish results + raw rows + offline verifier + Merkle manifest, whatever the outcome.
