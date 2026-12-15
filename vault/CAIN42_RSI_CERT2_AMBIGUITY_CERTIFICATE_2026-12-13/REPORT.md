# RSI-CERT-2 — fresh-seed confirmation: the in-base effect did not confirm; declared-domain coverage replicated

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-CERT-2-AMBIGUITY-CERTIFICATE` · **Prereg SHA-256:** `ab3b03ca8d7d2dd5…` (RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`NOT_CONFIRMED`** — H1 ✅ H2 ❌ H3 ❌ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 3,606,423 (all arms)**

## 1. Why this study

RSI-CERT-1's preregistered primary endpoint (`MASQUERADE`, RANDOM3 vs CERT) returned
`NOT_SUPPORTED`: both arms made 3/256 false commits. Its *exploratory* per-kind split showed a
large difference on `AMBIGUOUS_IN_BASE` (RANDOM3 16/256 vs CERT 0/256, p = 2.4 × 10⁻⁵). A
finding discovered on a test set is not a confirmed finding. This study preregisters that
localized hypothesis as primary and tests it on **fresh, disjoint** drand seeds.

## 2. Design

Same mechanism module as CERT-1 (`separating_certificate.py`). Arms: `PRIOR` (DECIDE-1's
narrow 20-probe check), `RANDOM3`, `RANDOM6`, `CERT` (3-probe minimal separating certificate).
8 fresh seeds × 4 kinds × 32 tasks = 1,024 tasks per arm. Primary endpoint:
`AMBIGUOUS_IN_BASE` silent false-commit rate.

| hypothesis | prediction | result |
|---|---|---|
| **H1** | CERT AMBIGUOUS_IN_BASE false rate ≤ 0.01 | ✅ **0 / 256 = 0.000** |
| **H2** | RANDOM3 AMBIGUOUS_IN_BASE false rate ≥ 0.03 | ❌ **4 / 256 = 0.0156** |
| **H3** | risk difference ≥ 0.03 and Fisher p < 0.005 | ❌ **RD = 0.0156, p = 0.1235** (95 % CI of RD includes 0) |
| **H4** | CERT MASQ false rate ≤ 0.03 and PRIOR ≥ 2 × CERT | ✅ **3/256 (1.17 %) vs 26/256 (10.16 %)**, Fisher p = 9.0 × 10⁻⁶ |
| **H5** | CERT probe_ops ≤ 0.6 × RANDOM6 (MASQ) | ✅ **58.5 ≤ 0.6 × 117.1 = 70.3** |
| **H6** | CERT MASQ false set == RANDOM6 | ✅ identical 3 tasks |

**Verdict per the frozen decision rule: `NOT_CONFIRMED`.** The exploratory in-base effect
**shrank from 6.25 % to 1.56 %** on fresh seeds and is not significant at the preregistered
threshold. It must not be claimed as a capability.

## 3. What replicated, and what did not

### Did not replicate
The claim that a 3-probe random declared-domain set is materially unsound on
`AMBIGUOUS_IN_BASE`. On CERT-1's seeds the rate was 16/256; on fresh seeds it was 4/256. The
honest estimate is a small effect whose CERT-1 value was inflated by sampling. The certificate
still *guarantees* zero in-class mis-certification by construction, but the *empirical advantage*
over random-3 on this endpoint is not established.

### Replicated (two independent fresh-seed samples)
The **declared-domain coverage** effect on `MASQUERADE` is large and stable:

| sample | PRIOR (narrow check) | declared-domain arm | Fisher p |
|---|---:|---:|---:|
| CERT-1 (8 seeds) | 18 / 256 (7.03 %) | 3 / 256 (1.17 %) | 0.0012 |
| CERT-2 (8 seeds) | 26 / 256 (10.16 %) | 3 / 256 (1.17 %) | 9.0 × 10⁻⁶ |
| pooled (post-hoc) | 44 / 512 (8.59 %) | 6 / 512 (1.17 %) | 1.6 × 10⁻⁸ |

This is the robust causal result of the cycle: **the previous generation's failure was caused by
probing a narrow, task-specific set, not by too few probes.** `PRIOR` uses *more* probes
(20) than every declared-domain arm and is the *worst* arm on masquerade.

### Still arm-invariant
The residual `MASQUERADE` false commits are the same three tasks for `CERT` and `RANDOM6`
(H6 ✅). They are **class-adequacy** failures: the truth is outside the declared class but
coincides with one class-consistent program on the entire declared domain. No in-class probe can
detect this; it is the genuine next frontier.

## 4. Cost

`CERT` reaches the soundness floor with the provably minimal 3 probes at **0.50 ×** the probe
cost of `RANDOM6`, **0.30 ×** `RANDOM10` and **0.03 ×** `RANDOM100` (CERT-1 measurements; CERT-2
reproduces 58.5 vs 117.1 probe ops on masquerade). Total controller cost is dominated by query
design, where arms are equal.

## 5. Honest limits

Constructed integer-list family; one host; one team; **0 external replications**. The declared
domain is an a-priori design choice. `S2` transfer (CERT-1) is property-level on an independent
bank, not an end-to-end controller run. The in-base effect is small and heterogeneous across
seed sets; a larger, pre-registered dose–response study (probe count vs gate position) is needed
before any claim. Class-adequacy is irreducible by in-class probing.

## 6. Conclusion of the two-study sequence

Two preregistered fresh-seed studies, both independently verified offline, support exactly this
bounded statement and no more:

> **Narrow task-specific probe sets cause 7–10 % silent false commits on masquerade tasks;
> probing a declared operating domain reduces this ~6–9×; a minimal 3-probe separating
> certificate attains the soundness floor at the lowest probe cost and its soundness property
> transfers to an independent program bank. It does not outperform adequately wide random
> probing on masquerade accuracy, and the in-base ambiguity effect did not confirm.**

No AGI, RSI or Level-E status changes. The public status line is unchanged.

## 7. Exact next objective

The residual is now precisely located: **class-adequacy**, not coverage or label budget. The next
experiment must test a *model-criticism* signal that can be computed when the version space is a
singleton — e.g. a declared-domain extension (values/lengths outside the current range) whose
disagreement with the committed program is evidence against class adequacy, or a calibrated
abstention prior. Primary endpoint: masquerade false commits at ≤ 0.3 % with in-base solve
≥ 0.99; it must be preregistered and independently verified, and it must include a negative
control showing that extra in-domain probes cannot achieve the same reduction.

## 8. Evidence

`CERT2_PREREGISTRATION.json/.tsq/.tsr` · `CERT2_RESULTS.json` (1,024 tasks × 4 arms, raw rows,
per-seed aggregates, false-commit sets, primary contrast and Fisher p) · `run_cert2.py` ·
`verify_cert2_offline.py` + `VERIFY_LOG.txt` (**CERT2 VERIFIED**, zero-CAIN replay of all 4,096
arm-tasks) · `MERKLE_MANIFEST.json` + Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/separating_certificate.py`, `cain/meta_evo_v10/query_or_invent.py`.
