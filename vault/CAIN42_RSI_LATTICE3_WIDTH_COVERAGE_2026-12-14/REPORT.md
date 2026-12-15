# RSI-LATTICE-3 — declaration coverage does not scale: sparse probe sets cannot cover a wide band distribution

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LATTICE-3-WIDTH-COVERAGE` · **Prereg SHA-256:** `b2e36dedbe8c9d8d…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`NOT_SUPPORTED`** — H1 ✅ **H2 ❌ H3 ❌** H4 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 2,304 · Primitive applications: see results**

## 1. Why this study

LATTICE-2 found 14/16 interior gaps silent and repaired them with a blanket one-probe-per-gap
declaration. That blanket was tailored to the gap centers. The open question: does a **sparse
coverage-optimal declaration** generalize to a **band distribution** over position and width?

## 2. Design

- Bands sampled over axis (`len` 1–128, `mag` 1–1030) and width class `{1,3,8,20}`.
- 3,000 design bands (fixed declared RNG); greedy max-coverage declarations of `m=4,8,12`
  probes from a candidate set (all lengths 1–128, 30 log-spaced magnitudes), then the current
  audit lattice as a fallback.
- 12 fresh seeds × 8 bands/width = 384 test bands; arms `CURRENT`, `G4`, `G8`, `G12`, `ORACLE`,
  `NORMAL` in the cost-aware tier.
- Primary: coverage vs width/m; silent-gap false on cover-silent test bands.

## 3. Results

Design coverage (greedy):

| width | CURRENT | G4 | G8 | G12 |
|---|---:|---:|---:|---:|
| 1 | 0.037 | 0.024 | 0.048 | 0.073 |
| 3 | 0.132 | 0.049 | 0.109 | 0.170 |
| 8 | 0.337 | 0.167 | 0.308 | 0.420 |
| 20 | 0.547 | 0.327 | 0.471 | 0.473 |

Test (cover-silent bands): `G8` false **0.989** at width 1 (n=93) and **0.889** at width 20
(n=45). Overall `G8` solve: 0.031 / 0.219 / 0.323 / 0.208 for widths 1/3/8/20; `ORACLE` 1.000,
`NORMAL` false 1.000 everywhere.

- **H1 ✅** point bands are hard for both CURRENT (0.037) and G8 (0.048).
- **H2 ❌** G8 covers only **0.471** of width-20 bands, far below 0.95.
- **H3 ❌** G8 false on cover-silent width-20 bands is **0.889**, not ≤0.10.
- **H4 ✅** ORACLE 1.000; NORMAL false 1.000.

## 4. The scaling law

Coverage is approximately `1 − (1 − w/R)^m` for a random band of width `w` in range `R`:
at `w=20`, `R≈1030`, `m=8` the bound is ~0.15 for magnitude bands; the 0.47 observed mixes in
length bands (`R=128`). To reach 0.95 on magnitude width-20 bands requires **m ≈ 150** — a dense
grid proportional to `R/w`, not a sparse declaration.

The consequence is architectural: **LATTICE-2's blanket worked because the bands were at the
probe centers, not because sparse declarations generalize.** On an arbitrary band distribution,
sparse probes leave most bands uncovered and the controller silently false-commits.

## 5. What genuinely changed

1. **A negative result with a quantitative law:** sparse coverage does not scale; the cost is
   Ω(R/w) probes for wide-range coverage.
2. **The LATTICE-2 repair is exposed as family-tailored**, not a general declaration design.
3. **The test validates the law end-to-end** in the tier: coverage predicts solve/false
   (width-20 G8 0.47 coverage, 0.21 solve, 0.89 silent false).
4. **The path forward is not more greedy probes** but a coverage-aware policy: know the declared
   coverage, refuse outside it, or concentrate the declaration on a deployment prior.

## 6. Verification and compute

- Replay verifier: **384 rows / 2,304 arm-evaluations, 0 mismatches**; design coverage and all
  tier rows recomputed. Sealed components imported read-only.
- Wall time 80.8 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 7. Limits

- The greedy design is myopic; an optimal k-center could improve the constant but not remove the
  `R/w` scaling for arbitrary positions.
- The candidate set and width distribution are declared; a concentrated prior would change the
  frontier.
- One host; constructed families; **0 external replications**.
- The verdict is `NOT_SUPPORTED`; it is not rescued. The negative is the result.

## 8. Architecture update

Declaration coverage is now a **measured property with a scaling law**, not an assumption:

```
coverage ≈ 1 − (1 − w/R)^m
silent false persists unless a probe lies in the band
```

The architecture must either (a) declare densely relative to `R/w`, (b) restrict to a concentrated
band prior, or (c) know its coverage and refuse outside it.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-LATTICE-4 — coverage-aware refusal.** Since sparse declarations cannot cover a wide
distribution, the safe policy is to know the declared coverage and refuse when the evidence lies
in an uncovered region.

1. Compute the probe coverage of the declared lattice over the band distribution; tag each task
   as covered/uncovered *from observable features* (the band's evidence, not hidden labels).
2. Policy: synthesize only when the witness is covered; otherwise abstain. Compare with the
   current silent-commit policy.
3. Primary: silent false ≤ 0.05 with refusal ≤ 0.30 on covered bands; report the
   coverage/refusal/solve triple. Negative controls: coincident (f=0) still unsolvable; head
   correct.
4. If observable coverage cannot be computed without the hidden band, the honest conclusion is
   that sparse declarations are unsafe on this distribution and the deployment must declare a
   dense grid or a concentrated prior.
