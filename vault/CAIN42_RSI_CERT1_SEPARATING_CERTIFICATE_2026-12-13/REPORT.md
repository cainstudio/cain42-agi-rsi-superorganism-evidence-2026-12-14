# RSI-CERT-1 — separating certificates: the masquerade hypothesis failed; coverage and class-adequacy were separated

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-CERT-1-SEPARATING-CERTIFICATE` · **Prereg SHA-256:** `a63439b74989d414…` (RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`NOT_SUPPORTED`** — C1 ❌ C2 ❌ C3 ✅ C4 ✅ C5 ✅ C7 ❌ · S2 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 6,730,326 (all arms)**

## 1. Why this study

RSI-DECIDE-1 reported a 9.4 % residual failure on its `MASQUERADE` tasks and proposed that the
controller should "expand on residual ambiguity". A direct instrumentation of that residual
contradicted the proposal: the failures were **silent false commits**, and adding labels
(`REV+4`) left them unchanged. The hypothesis tested here was therefore different:

> The residual is **unsound identification**: a small *partial* probe sample can certify two
> behaviourally-distinct programs as identical, so the version space is declared a singleton
> while the committed program is wrong. A **separating certificate** over a declared operating
> domain should remove that failure class.

This is materially different from DECIDE-1 (which probed a random `check` set and expanded only
on emptiness) and from ABSTAIN-1 (which abstained when *consistent* candidates disagreed).

## 2. Mechanisms

- **Declared operating domain** `D`: lengths 1…32 × 7 deterministic value patterns (negative,
  zero, small positive, large positive, alternating, step, cyclic). `D` is a declaration
  available before any data; it is not inferred from the hidden evaluation.
- **Separating certificate** `C(space)`: a greedy minimal subset of `D` that separates every
  pair of behaviourally-distinct programs in the current class. On the base class the
  certificate has **3 probes** and is **provably minimal**: an exhaustive search over all
  1-probe and 2-probe subsets (300 class pairs for BASE, 465 for UNION) finds **no** smaller
  separator (`certificate_properties.py`).
- **Controller**: DECIDE-1's query-or-invent loop (elimination query design, expand when the
  base space is empty), with the ambiguity test evaluated on `C` instead of a random sample.
  `RANDOM k` arms draw `k` random inputs from the *same declared domain*; `PRIOR` is DECIDE-1's
  original 20-probe `check` set with a fixed budget.
- **Honest accounting**: every primitive application is charged — model fits, ambiguity-probe
  evaluations, and query-design evaluations. DECIDE-1 charged only fits and labels, so its
  published op counts are re-scored here as `PRIOR`.

## 3. Preregistered hypotheses and result — 8 fresh drand seeds × 4 kinds × 32 tasks = 1,024

Primary endpoint was `MASQUERADE` (the task type where DECIDE-1's residual lived).

| arm | MASQ solve | MASQ false commits | MASQ probe ops | MASQ total ops |
|---|---:|---:|---:|---:|
| PRIOR (DECIDE-1 check) | 0.9219 | **18 / 256 (7.03 %)** | 389.4 | 1,221.7 |
| RANDOM3 | 0.9883 | **3 / 256 (1.17 %)** | 57.8 | 915.2 |
| RANDOM3_L8 (8 labels) | 0.9883 | 3 / 256 | 57.8 | 915.2 |
| RANDOM6 | 0.9883 | 3 / 256 | 115.6 | 973.0 |
| RANDOM10 | 0.9883 | 3 / 256 | 192.6 | 1,050.1 |
| RANDOM100 | 0.9883 | 3 / 256 | 1,926.2 | 2,783.6 |
| **CERT** | **0.9883** | **3 / 256 (1.17 %)** | **57.8** | **915.2** |

| hypothesis | prediction | result |
|---|---|---|
| **C1** | RANDOM3 MASQ false rate ≥ 2 × CERT and ≥ 0.02 | ❌ **3/256 = 3/256** (Fisher p = 1.0) |
| **C2** | CERT MASQ false rate ≤ 0.01 and solve ≥ 0.97 | ❌ rate **0.0117** (3/256; 95 % CI 0.0040–0.0339); solve 0.9883 ✅ |
| **C3** | CERT probe_ops ≤ 0.6 × RANDOM6 and solve ≥ RANDOM6 − 0.01 | ✅ **57.8 = 0.50 × 115.6**; equal solve |
| **C4** | CERT false-commit set == RANDOM6 == RANDOM100 | ✅ exactly the same 3 tasks |
| **C5** | CERT in-base solve ≥ 0.99 | ✅ 1.000 |
| **C7** | RANDOM3_L8 MASQ false rate ≥ 2 × CERT and ≥ 0.02 | ❌ identical to RANDOM3 (budget never binds) |
| **S2** | independent bank: random3 separation-failure ≥ 0.30, random6 ≥ 0.10, certificate ≤ 4 probes is sound | ✅ 0.5065 / 0.2135; size 2 sound |

**Verdict per the frozen decision rule: `NOT_SUPPORTED`.** The preregistered claim was that a
3-probe random set is unsound on `MASQUERADE` and the certificate fixes it. On the fresh sample
the certificate and 3 random declared-domain probes were **indistinguishable** (3/256 each).

## 4. What genuinely changed, and what did not

1. **The certificate does not add masquerade capability over a wide declared-domain sample.**
   This is a real null and the primary hypothesis is not rescued. A 3-probe random declared-
   domain set already reached the floor on these tasks.
2. **Declared-domain coverage is a large, replicated-in-this-study factor.** The previous
   generation's narrow `check` set made **18/256 = 7.03 %** silent false commits; every
   declared-domain arm made **3/256 = 1.17 %** (Fisher p = 0.0012). The dominant cause is not
   "more probes" but *which domain the probes cover* — `PRIOR` uses 20 probes and is the worst
   arm.
3. **The residual is class-adequacy, not coverage.** The same three tasks
   (`61807:9`, `61807:12`, `127698:1`) are the only false commits for CERT and for RANDOM6/10/100.
   A certificate certifies equality *within* the declared class; it cannot detect a truth
   outside the class that coincides with one class-consistent program on the whole domain.
4. **More labels do not fix mis-certification.** `RANDOM3_L8` is byte-identical to `RANDOM3`:
   once the 3-probe test returns a singleton, the loop exits before the budget binds (mean
   labels 2.13 of 8). The DECIDE-1 "add labels / expand on ambiguity" direction is falsified as
   a fix for this failure class.
5. **Efficiency is real.** The certificate is the cheapest *sound* probe set: it matches the
   floor with a **provably minimal 3 probes**, at 0.50 × / 0.30 × / 0.03 × the probe cost of
   random-6/10/100 and 0.33 × total cost of random-100. Total cost is dominated by query design,
   where the arms are equal.
6. **The soundness property transfers.** On an independent positional/combinatorial bank
   (15 programs, 105 behaviour-class pairs), random-3 probe sets fail to separate the class in
   **50.65 %** of draws, random-6 in **21.35 %**, random-10 in **6.85 %**, while a **2-probe
   certificate separates every pair**. This is the clearest evidence that the certificate's
   guarantee is structural, not a family-A accident — and that random coverage does not
   generalise.

## 5. Exploratory finding (not a preregistered endpoint)

The data also show where 3-probe random sets *are* unsound: **`AMBIGUOUS_IN_BASE`**
(in-class underdetermination). RANDOM3 made **16/256 = 6.25 %** silent false commits there;
CERT/RANDOM6/RANDOM10/RANDOM100 made **0/256** (Fisher p = 2.4 × 10⁻⁵). This endpoint was not
the primary and is reported as **exploratory**; it motivated a separate fresh-seed study
(RSI-CERT-2), which is the correct way to test it.

Per-kind false commits (CERT-1 test, n = 256 each):

| kind | PRIOR | RANDOM3 | RANDOM6 | RANDOM100 | CERT |
|---|---:|---:|---:|---:|---:|
| AMBIGUOUS_IN_BASE | 0 | **16** | 0 | 0 | 0 |
| IDENTIFIED_IN_BASE | 0 | 0 | 0 | 0 | 0 |
| OUT_OF_BASE | 0 | 0 | 0 | 0 | 0 |
| MASQUERADE | **18** | 3 | 3 | 3 | 3 |

## 6. Honest limits

Constructed integer-list families designed by the same team; one host; one team; **0 external
replications**. The declared domain is a design choice (lengths 1–32, 7 patterns) that the
system is given a priori; it is not derived from labels, but a different declaration could move
the rates. The certificate certifies in-class equivalence only; the ~1.2 % class-adequacy
residual is irreducible by any in-class probe. `S2` is a property-level transfer test on a
second bank, not an end-to-end controller run on it. The `RANDOM3` vs `CERT` null is a null on
*this* family and sample; it does not prove the certificate is never better (S2 shows it is, in
general), only that family A's masquerade does not realise the difference.

## 7. What this changes in the architecture

The synthesis result is no longer `(program, check-set)` but `(program or abstention,
**separating certificate**)`. The certificate is a reusable, minimal, domain-scoped guarantee
that can be computed once per declared class and reused across tasks. But this study does **not**
justify claiming a masquerade capability gain; it justifies claiming a **cheaper sound probe
primitive** and a **correct causal decomposition** of the DECIDE-1 residual.

No AGI, RSI or Level-E status changes. The public status line is unchanged.

## 8. Exact next objective

**RSI-CERT-2 (executed immediately after this freeze):** newly preregister
`AMBIGUOUS_IN_BASE` as the primary endpoint and test it on fresh disjoint drand seeds, with a
power calculation. If the in-base effect confirms, the certificate has a demonstrated capability
gain; if it shrinks again, the honest conclusion is that the certificate's value is efficiency
and transfer, not a broad accuracy gain.

## 9. Evidence

`CERT1_PREREGISTRATION.json/.tsq/.tsr` · `CERT1_RESULTS.json` (1,024 tasks × 7 arms, raw rows,
per-seed aggregates, false-commit sets) · `certificate_properties.py` (minimality: 3 probes, no
1- or 2-probe separator) · `run_cert1.py` · `verify_cert1_offline.py` + `VERIFY_LOG.txt`
(**CERT1 VERIFIED**, zero-CAIN replay of all 7,168 arm-tasks) · `MERKLE_MANIFEST.json` +
Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/separating_certificate.py`, `cain/meta_evo_v10/positional_bank.py`.
