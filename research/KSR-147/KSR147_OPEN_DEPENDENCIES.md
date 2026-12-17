# KSR-147 — open dependencies

**DRAFT — NOT APPROVED — NOT PREREGISTERED — NOT EXECUTED**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Status tags: VERIFIED / REPRODUCED / PARTIAL / FAILED / BLOCKED / HUMAN APPROVAL REQUIRED / NOT TESTED.

This is the reconstructed, current list of everything that must be resolved before any KSR-144
preregistration freeze or confirmatory execution. It incorporates the KSR-147 Phase 1 baseline
verification, including the R7 revision discovered this phase.

## 1. Statistical dependencies (highest priority)

### 1.1 R7 reliability gate — revised finding (KSR-147 Phase 1)

Two **independent** simulation engines converge (`KSR147_BASELINE_VERIFICATION.md` §3 and the
independent cross-check `r7_independent_verify.py` / `r7_independent_results.json`):

| method | min coverage over held-out grid | verdict |
|---|---:|---|
| deff-CP, point ICC (R6) | 0.700 | **FAILED** — definitively invalid |
| deff-CP, **ICC +0.2 margin** (KSR-146 "R7") | 0.921 | **FAILED** — overfits ρ≤0.3, under-covers at ρ=0.5 |
| deff-CP, **ICC floor 0.5** | 0.961 | VALID, but over-covering (low power) |
| Bayesian beta-binomial (grid posterior) | 0.84 | FAILED — under-covers at boundary |
| cluster-robust sandwich | 0.71 | FAILED — anti-conservative |

Concrete failure points of the +0.2 margin (independent engine): at ρ=0.4, C=100 coverage 0.952; at
**ρ=0.5, C=100 coverage 0.920**; the "two-part gate" (max of margin and cluster-t) does **not** rescue it
(0.920). The permutation/cluster-t safeguard contributes **no** coverage in any scenario.

Root cause: the ANOVA ICC point estimate has downward bias that *exceeds* 0.2 in the high-ICC rare-failure
regime, so a fixed additive margin cannot be universal. At the other end (few clusters, C=75) the same
margin *over*-covers (1.000) — it is erratic, not calibrated.

**Consequence:** the KSR-146 claim "R7 valid with a conservative ICC" is **revised to NOT ESTABLISHED** as
a universal method. Only the ICC floor 0.5 survives the held-out grid, and it buys validity by inflating
the bound to ≈0.032 (≈3× the true 1%), which destroys gate power for any detector with a true rate below
≈0.3%. The honest conclusion is structural: **in the rare-failure + high-ICC regime, no simple closed-form
bound is simultaneously valid and adequately powered at the tested cluster counts; the fix is more
clusters / more data or a genuinely different estimator, not an ICC margin.**

Remaining statistical actions:
- Independent methodological review of D5/R7 (still REQUIRED; now must also rule on the floor-0.5 option
  and on the "escalate cluster count" design, not the +0.2 margin).
- A formal decision (D5 revision) between: (a) ICC floor 0.5 and accept low power; (b) escalate C until a
  calibrated margin or a hierarchical model reaches coverage with acceptable power; (c) restate the gate
  as an explicit one-sided test with controlled type-I error (reviewer question 5 in
  `KSR146_R7_INDEPENDENT_REVIEW_PACKAGE.md`).

### 1.2 Misspecification is NOT the failure mode (recorded for completeness)

Under logit-normal and two-component-mixture DGPs, all deff methods over-cover (coverage 1.0) because
those DGPs inflate between-cluster variance beyond the Beta assumption. The R7 failure is at *high ICC in
the standard Beta DGP*, not under misspecification. This is recorded so the design is not mis-directed
toward a misspecification fix.

## 2. Human-approval dependencies (D1–D8)

All eight decisions remain **HUMAN APPROVAL REQUIRED** (`KSR145_DECISION_REGISTER.md`). None may be
self-approved. D3 (edit grammar) and D5 (design effect / dependence) additionally require independent
statistical review, and **D5's recommended default is now stale**: it still names the "R7 two-part
calibrated bound (+0.2-style)". D5 must be updated to reflect the KSR-147 finding before any freeze.

## 3. Sealed / authorization dependencies

| dependency | state | blocks |
|---|---|---|
| ITI-1 plan freeze | BLOCKED (owner + review) | ITI-1 result |
| drand round for lineage/eval seeds | BLOCKED (future randomness; must not be simulated) | ITI-1 seeding |
| sealed held-out set (25 tasks) | BLOCKED (procedural seal; unaccessed) | ITI-1 evaluation |
| b08152 protected re-check secret | held by b08152 | SELFMOD-1 final validity |
| equivalence re-check (52/52 dev cells) | NOT TESTED (re-run at freeze) | ITI-1 G0 validity |

No sealed evidence is accessed; no replacement seed is generated; no simulation of future randomness is
performed. These remain genuine, correctly-blocked dependencies.

## 4. External replication dependency

Independent external replication of any KSR-144/145/146 number: **0 / NOT_OBTAINED** (the Darla Brown
reproduction covers the KSR-81R engine only). Internal verification — including the two-engine convergence
in §1.1 — is **not** external replication. This remains a hard prerequisite for any RSI claim.

## 5. New open items discovered in KSR-147 Phase 1

1. **`KSR146_SHA256SUMS.txt` has one FAILED entry** — `KSR146_BASELINE_RECONSTRUCTION.md` (current hash
   vs recorded). Cause: a post-manifest concurrent-session edit. Content is not corrupted; the manifest is
   stale for that one file. Action: regenerate/append the manifest or record the delta explicitly; do not
   silently ignore.
2. **Duplicate R7 engines exist** (`KSR146_R7_SIMULATION_ENGINE/r7_engine.py`, `r7_independent_verify.py`,
   `r7_generalization.py`). They agree on substance but the package should cite one canonical engine plus
   the two independent cross-checks, with the divergent artifacts named explicitly.
3. **The KSR-146 `KSR146_R7_STATISTICAL_VALIDATION.md` headline ("R7 VALID with a conservative ICC") is
   now known to be an overfit** and must be corrected in place or superseded by a KSR-147 revision before
   it is cited anywhere downstream.

## 6. Net status

Every scientific conclusion in KSR-146 survives except the R7 "+0.2 margin" claim, which is now rejected.
SELFMOD-1 null preserved; R6 disproven; scorer defect corrected; ten mechanisms still DESIGN-ONLY; ITI-1
still blocked; D1–D8 still awaiting humans; external replication still 0. **No confirmatory execution is
authorized and none is performed.**

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
