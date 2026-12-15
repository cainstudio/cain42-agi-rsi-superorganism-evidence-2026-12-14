# RSI-SO-3R / CAIN-42 V8 — Forensic Baseline (Mission 1)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Scope: the named V2 / V4 / V5 / V6 / RSI-SO-2 / RSI-SO-3 / E-series / KSR-series / OAR /
KSR-81R / HO-19..HO-65 evidence, plus the December-2026 RSI line. Every number below was
read from a results artifact or recomputed from raw rows; report prose alone was not trusted.

Method: independent recomputation where raw rows exist (`CAIN42_RSI_SO3R_AUDIT_2026-12-13/
recompute_so3.py`), cross-checking of report vs raw file, and explicit preservation of
contradictions. Cryptographic seals are treated as integrity evidence only.

---

## 1. What is actually established

| Claim | Evidence class | Verdict |
|---|---|---|
| The base 10-op DSL is primitive-irreducible at depth ≤3; recursive construction reproduces the exact depth-4 behaviour set (2,411 = 2,411) | HO-19, set equality measured twice | **ESTABLISHED (structural)** |
| Vocabulary discovery works when data identify the primitives and fails when they do not | HO-20 (`UNIQUE` 1.000 vs `SINGLE` 0.000; 6/6 recovery) | **ESTABLISHED (bounded)** |
| Macro/AST invention over a fixed DSL improves held-out solve rate vs no-invention ablations | OAR2 (9/9 primaries), OAR3 (9/10) | **SUPPORTED internally** |
| Micro-IR primitives outside frozen V0 and Cl₂(V0) can be synthesized and transferred to an unseen domain | KSR-81R: 27 unique primitives, 0 FP; 0.726 vs 0.530 frozen; dynamic 0.593 vs 0.297 | **SUPPORTED internally** |
| A second-order meta-improver beats a frozen meta on held-out and empty-library tasks | KSR-81R (14/14 primaries); SO2 (`E1` +0.006? see §2) | **CONTESTED** |
| A third-order meta-meta-improver improves **end-to-end capability** | SO3 primary +0.0104 vs SESOI 0.03 | **NOT ESTABLISHED** |
| A third-order meta-meta-improver improves the **meta-policy process** | SO3 `pver` +0.875, 13/3/0 | **ESTABLISHED (process only)** |
| Static short-input batteries dominate online self-repair on the DSL families | HO-59A/B, LFS-2 | **ESTABLISHED (bounded)** |
| Adaptive battery selection beats one-shot length-blind selection on a short-insufficient family | HO-63/65, SEQ-2/3 | **SUPPORTED internally, mixed** |
| A human-designed meta-procedure beats the best learned one | KSR-81R `S1` 0.767 vs 0.726 | **ESTABLISHED (negative for autonomy)** |
| Any unaffiliated external replication | all bundles | **0 — NONE** |

## 2. Reconciliation table (named items)

