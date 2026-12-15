# RSI-VALID-1 — the masquerade residual is a missing falsification test, not irreducible class inadequacy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-VALID-1-POST-SINGLETON-FALSIFICATION` · **Prereg SHA-256:** `0ebf6cad2da6a7e0…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`VALIDITY_GATE_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H4b ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 40,448 · Primitive applications: 27,347,594**

## 1. Why this study

CERT-1/2 concluded that the residual masquerade failures were **class-adequacy**: "the truth is
outside the declared class but coincides with one class-consistent program on the entire
declared domain … irreducible by in-class probing" (CERT-2 §7). This study began by
instrumenting that claim instead of accepting it.

The three residual tasks commit `ls:8:2:sum` (or `ls:8:-2:sum`) against the truth `thresh:3`.
That program does **not** coincide with the truth:

| residual task | committed | disagreements with truth |
|---|---|---:|
| `61807:9` | `ls:8:2:sum` | 224/224 declared-domain inputs, 19/20 pool inputs, 12/12 hidden |
| `61807:12` | `ls:8:-2:sum` | 224/224, 17/20, 12/12 |
| `127698:1` | `ls:8:2:sum` | 224/224, 18/20, 12/12 |

The controller reaches a singleton *within* the class after one elimination query and stops. It
never asks the oracle a single question about the committed program's predictions. The failure
is a **stopping-rule failure**, and the prior "irreducible" framing is falsified in its strong
form. What remains genuinely irreducible is only a truth that is behaviourally identical to a
class member everywhere (in which case committing to either is harmless on every input).

## 2. Mechanisms

- **Post-singleton falsification gate.** After in-class certification (`n_classes == 1`), spend
  one labelled probe and compare the committed program with the oracle. On mismatch, reject the
  class (`BASE → UNION`), refit on every label seen, and resume elimination. Acceptance now
  requires surviving an attempt to falsify, not merely in-class agreement.
- **Hypothesis-indexed extremal probe bank.** For every program in the declared class, the
  declared-domain input maximising `|program(x)|` (ties: longer input). This is a pure function
  of (class, domain), computed once and reused across tasks — the same reuse structure as the
  separating certificate, but for *validity* rather than *identification*. On `ls:8:2:sum` the
  probe is `[2,4,…,64]` (prediction 2112 vs truth 0).
- **Label-free support risk** (secondary): effective-rank degeneracy plus duplicate rate of the
  visible inputs, used only by the `COND_EXT` arm to decide whether to fire the gate.

Materially different from DECIDE-1/CERT (queries only while the *class* is unresolved),
ABSTAIN-1 (in-class disagreement), BUDGET-1/2 (stopping counts), and unlabelled probe arms
(no oracle, so no validity test). Related but distinct from DECIDE-2's unlabelled
support-divergence probe selection (notebook code, no sealed result; not compared).

## 3. Design — frozen before test seeds

- 32 fresh drand seeds × 32 tasks × 4 DECIDE-1 kinds = **4,096 Family-A tasks**; 7 arms on all
  kinds plus one compute-matched unlabelled control. Dev seeds and all CERT-1/2 seeds excluded.
- Family B (`SUPPORT_GAP M=3,5`): truth = `sum(x)` if `max|x| ≤ M` else `0`, with **non-degenerate**
  visible inputs confined to `|v| ≤ M`; 32 × 16 tasks per M. This is the same disease with a
  different support geometry.
- Family C (`M=100`): truth differs from `sum` only **outside** the declared domain (D has
  max `|v| = 64`). Tests over-conservatism.
- **One primary endpoint:** Family-A `MASQUERADE` false-commit rate, BASE vs GATE_EXT. One-sided
  Fisher exact, Clopper–Pearson bounds. `0/1024` has CP95 `0.0029`, so the 0.003 threshold is
  resolvable. All other contrasts are secondary mechanism/cost claims, reported without
  multiplicity correction.

## 4. Family A — the gate removes the residual at +0.5 % ops

| arm | MASQ solve | MASQ false | in-base solve | ALL labels | ALL ops |
|---|---:|---:|---:|---:|---:|
| BASE (CERT-1) | 0.9814 | **19 / 1024 (1.86 %)** | 1.0000 | 0.88 | 720.2 |
| **GATE_EXT** | **1.0000** | **0 / 1024 (0.00 %)** | **1.0000** | 1.89 | **723.8** |
| GATE_R1 | 1.0000 | 0 / 1024 | 1.0000 | 1.89 | 723.8 |
| GATE_R3 | 1.0000 | 0 / 1024 | 1.0000 | 1.89 | 723.8 |
| GATE_VIS | 0.9814 | 19 / 1024 | 1.0000 | 1.88 | 721.7 |
| ELIM1 | 0.9990 | 1 / 1024 | 1.0000 | 1.89 | 836.4 |
| COND_EXT | 1.0000 | 0 / 1024 | 1.0000 | **1.14** | 721.7 |
| UNLAB100 | 0.9814 | 19 / 1024 | 1.0000 | 0.88 | 832.6 |

**H1 ✅** GATE_EXT MASQ false 0/1024 (CP95 0.0029) and in-base solve 1.0000.
**H2 ✅** BASE vs GATE_EXT: RD 0.0186, one-sided Fisher **p = 1.75 × 10⁻⁶**.
**H5 ✅** no over-rejection: in-base and Family-C solve 1.0000.
**H6 ✅** marginal cost +3.6 ops, ratio **1.005×**; +1.005 labels.

The 19 BASE failures are *not* fixed by the compute-matched unlabelled control (`UNLAB100`,
19/1024) and *not* fixed by a probe drawn from the observed support (`GATE_VIS`, 19/1024, exact
same tasks). They are fixed by any labelled out-of-sample test.

