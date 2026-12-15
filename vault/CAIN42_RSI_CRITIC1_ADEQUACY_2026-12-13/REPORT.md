# RSI-CRITIC-1 — adequacy-conditioned commitment: a broader-class critic removes the silent false commits a certificate cannot see

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-CRITIC-1-ADEQUACY-CONDITIONED-COMMITMENT`
**Prereg SHA-256:** `df9a0217a471486c…` (RFC-3161 frozen at `https://timestamp.sectigo.com` **before** the confirmatory seeds were run)
**Verdict:** **`ADEQUACY_CRITIC_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ · S1 ✅ S2 ✅ (boundary confirmed)
**External replications: 0 · Model calls: 0 · Charged primitive applications: 52,183,546 (all arms, all families)**

---

## 1. Why this study

RSI-CERT-2 left a residual it could not repair and located precisely: every remaining
`MASQUERADE` false commit was a **base-space commit after exactly one label**, while every
correctly solved `MASQUERADE` task had already expanded the class. The separating certificate is
sound *within* the declared class, so it can certify a singleton while the truth is outside the
class and merely coincides with the committed program on the declared domain. That is **class
adequacy**, not probe coverage and not label budget.

The frozen CERT-2 data showed the failure is a *commitment* failure: the controller stops when
the in-class version space is a singleton and never asks whether the class itself is adequate.
The CERT-2 report's frozen next objective asked for exactly such a model-criticism signal.

### The causal question

> Before an in-class commit, is there a program in the system's **declared alternative class**
> that is consistent with every observation so far but behaves differently from the committed
> program on a declared audit sample?

If yes, the in-class singleton is not sufficient evidence to commit. This is materially
different from CERT-1/2 (which only measured in-class separation), from DECIDE-1 (which
consulted the alternative class only *after* the base class was empty), and from ABSTAIN-1
(which abstained on *consistent* disagreement inside one class). Here the alternative class is a
**critic consulted before commitment**, not a fallback.

## 2. Mechanisms

1. **Identification** (inherited): greedy minimal separating certificate over the declared
   domain (lengths 1–32 × 7 deterministic value patterns), query-or-invent controller.
2. **Adequacy risk** (new): let `R` be the programs of the declared alternative class `UNION`
   consistent with all observations. Let `A` be a declared audit sample of 16 pool-like inputs +
   8 declared-domain inputs. Then
   `risk = |{q ∈ R : q disagrees with the committed program on A}| / |R|`.
   A commit is licensed only if `risk ≤ τ = 0.10`.
3. **Critic repair** (new): if `risk > τ`, spend **one** label at the pool input where the
   committed program and the rivals disagree most. If the label falsifies the committed program,
   retain all labels, expand to `UNION`, and re-identify; otherwise commit. A hard cap of 12
   labels applies to every arm.
4. **Evidence retention** (corrective): the frozen CERT implementation refits on `visible` only
   when it expands, discarding queried labels. `CERT_FIXED` retains them; this is isolated from
   the critic so the critic is not credited with a predecessor defect.
5. **Negative control** `INCLASS_RISK`: the identical risk computation over `BASE` only. It
   cannot see the out-of-class rival by construction.
6. **Label-matched control** `POST_RANDOM k`: CERT_FIXED plus `k` uniform random validation
   labels, the standard holdout-validation baseline.

**Honest accounting.** Every program fit, certificate probe, query-design scan, label
evaluation, filter pass, audit signature and critic-selection scan is charged. `audit_ops` and
`critic_ops` are subsets of `ops`; `extra` counts critic labels. "Zero-label" means zero oracle
labels, **not** zero computation.

## 3. Preregistered design

- **Development** (disclosed, disjoint): 8 seeds `99401…99408`, used only to fix `τ`, audit size
  and power. Dev: CERT_FIXED 2/256 false; risk 0.50–0.67 on both; 0.0 on all 256 in-base
  base-commits; RISK_QUERY 2/2 repaired at 0.48× the labels of random-1.
- **Confirmatory:** 28 fresh seeds derived from the public drand beacon, excluding every seed in
  prior preregistrations and the development set. Frozen before execution.
- **Sample:** per seed `AMBIGUOUS_IN_BASE` 32, `IDENTIFIED_IN_BASE` 32, `OUT_OF_BASE` 32,
  `MASQUERADE` **128**; plus secondary `MASQUERADE_PARITY` 32 and `MASQUERADE_OUTSIDE` 32.
  Total 8,064 replayable rows; **3,584 MASQUERADE** tasks.
- **Power:** 0 false in 3,584 certifies ≤ 0.00084 at 95 % (Clopper-Pearson); 34 expected events
  give a sensitivity lower bound of 0.916 if all are detected.
- **Primary endpoint:** MASQUERADE silent false-commit rate, `RISK_QUERY_C1` vs `CERT_FIXED`.
- **Decision rule (frozen):** `ADEQUACY_CRITIC_SUPPORTED` iff H1–H7 all hold; S1/S2 reported
  separately and never change the verdict.

## 4. Results — 28 seeds, 6,272 main tasks (3,584 MASQUERADE)

### 4.1 Main arms

| arm | MASQ solve | MASQ false | MASQ labels | MASQ ops | all solve | all ops |
|---|---:|---:|---:|---:|---:|---:|
| `PRIOR` (DECIDE-1 check set) | 0.8998 | **324 / 3584 (9.040 %)** | 2.257 | 1,223.2 | 0.9428 | 1,299.1 |
| `CERT` (frozen predecessor) | 0.9872 | 34 / 3584 (0.949 %) | 2.216 | 925.0 | 0.9927 | 840.9 |
| `CERT_FIXED` (evidence retention) | 0.9905 | 34 / 3584 (0.949 %) | 1.470 | 570.6 | 0.9946 | 470.6 |
| `INCLASS_RISK` (negative control) | 0.9905 | **34 / 3584 (0.949 %)** | 1.470 | 573.4 | 0.9946 | 560.5 |
| `RISK_INSTRUMENT` (audit only) | 0.9905 | 34 / 3584 (0.949 %) | 1.470 | 574.3 | 0.9946 | 576.5 |
| `RISK_ABSTAIN` (safety only) | 0.9905 | **0 / 3584 (0.000 %)** | 1.470 | 574.2 | 0.9946 | 576.5 |
| **`RISK_QUERY_C1` (primary)** | **1.0000** | **0 / 3584 (0.000 %)** | **1.481** | **578.0** | **1.0000** | **578.7** |
| `RISK_QUERY_C2` | 1.0000 | 0 / 3584 (0.000 %) | 1.481 | 578.0 | 1.0000 | 578.7 |
| `POST_RANDOM1` (label-matched) | 0.9992 | 3 / 3584 (0.084 %) | 2.471 | 939.9 | 0.9995 | 811.6 |
| `POST_RANDOM2` | 1.0000 | 0 / 3584 (0.000 %) | 3.471 | 1,331.9 | 1.0000 | 1,173.5 |

The primary arm repairs **all 34** residual false commits with **34 critic labels in total**
(0.0095 labels per MASQUERADE task), and is simultaneously cheaper than the frozen predecessor
(578.0 vs 925.0 MASQ ops, **0.625×**) and than one random validation label per task
(939.9 ops, **0.615×**).

### 4.2 Detection at the commitment boundary (zero oracle labels)

`RISK_INSTRUMENT` audits every base-space commit and never acts:

| quantity | value |
|---|---:|
| base-space commits | 1,826 |
| false commits | 34 |
| sensitivity (risk > 0.10) | **34 / 34 = 1.000** (CP95 lower **0.9157**) |
| correct commits | 1,792 |
| specificity (risk ≤ 0.10) | **1,792 / 1,792 = 1.000** (CP95 lower **0.9983**) |

A declared alternative class separates the 34 silent false commits from all 1,792 correct
base-space commits with **perfect sensitivity and specificity on this sample**. This is the
study's cleanest causal result: the failure is visible *before* any label is taken, in the
structure of the broader version space.

### 4.3 Paired repair and primary statistics

- CERT_FIXED false-commit tasks: **34**; repaired and correct under `RISK_QUERY_C1`: **34/34**
  (Clopper-Pearson lower 0.9157); **new false commits: 0**.
- Exact McNemar/binomial: **p = 1.16 × 10⁻¹⁰**.
- Fisher exact, CERT_FIXED vs RISK_QUERY_C1 on MASQUERADE: **p = 1.08 × 10⁻¹⁰**.
- 0/3584 false: **95 % CP upper bound 0.00084**, meeting the preregistered ≤ 0.003.

### 4.4 Competing explanations, adjudicated

| explanation | prediction | result |
|---|---|---|
| **critic** (broader class is the signal) | risk separates events; 1 directed label repairs | ✅ perfect separation; 34/34 repaired |
| **any fresh label** | random-1 matches the critic | ❌ random-1 leaves 3/3584 false and costs +1 label on every task |
| **wider coverage** | in-class risk also works | ❌ `INCLASS_RISK` false set is **identical** to CERT_FIXED (34/34) |
| **predecessor defect** | evidence retention alone repairs it | ❌ CERT_FIXED still 34/3584 false; retention only cuts ops (H7) |

### 4.5 Secondary families — transfer and the class boundary

| family | arm | solve | false | abstain | labels |
|---|---|---:|---:|---:|---:|
| `MASQUERADE_PARITY` (truth `parity:2`, inside UNION) | CERT | 0.9933 | 0 | 0.7 % | 2.34 |
| | CERT_FIXED / RISK_QUERY_C1 | **1.0000** | **0** | 0.0 % | 1.58 |
| | POST_RANDOM1 | 1.0000 | 0 | 0.0 % | 2.58 |
| `MASQUERADE_OUTSIDE` (truth `count(v>5)`, **outside UNION**) | CERT | 0.0000 | **771 / 896 (86.05 %)** | 14.0 % | 2.24 |
| | CERT_FIXED | 0.0000 | **700 / 896 (78.12 %)** | 21.9 % | 1.42 |
| | **RISK_QUERY_C1** | 0.0000 | **699 / 896 (78.01 %)** | 22.0 % | 1.42 |
| | POST_RANDOM1 | 0.0000 | 495 / 896 (55.25 %) | 44.8 % | 2.20 |

**S1** is a no-regression/transfer check, not a critic-specific gain: the parity family expands
to UNION before commitment, so the critic never fires. It shows the mechanism is harmless on a
second, structurally different masquerade generator.

**S2 is the most important negative result of the cycle, and it was preregistered as such.**
When the truth is outside the declared alternative class, the controller is *inside UNION* when
it commits, so the base-level critic cannot act; **78.01 %** of these tasks are silently
committed to the wrong union program. Random validation labels reduce this to 55.25 % (by
occasionally falsifying the union and forcing abstention), but do not solve it. The declared-class
boundary is real: adequacy is always relative to a class, and this generation can only criticise
the base class, not the widest class.

## 5. Preregistered hypotheses

| id | statement | outcome |
|---|---|---|
| **H1** | RISK_QUERY_C1 MASQ false ≤ 0.003 and solve ≥ 0.99 | ✅ 0/3584; solve 1.0000 |
| **H2** | paired repair ≥ 0.90 (CP lower ≥ 0.90), zero new false | ✅ 34/34; CP lower 0.9157; 0 new |
| **H3** | in-base solve ≥ 0.99, abstain ≤ 0.005; overall ≥ CERT_FIXED − 0.002 | ✅ 1.0000; 0.0000; 1.0000 |
| **H4** | labels ≤ 0.65× POST_RANDOM1 overall, ≤ 0.75× on MASQ; no solve/false loss | ✅ 0.5385×; 0.5995×; solve +0.0005; false 0 ≤ 3 |
| **H5** | risk sensitivity ≥ 0.90 (CP lower ≥ 0.90), specificity ≥ 0.99 (CP lower ≥ 0.99) | ✅ 1.000 (0.9157); 1.000 (0.9983) |
| **H6** | INCLASS_RISK false set == CERT_FIXED and solve equal | ✅ identical 34; 0.9946 == 0.9946 |
| **H7** | CERT_FIXED ops ≤ 0.75× CERT and solve ≥ CERT | ✅ 0.5596×; 0.9946 vs 0.9927 |
| **S1** | parity family false ≤ 0.005 and solve ≥ 0.99 | ✅ 0; 1.0000 |
| **S2** | outside-UNION family false ≥ 0.50 (predicted boundary) | ✅ 0.7801 |

## 6. What genuinely changed

1. **The commitment rule is now adequacy-conditioned.** A certificate proves in-class
   equivalence; it no longer licenses commitment by itself. The architecture now separates
   `identification` (in-class singleton) from `adequacy` (cross-class risk) as two distinct
   gates. This is a conceptual change, not a parameter change.
2. **A zero-label adequacy signal has perfect within-family separation** (34/34 false,
   0/1792 false alarms). It is cheap where it matters: 3.7 audit ops per MASQUERADE task on
   average, because it is evaluated only at base-space commits.
3. **A single directed label repairs every detected event** (34/34), converting the safety-only
   abstention into full solve (0.9905 → 1.0000).
4. **The critic is not "more labels".** At matched cost it is strictly better than random
   validation: 0 vs 3 residual false with 0.60× the labels; two random labels reach 0 false but
   cost 2.35× the critic's labels.
5. **Evidence retention is a real, separate correction.** Retaining queried labels across
   expansion cuts ops to **0.56×** the frozen predecessor and removes its 0.7 % abstention tail,
   without changing the 34 false commits. It is reported separately (H7) and not credited to the
   critic.
6. **The boundary is now measured, not hidden.** Outside the declared alternative class the
   architecture still silently commits 78 % of the time. This is the next target.

## 7. Cost accounting

- Total charged primitive applications, all arms and families: **52,183,546** (ceiling
  150,000,000).
- Overall per-task ops: `RISK_QUERY_C1` **578.7**, `CERT` 840.9, `CERT_FIXED` 470.6,
  `POST_RANDOM1` 811.6, `PRIOR` 1,299.1.
- Audit cost: **18.3 %** of `RISK_QUERY_C1` ops overall; **363.4 ops/task** on in-base tasks,
  which makes the policy **2.43×** `CERT_FIXED` there. This is a genuine cost, not a free lunch;
  it is still **0.69×** the frozen `CERT`.
- Total labels (main sample): `RISK_QUERY_C1` **7,274**, `CERT` 9,906, `POST_RANDOM1` 13,508.
- Critic labels: **34**, exactly one per detected event.

## 8. Honest limits

- Constructed integer-list families designed by the same team; one host; one team; **0 external
  replications**. Nothing here is an external replication or an AGI/RSI/Level-E claim.
- The adequacy audit is **relative to the declared alternative class `UNION`**. On the main
  family the truth is inside `UNION`; that is a design fact, not a general guarantee. S2
  demonstrates the failure outside it.
- The audit sample is a design choice (16 pool-like + 8 domain inputs); a different sample could
  move the risk values. τ = 0.10 was fixed on disjoint development seeds; the confirmatory
  separation is nevertheless perfect, which suggests a wide margin, not a knife-edge.
- The audit is not free: 18.3 % of ops overall, 2.43× the fixed predecessor on in-base tasks.
  A smaller or adaptive audit is an obvious next experiment.
- The main effect is rare (0.95 % of MASQUERADE tasks). The absolute number of repaired tasks is
  34; the paired and detection statistics are strong, but the effect size in task space is small.
- The verifier is an independent reimplementation by the same team, not an external auditor. It
  caught a real predecessor accounting/behaviour detail (expansion refit on `visible` only),
  which strengthens confidence in the replay but does not substitute for external review.
- Cryptographic sealing establishes integrity of the recorded files, not truth of the claims.

## 9. Architecture update

The synthesis object is now:

```
(program or abstention, separating certificate, adequacy risk over a declared alternative class)
```

and the controller's commit rule is:

```
commit  iff  in-class singleton  AND  adequacy_risk <= τ
repair  iff  adequacy_risk > τ: one critic label, retain observations, expand, re-identify
```

This is inherited as a new gate, not as a new benchmark score. The next generation must be able
to criticise **the widest class** it has, or it will reproduce the S2 failure at a higher level.

## 10. Exact next objective

**RSI-CRITIC-2 — class-boundary adequacy.** The residual is now located at the *top* of the
hypothesis hierarchy: when the controller has expanded to its widest declared class, it has no
broader class to criticise it, and S2 shows 78 % silent false commits on truths outside that
class. The next experiment must test a **second-order critic** that treats the widest class as a
hypothesis to be falsified:

1. a **union-boundary risk**: after expansion, require held-out labels that the union program
   could not have fit by degeneracy (e.g., a minimum number of informative labels outside the
   visible region), and abstain when the union is supported only on a degenerate subdomain;
2. a **cold-start alternative-class generator** that constructs a new rival class from the
   observed disagreement, rather than assuming the truth is in a fixed invention bank;
3. a **cost-adaptive audit** (smaller audit, trigger only when the base version space is a
   singleton with no informative label) to remove the 2.43× in-base overhead;
4. **transfer** to a structurally distinct bank (e.g. the positional/combinatorial bank) and a
   fresh family where the truth is outside every declared class.

Primary endpoint for CRITIC-2: outside-UNION false-commit rate ≤ 0.05 with in-base solve
≥ 0.99, preregistered on fresh seeds, with the same negative controls (in-class risk, random
validation matched for labels) and a compute-matched comparison. A predicted secondary endpoint
should test whether the second-order critic can *invent* the missing primitive rather than only
abstain.

## 11. Evidence

`CRITIC1_PREREGISTRATION.json` + `.tsq`/`.tsr` (RFC-3161, Sectigo) · `CRITIC1_FREEZE.json` ·
`CRITIC1_DEV.json` (disclosed development rows) · `CRITIC1_RESULTS.json` (6,272 main + 1,792
secondary rows, all arms, all per-seed blocks) · `run_critic1.py` · `verify_critic1_offline.py`
+ `VERIFY_LOG.txt` (**CRITIC1 VERIFIED**, zero-CAIN replay of all 8,064 rows, per-seed blocks,
false sets, detection statistics, charged total, flags and verdict) · `MERKLE_MANIFEST.json` +
internal Ed25519 signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.
Mechanism code: `cain/meta_evo_v10/adequacy_critic.py` (hash in the prereg and manifest).