| Item | Sealed artifact | Verdict | Key numbers | Verification | Contradiction / note |
|---|---|---|---|---|---|
| RSI-HO-6 | `CAIN42_RSI_HO6_2026-12-12` | **RSI_HO6_NOT_SUPPORTED** on a new validation domain (`combinatorial_number_theory`) | vs Q0 **−0.0565** (p=1.000); vs CM **−0.0327** (p=1.000) | verifier 8/8 | a clean negative for second-order transfer to a new domain |
| RSI-HO-7 (V6) | `CAIN42_RSI_HO7_2026-12-12` | predictive meta / cold-start V6; L1→L5 monotonic | L5 0.877 vs L4 +0.1166 at 0.6246× ops; six-gen V6 2/4 PARTIAL; Gate O BLOCKED | verifier + external kit | self-declared PASS on many gates; 0 external |
| V4 | `CAIN42_SUPERORGANISM_V4_2026-12-12` | 6-gen compounding PASS; higher-order transfer NOT_SUPPORTED; improvement-of-improver PARTIAL | ELC4 vs P0 +0.2384 (Holm 0); HO-4 Q* vs Q0 **−0.0099**; Gen1→6 0.1157→0.6157; empty-library PASS | `verify_superorganism_v4_offline.py` | Gate D 1/4; 0 external |
| V5 | `CAIN42_SUPERORGANISM_V5_2026-12-12` | 8-gen empty-library compounding PASS; improvement PARTIAL; 6+ gen PARTIAL | 0.0000→0.5990; L4 vs L3 +0.1172 (p=0.017); HO-5 2/4; external BLOCKED | `verify_superorganism_v5_offline.py` | Gate J/K PARTIAL; 0 external |
| V2 RSI | `CAIN42_RSI_2026-12-12` | **SECOND_ORDER_RSI_NOT_SUPPORTED** | primary second-order +0.0175, CI −0.003..+0.038 vs 0.05 bar | results + verifier | not preregistered for the V2-vs-human arm; seed string fixed; task-family leakage (audit F1/F2) |
| RSI-SO-2 | `clawx-site/evidence/meta-evolution-rsi-so2-2026-12-11` | **SECOND_ORDER_RSI_PARTIALLY_SUPPORTED** | E1 pass (ops 1.006, 0 FP), E2 pass, **E3 fail** (generational pure-mech slope +0.0073, p=0.016 raw) | RFC-3161 + offline verifier | two public second-order verdicts disagree (V2 NOT_SUPPORTED vs SO2 PARTIAL) |
| RSI-SO-3 | same bundle | **LEVEL3_META_EVOLUTION_PARTIALLY_SUPPORTED** | primary **+0.0104**, t-p **0.0481**, Holm **0.0962**, CI **[−0.0021, +0.0229]**, **SESOI 0.03**; `pver` +0.875; ops 0.858× | recomputed in this audit | stored p uses a normal approximation; its own t-CI includes 0; effect is 1/3 of SESOI |
| E180 | `artifacts/e180` | PARTIAL (2/5) | Track A 21→95/100 vs 25 frozen; Track B 0.665→0.490 | verifier | `replicated_ok:false`; E185 finds 32/100 dev overlap |
| E181 | `artifacts/e181` | SUPPORTED H1–H3; H4 failed | +0.275/+0.257/+0.274 over 3 chains | verifier | self-describes as selection, not open-ended invention |
| E184/E185 | `artifacts/e184`, `e185` | COMPOUNDING_SUPPORTED (E184) **contradicted** | E184 38/0, 23/0; E185: 62/144 dev-identical, depth-4 control 20/65 beats G4 in rep3 | verifier | **E184 `raw/` empty**; promotion selected on sealed tasks |
| E186 | `artifacts/e186` | CONDITIONAL_COMPOUNDING_SUPPORTED | G0..G5 .211→1.0; step5 0 | verifier | H1–H3 expected by construction; ceiling in smoke |
| E187/E192/E195/E200/E201/E203/E205 | `artifacts/*` | mostly NOT_SUPPORTED / conditional | see `STUDIES.csv`-style table in §4 | verifiers | E201 dual reports; E205 stale D/E/F vs G/H/I; E195 uses an E180 value (0.4309) that E180 does not report (0.4898) |
| E231 | `artifacts/e231` | TRANSFER_SUPPORTED | 59/90 vs 37/90 (p=4.8e-7) | verifier | method transfer, not content |
| E232 | `artifacts/e232` | CONTENT_TRANSFER_SUPPORTED (bounded); **mechanism selection failed** | 13/40 vs 1/40; M3 → −13 solves | verifier | only 1 of 3 mechanism selectors worked |
| E233/E234 | `artifacts/e233`, `e234` | audit; transfer **NOT_SUPPORTED** | 4 vs 5 vs 7 (p=.813) | verifier | corrected selector promotes nothing on ties |
| KSR-113 | `experiments/ksr113` | adaptive regime discovery | H1 +0.473; meta contrasts negative | verifier | recursion not supported |
| KSR-114 | `experiments/ksr114` | self-editing editor | R1–R4 **NOT_SUPPORTED** | verifier | editor-of-editors null |
| KSR-115 | `experiments/ksr115` | hidden-task eval | X1 −0.034; X5 +0.054 | verifier | single beacon |
| KSR-116 / 116K | `experiments/ksr116*` | mostly NOT_SUPPORTED; K1–K3 supported | K1 +0.078; K14 −0.008 | verifier | **116K schema says ksr128**; verifier counts differ (383/384/385) |
| KSR-17 | `artifacts/ksr17_supreme` | 10/12 supported | 119W/6L; 97/17 vs random; 4/4 repo files, 4.8× geomean | 2 verifiers | H05 NOT_SUPPORTED; Gate L marketing claim has no artifact |
| KSR-18 | `artifacts/ksr18_supreme` | 7/7 as reported | 45/3 vs linear (p=6.6e-11) | verifier | H4–H7 `raw_p = 0.0` exactly (impossible); benchmark, not own code |
| OAR1 | `CAIN42_OPEN_AST_RSI_2026-12-12` | **NOT_SUPPORTED** (1/8) | A5 0.438 vs C1 0.215 but 5 OOD FPs; F6 collapse 0.151 | verifier 12/13 | preserved failure |
| OAR2 | `..._OAR2_2026-12-12` | **FULLY_SUPPORTED** (9/9) | A6 0.552; ABL_NO_INVENTION 0.358; C1 0.229 | verifier | 0 external |
| OAR3 | `..._OAR3_2026-12-12` | **STRONGLY_SUPPORTED_PARTIAL** (9/10) | A7 0.636; 2D 0.796; E4 missed SESOI by 0.005 (not relaxed) | verifier | 0 external |
| KSR-81R | `artifacts/ksr81r` | **PASS_INTERNAL_PENDING_EXTERNAL** (14/14) | 0.726 vs frozen 0.530; inventor-only 0.863 vs 0.388; dynamic 0.593 vs 0.297; human meta **0.767 > 0.726** | 2 verifiers | bounded micro-IR; external gates pending |
| HO-19 / HO-20 | `CAIN42_RSI_HO19/20` | closure / identifiability | 2,411 = 2,411; UNIQUE 1.000 | verifier | the wall: composition is closed |
| Dec-13 HO/LFS/SEQ/PGI line | `publications/CAIN42_RSI_LINE_EVIDENCE_2026-12-13` | 18 curated studies | see that archive | 18 verifiers | 0 external |

