# RSI-ADEQ-1 — singleton criticism: the CERT residual is coverage failure, not irreducible class-adequacy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-ADEQ-1-SINGLETON-CRITICISM` · **Prereg SHA-256:** `546109a3cb5df925…` (RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds ran)
**Verdict:** **`COVERAGE_RESIDUAL_REPAIRED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7a ✅ H7b ❌ H8 ✅
**Architecture implication:** the residual is repairable, but **unconditional richer-class search is equally capable and cheaper than the critic on coverage**; the critic's safety benefit outside RICH did not reach the preregistered margin.
**External replications: 0 · Model calls: 0 · Charged primitive applications: 23,913,351 (all arms)**

---

## 1. Why this study, and the correction it forced

RSI-CERT-1/2 decomposed the DECIDE-1 residual and concluded that what remained was
**class-adequacy**: "the truth is outside the declared class but coincides with one
class-consistent program on the entire declared domain", hence "irreducible by in-class
probing."

Direct inspection of the three frozen CERT-1 failures contradicts the strong form of that
claim. On task `61807:9` the committed singleton was `ls:8:2:sum`; the truth was `thresh:3`;
on the declared input `[1..10]` the committed program predicts **110** and the truth predicts
**7**. The committed program does *not* agree with the truth on the whole declared domain. It
only agrees on the 3-probe certificate and the visible examples. A declared-domain probe can
falsify it.

So the residual is a **coverage failure at the singleton stage**, not irreducible
class-adequacy. The genuinely irreducible case is different and was made an explicit negative
control: a truth that equals the committed program on **every observable input** (declared
domain + visible + query pool + check set) and differs only on hidden data. That case defeats
every arm by construction, and it is the correct definition of the boundary.

This correction is the cycle's central scientific result. It changes what the architecture
should do: do not declare a singleton adequate merely because the declared class is a
singleton; probe a declared rival class, or probe more of the declared domain.

## 2. Mechanisms and arms

At the moment the controller would commit to a singleton in the base class `C`, fit the
**declared richer class** `R = BASE + INV` (the DECIDE-1 invention bank; declared a priori,
never inferred from hidden data) to the same observations. If `R` admits two or more
behaviourally distinct programs on `R`'s separating certificate, the base singleton is not
class-adequate:

* `ADEQ_ABSTAIN` — abstain (detection only).
* `ADEQ_ONE` — query one designed discriminator over `R`, then commit only if `R` is a singleton.
* `ADEQ_QUERY` — up to `revision` designed queries over `R`.
* `EXT_ALWAYS` — fit `R` from the start; no criticism trigger (trigger ablation).

Controls:

* `CERT` — the published previous generation, exactly (`separating_certificate.evaluate`).
* `CERT_RETAIN` — same controller, but refits on all observed labels after expansion. This is
  the strongest label-retention baseline and isolates the critic from that implementation fix.
* `EXTRA_LABELS` — `CERT_RETAIN` + up to 4 extra **declared-domain** labels at a singleton,
  expanding on contradiction. This is the strongest "more in-domain data" control.

All arms share the same budget and revision; every fit, certificate check, query-design
evaluation and oracle label is charged. `R` is `BASE + INV`, so the critic reuses the base fit
and fits only `INV`.

Task families (8): `MASQUERADE` (64/seed) and `MASQUERADE_ZERO` (32/seed) form the preregistered
**coverage family**; `IDENTIFIED_IN_BASE`, `AMBIGUOUS_IN_BASE`, `OUT_OF_BASE` are guardrails;
`MASQUERADE_DEEP` (truth `thresh:4`, outside `R`), `MASQUERADE_UNSOLVABLE` (truth
`(sum x)^2 mod 11`, outside `R`), and `MASQUERADE_COINCIDENT` (truth = `id:sum` on every
observable input, +1 on hidden) define the residual boundary.

## 3. Confirmatory design

16 fresh drand seeds (beacon round `6725420`, namespace `adeq1`), disjoint from the six dev
seeds and every prior test seed used here. 4,608 tasks per arm; 32,256 arm-task evaluations.
Primary endpoint: coverage-family solve, `ADEQ_ONE` vs `CERT_RETAIN`, paired exact McNemar.
Rates with Wilson 95 % CIs; task-level mean differences for labels/ops; seed-level sign test.

## 4. Results

### 4.1 Coverage family (n = 1,536)

| arm | solve | false commits | abstain | mean labels | mean ops |
|---|---:|---:|---:|---:|---:|
| CERT (published) | 0.9674 | 47 (3.06 %) | — | 2.366 | 1,274.5 |
| CERT_RETAIN | 0.9694 | **47 (3.06 %)** | 0 | 1.520 | 900.3 |
| EXTRA_LABELS | **1.0000** | 0 | 0 | 5.520 | 918.8 |
| ADEQ_ABSTAIN | 0.9694 | **0** | 47 | 1.520 | 902.2 |
| **ADEQ_ONE** | **1.0000** | **0** | 0 | **1.551** | 904.2 |
| ADEQ_QUERY | 1.0000 | 0 | 0 | 1.551 | 904.3 |
| **EXT_ALWAYS** | **1.0000** | **0** | 0 | **1.158** | **715.2** |

* **H1 (primary):** 47 tasks solved by `ADEQ_ONE` and not `CERT_RETAIN`; 0 in the reverse
  direction. Exact McNemar **p = 1.42 × 10⁻¹⁴**; solve Δ = **+0.0306**; Wilson 95 % CI
  `ADEQ_ONE` [0.9975, 1.0000] vs `CERT_RETAIN` [0.9595, 0.9769]. Seed-level sign test:
  **16/16 seeds improve**, p = 3.05 × 10⁻⁵.
* **H2:** false-commit rate 0/1,536 = 0 % vs 47/1,536 = 3.06 % (Wilson [0, 0.0025] vs
  [0.0231, 0.0405]); McNemar p = 1.42 × 10⁻¹⁴.
* **H3:** `ADEQ_ONE` matches `EXTRA_LABELS` solve and uses **3.97 fewer labels per task**
  (mean difference −3.97, 95 % CI [−3.98, −3.96]).
* **H8 (diagnostic):** all **47/47** `CERT_RETAIN` coverage false commits have a declared-domain
  witness separating the committed program from the truth. The prior "domain-coincident"
  diagnosis is false for this family.
* Per-kind: `MASQUERADE` 12/1,024 false (1.17 %) and `MASQUERADE_ZERO` 35/512 (6.84 %) for
  `CERT_RETAIN`; `ADEQ_ONE` 0 in both.

### 4.2 In-base guardrail (n = 1,024)

| arm | solve | false | mean labels | mean ops |
|---|---:|---:|---:|---:|
| CERT_RETAIN | 1.0000 | 0 | 1.089 | 829.7 |
| ADEQ_ONE | 1.0000 | 0 | 1.089 | 888.0 |
| EXTRA_LABELS | 1.0000 | 0 | 5.089 | 838.7 |
| EXT_ALWAYS | 1.0000 | 0 | 1.089 | 877.7 |

**H4 ✅** — no in-base solve loss, no label tax; ops are **+7.0 %** (95 % CI +58.05…+58.57),
well inside the preregistered 1.5× bound. `ADEQ_ONE` pays a small compute tax for the union
criticism; `EXTRA_LABELS` pays a large label tax (4 extra labels per task).

### 4.3 The residual boundary

| kind | CERT_RETAIN solve / false | ADEQ_ONE solve / false | EXTRA_LABELS false | EXT_ALWAYS false |
|---|---:|---:|---:|---:|
| `MASQUERADE_DEEP` (n=512) | 0.0039 / 85.9 % | 0.0039 / 85.7 % | 78.3 % | 86.5 % |
| `MASQUERADE_UNSOLVABLE` (n=512) | 0.0000 / 25.4 % | 0.0000 / 25.0 % | **7.0 %** | 32.0 % |
| `MASQUERADE_COINCIDENT` (n=512) | 0.0000 / **100 %** | 0.0000 / **100 %** | 100 % | 100 % |

* **H5 ✅** — the coincident control defeats every arm at 100 %: if the truth agrees on every
  observable input and differs only on hidden data, no observable method can detect it.
* **H6 ✅** — one-tier criticism does not solve `thresh:4` or the nonlinear unsolvable family;
  its false-commit rate is not better than `CERT_RETAIN` by 5 points. This is an honest
  boundary, not a hidden failure.
* The best **safety** mechanism outside `R` is `EXTRA_LABELS` (7.0 % vs 25.0 % false on the
  unsolvable family): a declared-domain contradiction probe is more informative there than the
  richer-class critic. The best **cost** mechanism is `EXT_ALWAYS`.

### 4.4 Trigger ablation

* **H7a ✅** — `EXT_ALWAYS` matches coverage solve (1.0000) and is **cheaper** (715.2 vs 904.2
  mean ops; 1.158 vs 1.551 labels).
* **H7b ❌** — the critic's mean false-commit reduction on deep+unsolvable vs `EXT_ALWAYS` is
  **3.9 points**, below the preregistered 5-point margin. Direction is consistent, but the
  safety advantage is **not confirmed**.

**The anti-complexity result:** on this substrate, the simplest repair — always fit the
declared richer class — is at least as capable and cheaper than the critic. The critic is one
valid trigger, not the best mechanism overall. The prior generation's failure was the
*empty-only expansion rule*, not a lack of a sophisticated critic.

## 5. What genuinely changed

1. **The CERT-1/2 diagnosis is corrected.** The coverage-family residual is not irreducible
   class-adequacy: 47/47 failures have a declared-domain witness. The irreducible case is the
   hidden-only coincident construction, which was previously conflated with coverage failure.
2. **The residual is repairable with a declared richer class.** `ADEQ_ONE` goes from 96.94 % to
   100 % solve and from 3.06 % to 0 % false commits, with no extra labels and +7 % in-base ops.
3. **The repair is not unique to the critic.** `EXT_ALWAYS` matches capability at lower cost;
   `EXTRA_LABELS` matches capability at the same cost but 3.6× the labels and much better
   safety on the unsolvable family. The architecture should choose among them by objective
   (cost vs safety), not assume the critic is universally best.
4. **A real boundary is now measured, not asserted.** The coincident control is a reusable
   negative control: if a claimed class-adequacy mechanism "solves" it, the mechanism is
   leaking hidden information or misreporting.

## 6. Honest limits

* Constructed integer-list family; one host; one team; **0 external replications**.
* The richer class `R` is a declared a-priori bank (`BASE + INV`). The mechanism cannot invent
  a class that is not declared; `thresh:4` and the nonlinear unsolvable family remain unsolved
  by one-tier criticism.
* The coincident control is adversarial by construction (truth = sum on the observable set,
  sum+1 on hidden). Its 100 % failure is expected and defines the boundary; it is not a
  natural-task benchmark result.
* The published `CERT` arm does not report an abstention field; its `abstained` value is a
  schema sentinel (`False`), not a claim that it never failed to identify. All abstention
  analysis uses `identified`/`solve` and the arms that report abstention explicitly.
* `EXT_ALWAYS`'s advantage is scoped to this substrate; unconditional invention can enlarge the
  version space and has failed elsewhere (DECIDE-1). It is not promoted as a universal policy.
* Two untracked drafts (`decide2_epistemic_controller.py`, `fdor_rsi.py`) exist in the worktree
  and target singleton masquerade. They were **not used, not executed, and are not evidence**
  for this study; no result here depends on them.

## 7. Computation

23,913,351 charged primitive applications across 32,256 arm-task evaluations. `ADEQ_ONE`
charges 904.2 mean ops on coverage and 888.0 on in-base; `EXT_ALWAYS` charges 715.2 and 877.7;
`EXTRA_LABELS` charges 918.8 and 838.7 but 5.52/5.09 labels. All fits, certificate behaviour
checks, query-design evaluations and labels are included. No model calls, no API spend.

## 8. Verification

`verify_adeq1_offline.py` re-derives every row invariant, every aggregate, every McNemar
statistic and every H flag from the raw rows; independently checks `correct` from the committed
program's hidden behaviour; re-derives the declared-domain witness; validates the coincident
construction; and deterministically replays **all 32,256 arm-task evaluations**.

**Result: 196,544 checks, 0 failures — `ADEQ1 VERIFIED`.** The RFC-6962 Merkle manifest and
Ed25519 signature are checked after sealing. This establishes record consistency, replay
determinism and arithmetic correctness, **not scientific truth** and **not external replication**.

## 9. Status and next objective

No AGI, RSI or Level-E status change. The public status line remains:

> **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Exact next objective.** The boundary is now precise: the residual is *relative to the
declared class hierarchy*. The next falsifiable study should test a **declared two-tier
hierarchy** (`BASE ⊂ R1 ⊂ R2`) with a cost-aware selector that chooses among
`EXT_ALWAYS`, `EXTRA_LABELS`, and two-tier criticism by the measured risk of a truth outside
the current tier. Primary endpoint: on `thresh:4`/nonlinear masquerades, two-tier criticism
raises **solve** above 0.05 while keeping in-base solve ≥ 0.99 and false commits ≤ 0.3 %; the
negative control is a third-tier-coincident truth that must still defeat every arm. A
secondary endpoint must show that the selector beats the best fixed policy on a protected
family, not merely on the development distribution.

## 10. Evidence

`ADEQ1_PREREGISTRATION.json/.tsq/.tsr` · `ADEQ1_RESULTS.json` (4,608 raw rows × 7 arms, per-seed
aggregates, false-commit sets, witness annotations) · `ADEQ1_STATS.json` ·
`run_adeq1.py` · `verify_adeq1_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` +
Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/adequacy_criticism.py`, `cain/meta_evo_v10/separating_certificate.py`,
`cain/meta_evo_v10/query_or_invent.py`.