**Important honest decomposition:** on Family A, GATE_R1/GATE_R3 also reach 0/1024. The primary
residual is fixed by the *stopping rule*, not by extremal probe design. Probe design separates
only on Family B. This is stated as a limit of the novelty claim, not hidden.

## 5. Family B — probe support, not probe count, is the causal factor

| arm | M=3 false | M=3 abstain | M=5 false | ops (M=3) |
|---|---:|---:|---:|---:|
| BASE | 449 / 512 (87.7 %) | 0.123 | 450 / 512 (87.9 %) | 309 |
| **GATE_EXT** | **0 / 512 (0.0 %)** | **1.000** | **0 / 512** | 577 |
| GATE_R1 | 64 / 512 (12.5 %) | 0.875 | 192 / 512 (37.5 %) | 539 |
| GATE_VIS | 449 / 512 (87.7 %) | 0.123 | 450 / 512 (87.9 %) | 311 |
| COND_EXT | 449 / 512 (87.7 %) | 0.123 | 450 / 512 | 309 |

**H4 ✅** EXT 0.000 ≤ 0.01 and R1 0.125 ≥ 0.10 (Fisher p = 6.6 × 10⁻²¹).
**H4b ✅** VIS 0.877 vs EXT 0.000 (p = 2.4 × 10⁻²²²).
**H7 ✅** EXT abstains on 100 % of Family-B tasks: it refuses to commit to a class it has
falsified. Solve is 0 — the gate converts **silent error into honest abstention**, not into a
solution.
**H8 ✅** the label-free risk prior (`COND_EXT`, τ = 0.4) does **not** fire on this support gap
(risk ≈ 0.09) and retains 87.7 % false commits. The "calibrated abstention prior" suggested by
CERT-2 is unsafe out-of-family; unconditional testing is the safe default. This is a
preregistered falsification of our own prior recommendation.

Family C (truth differs only beyond D): EXT solve 1.0000, no rejection. Testing inside the
declared contract does not reject a program that is correct within it.

## 6. Structural soundness check (why in-base solve does not move)

We enumerated every pair of programs in BASE and in UNION that are behaviourally
indistinguishable on the declared domain: **0 pairs** differ anywhere in the wider domain
(64-length, magnitude 129). Therefore an in-class truth's program is globally identical to the
committed representative, and a declared-domain probe cannot falsely reject it. This is a
finite-class property, checked exhaustively over the 34-program UNION, not a general theorem.

## 7. Prior-evidence replay (not confirmatory)

The three CERT-1 residual tasks, replayed with the gate: all three now commit `thresh:3` and
are correct (`61807:9`, `61807:12`, `127698:1`). This is replication of the diagnosis on
already-used seeds, not a fresh test.

## 8. Cost and honest accounting

- Family A 4,096 tasks; Family B/C 1,536; total 5,632 task rows, 40,448 arm-evaluations.
- 27,347,594 charged primitive applications (certificate evaluations, query design, refits,
  gate program evaluations and oracle labels).
- One-time extremal bank: 34 programs × 224 domain inputs = **7,616 evaluations**, reported
  separately and excluded from marginal cost; amortised over this study it is 1.9 ops/task.
- Wall time 140.6 s; **0 model calls, 0 external API calls** apart from the drand beacon and
  RFC-3161 timestamp.
- Labels and ops are reported separately. `ELIM1` matches the gate's label count but costs
  16 % more total ops: a designed probe avoids the query-design search. The earlier CERT
  practice of charging only fits and labels would have hidden this.

## 9. Limits

- Constructed integer-list families designed by the same team; one host; **0 external
  replications**. Internal verifier replay is not external replication.
- The declared domain D is an a-priori design choice; the gate's guarantee is scoped to D. A
  truth differing only outside D is not detected (Family C shows this is the safe direction on
  one boundary case, not in general).
- On Family A the residual is fixed by any labelled out-of-sample test; the extremal design's
  measured advantage is confined to Family B. The primary verdict is about the stopping rule.
- The gate buys soundness, not solve, on Family B: 100 % abstention. Turning that abstention
  into a solution requires class invention, which this study does not attempt.
- `correct` is defined on each task's hidden set. A program correct there but wrong elsewhere
  is scored correct; Family C is exactly that case by construction.
- The risk statistic is a heuristic over visible support geometry; H8 shows it is not a
  reliable validity predictor under support shift.

## 10. What changes in the architecture

The synthesis result is now `(program or abstention, separating certificate, **falsification
record**)`. A singleton identification is no longer accepted on in-class agreement alone: it
must survive one designed out-of-sample test against the oracle. The extremal probe bank is a
reusable, class-indexed primitive with a one-time cost. Validity is now a first-class stage
between identification and commitment.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 11. Exact next objective

The gate's failure mode is now precise: on Family B it **knows** the class is wrong (the
falsifying probe returns a label the class cannot explain) and then abstains. The next
experiment must convert that directed residual into a class extension. Competitors: (a) blind
enumeration over an enlarged grammar; (b) **falsification-seeded synthesis** — use the
mismatching `(x, y)` plus visible data as constraints for a minimal program search; (c) the
existing PRIM-29/30 algebraic invention bank. Primary endpoint: Family-B solve ≥ 0.90 at
false-commit ≤ 0.01, versus a compute-matched blind enumeration control, preregistered on fresh
seeds with a negative control in which the falsifying example is withheld. The causal claim to
test is that the falsification record *localises* the missing structure and lowers synthesis
cost; if it does not, the honest conclusion is that validity and invention are separable and
the gate should remain an abstention mechanism.