## 3. The SO-2 six-vs-five deviation — RESOLVED

There are **two different RSI-SO-2 packages**, and the deviation applies to exactly one of them.

**A. `CAIN_META_EVOLUTION_2026-12-12` — the 5-of-6 package (deviation confirmed).**
- `RSI_SO2_PREREGISTRATION.json`: `"generations": 6`, frozen `2026-12-12T00:38:14Z`; P5 is
  written as "gen6 minus gen1"; the `.md` says "6 generations".
- `RSI_SO2_CONFIRM_A.json` / `_B.json`: `"gens": 5`, inner generation IDs `[1,2,3,4,5]`.
- `RSI_SO2_RESULTS.json`: salt-A trajectory has exactly **5** values
  `[0.4364, 0.5636, 0.5773, 0.5955, 0.6182]`; `process_gain = 0.1818` = gen5 − gen1; there is no gen6.
- `DEVIATIONS.json` D1: "The preregistration text specified 6 generations, but the frozen runner
  constant was GENS=5. The confirmatory run therefore executed 5 generations."
- `cain/meta_v3/runner.py:34`: `GENS = 5`.
- `RSI_SO2_REPORT.md`: "5 executed generations (preregistration text said 6; deviation D1)".

**B. `CAIN42_META_EVOLUTION_2026-12-11` — a separate 6-generation package.**
`RSI_SO2_RESULTS.json` genuinely has 6 generation entries per arm (IDs 1–6). It must not be
merged with A: it has a different verdict (`PARTIALLY_SUPPORTED` vs `SUPPORTED`) and a different
design. The five-of-six deviation does **not** apply to it.

**Record correction.** My first baseline marked the deviation "unreconciled" because it checked
only package B. That was wrong: the deviation is documented in A's `DEVIATIONS.json` and
`runner.py`, and no sixth generation is claimed. The original deviation is preserved, not
manufactured into a sixth-generation result.

**Two SO-3 packages, also not to be merged.**
- `CAIN_META_EVOLUTION_2026-12-12/RSI_SO3_*`: adaptive **trigger selection**;
  verdict `THIRD_ORDER_MECHANISM_SELECTION_NOT_SUPPORTED`; ADAPTIVE 0.8712/0.8788 at
  262,597/260,595 ops vs best fixed 0.8788/0.8939 at 69,641/69,423 ops (**3.6–3.8×**); 6/6
  primaries fail. This is the "unsuccessful third-order adaptive trigger-selection experiment".
- `CAIN42_META_EVOLUTION_2026-12-11/RSI_SO3_*`: Q1 vs Q0 meta-meta;
  verdict `LEVEL3_META_EVOLUTION_PARTIALLY_SUPPORTED`; +0.0104, CI [−0.00209, +0.02292],
  ops 0.858×. **This is the package audited by `SO3_AUDIT.md`.** Its marginal result does not
  rescue the failed 12-12 adaptive-trigger test, and neither is a demonstrated end-to-end
  third-order capability.

## 4. Defects and contradictions found (preserved)

1. **SO3 p-values are anti-conservative and internally inconsistent.** `paired_stats` computes
   `p = 0.5·erfc(t/√2)` (normal approximation) while the 95% CI is t-based. At n=16 the
   primary's correct t-p is **0.0481** (Holm **0.0962**) and its t-CI **includes 0**, while the
   stored p is 0.0379. The primary effect (+0.0104) is also **one third of the preregistered
   SESOI 0.03**. More seeds cannot fix a sub-SESOI effect.
2. **E184 vs E185.** E184's `raw/` is empty; E185 recounts 62/144 tasks as dev-identical and a
   depth-4 control that beats the final generation in one replication.
3. **E195 vs E180.** E195's H2b uses `E180 Track B G4 = 0.4309`; E180's own results give 0.48983.
4. **KSR-116K** declares `schema: cain43.ksr128` and campaigns KSR-127/128.
5. **KSR-18** reports `raw_p = 0.0` exactly for H4–H7, which is impossible for an exact test.
6. **Verifier-count drift** in KSR-113..116K (383 / 384 / 385).
7. **Two public second-order verdicts disagree** (V2 NOT_SUPPORTED vs SO2 PARTIALLY_SUPPORTED).
8. **V4 preserved first attempt was negative.** `RSI_ELC4_FIRST_ATTEMPT_PRESERVED/` is
   `EMPTY_LIBRARY_COMPOUNDING_NOT_SUPPORTED` (3/4, 1 FP, Gen6 0.5301); the V4 report shows only
   the corrected 4/4. The V5 audit discloses it; the V4 report does not.
9. **V5 "L5 beats L3" is a tie at L4.** L4 = L5 = 0.890625; the level-5 claim is not a new level.
10. **HO-7 selector gates were later contradicted.** The HO-7 report marks the selector PASS, but
    the later V8 forensic baseline and HO-7 sub-reports report the selector line failed (best arm
    7th of 8 at 3 seeds/arm). Its own E4 rho (0.8697) is below rho_A (0.9355).
11. **V7 Gate F is labelled FAIL although the effect is positive** (+0.1542, CI [0.1148,0.1935],
    p=2.58e-16 at 0.800× ops); the raw endpoint `passed:false` is a threshold failure, not an
    effect failure. Both readings must be reported.

## 5. Acceptance gates (initial, evidence-based)

| Gate | Status | Basis |
|---|---|---|
| A. Evidence reconciliation | **PASS** | this document + independent SO3 recomputation |
| B. Primitive invention beyond a fixed catalog | **PARTIAL** | KSR-81R micro-IR beyond V0/Cl₂(V0), but a bounded substrate; OAR invents macros only; HO-19 closure |
| C. Improved compositional discovery | **PARTIAL** | OAR3 A7 > ablations, but one primary missed SESOI by 0.005; no independent replication |
| D. Composition-preserving selection | **FAIL/BLOCKED** | no dedicated experiment; E232 selector −13 solves |
| E. Superior selection across discovery sets | **FAIL** | E195/E232/E234/HO-63 all null or not replicated |
| F. Stable protected performance | **PARTIAL** | OAR3 2D +0.288; KSR-81R dynamic +0.295; single team |
| G. Capability per compute | **PARTIAL** | KSR-81R beats 2×/3× at lower ops; OAR3 0.54×; but selection costs are not amortized |
| H. Second-order reproduced under fresh prereg | **CONTESTED/PARTIAL** | SO2 partial; V2 not supported; KSR-81R internal pass |
| I. Third-order improvement | **FAIL** | SO3 audit: +0.0104 < 0.03 SESOI, Holm 0.096, CI includes 0 |
| J. Cross-family knowledge transfer | **PARTIAL** | E231 method +0.244; E232 content 13/40 vs 1/40; E234 transfer null |
| K. Generalization to unfamiliar structures | **PARTIAL** | OAR3 2D; KSR-81R dynamic; no external family |
| L. Autonomous methodology improvement | **PARTIAL** | OAR scientist MAE 0.0137, ρ 0.976; not independently tested |
| M. Software-engineering self-improvement | **PARTIAL** | KSR-17 4/4 repo files; H05 not supported; KSR-18 is a benchmark |
| N. Independent adversarial evaluation | **PARTIAL** | internal audits + this audit; no unaffiliated evaluator |
| O. Unaffiliated external reproduction | **FAIL** | 0 across every bundle |
| P. Machine-verifiable public evidence | **PARTIAL** | seals/verifiers exist; public status surfaces stale until the Dec-13 archive |

## 6. The single most important unresolved limitation

**Third-order RSI has no demonstrated end-to-end capability effect.** The only robust
third-order result is process-level: Q1 converges the meta-policy faster and uses ~14% less
compute. The capability test was run on a family already at ~94% solve, where a 0.03 effect
has almost no room to appear; the observed effect is 0.0104. A larger n cannot cross the
preregistered SESOI. The next experiment must therefore **create headroom**, not add seeds.

The second limitation is **bounded invention**: OAR/KSR-81R invent inside finite substrates
(macros over a 10-op DSL; a structured micro-IR with four skeletons). No experiment has shown
invention of an atomic behaviour outside a supplied substrate, and HO-19 proves the DSL
hierarchy is closed. The strongest V8 claim must be scoped accordingly.

## 7. Exact next experiment (preregistered V8 protocol)

**RSI-SO-3R-H — third-order improvement under headroom.**

- **Hypothesis.** On a protected family with baseline solve in [0.40, 0.70], `Q1`
  (meta-meta) improves end-to-end solve over frozen `Q0` by ≥ **0.03** at ≤ **1.10×** total
  charged ops, with 0 OOD false positives.
- **Why this is the right test.** SO3's ceiling compressed the effect; a headroom family is
  the only way the preregistered SESOI can be met or falsified.
- **Design.** Same Q0/Q1 mechanism and arms as SO3, evaluated on a new protected family
  (deep compositional tasks, baseline ~0.5). Three partitions: curriculum, meta-validation,
  protected confirmatory. Fresh drand seeds drawn after freeze.
- **Power.** Pilot sd on the headroom family (expected larger than 0.0235); n chosen for 80%
  power at δ=0.03, one-sided paired t, α=0.05, Holm across the five contrasts. Minimum n=40.
- **Controls.** Frozen Q0; first-order P0; compute-matched non-recursive; random meta-meta;
  human-designed meta. All ops charged, including meta-probes.
- **Falsification.** If Q1 does not cross 0.03 (or the CI includes 0), verdict
  `THIRD_ORDER_NOT_ESTABLISHED_UNDER_HEADROOM` and the third-order gate is closed, not
  relabelled "partial".
- **Secondary.** Does Q1 improve the *quality of the meta-improver* (policy version and
  cold-start transfer) independently of the object library? Report both, but do not let the
  secondary rescue the primary.
- **Independence.** This is an internal replication with a new mechanism family; it is not an
  external replication and will be labelled as such.

## 8. What is not claimed

No AGI. No general intelligence. No third-order capability. No open-ended primitive invention
outside a supplied substrate. No external replication. No peer review. The public status is
unchanged.
