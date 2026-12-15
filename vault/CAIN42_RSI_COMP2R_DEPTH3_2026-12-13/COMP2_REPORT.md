# RSI-COMP-2 — composition-exposing discovery and the architecture decision

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**Study:** `RSI-COMP-2-DEPTH3` · **Prereg SHA-256:** `c6c3849f71f94f41…` (RFC-3161 frozen after dev, before held-out)
**Verdict:** **`STATIC_ALL_LEVER_STRONGEST`** — H2 ❌ (all-10 recovery, cost), H2b ✅ (not an advantage)
**External replications:** 0 · **Model calls:** 0

## 1. COMP-2 forensic baseline (starting boundary)

**COMP-1 (`5bc66075f`).** `RSI-COMP-1` verdict `NOT_SUPPORTED`: on 8 protected unseen
domains, ALL10 0.9479 vs LODO 0.8594 vs FWD 0.8594. The forward rule could not recover
`el_three_stage_pipeline_synth` because the four LODO dev domains assigned it **0.0000**
marginal gain (`COMP1_DIAG.json`); H1/H2/H4 failed, H3/H5 passed. The diagnosis: the
discovery set, not the selector, was the bottleneck. The dev stage was non-sealed and
disclosed; the confirm was sealed after it.

**Gate-K / V8 forensic (`94ce6b3c2`).** `RSI-V8-GATE-K` verdict `FAMILY_SPECIFIC`: the
SO-4 successor 0.7431 vs predecessor 0.7569 on 12 deterministic unseen families;
`NO_V5` tied 12/12; compute control 0.7639. The V8 gate assessment records third-order
RSI as FAIL (both SO-3 variants negative and adequately powered) and external
reproduction as BLOCKED (0).

**Discrepancies recorded, not repaired.** (i) Two "RSI-SO-2" and two "RSI-SO-3" studies
exist; COMP-2 cites by path. (ii) The 12-12 `GATE_ASSESSMENT.md` says SO-3 was "not
executed" in one place; `DEVIATIONS.json` D3 and `RSI_SO3_RESULTS.json` show it ran and
failed. (iii) COMP-1's dev stage is non-sealed by design; COMP-2 keeps its own dev stage
non-sealed and freezes only the held-out salt.

## 2. Composition-exposing family specification

The engine's `el_three_stage_pipeline_synth` adds exactly eight depth-3 recipes. Three are
verified **unreachable** by the depth-1/2 paths (probe and dev ablation):

| recipe | group | without the lever | with the lever |
|---|---|---|---|
| `d3_absmax_d2 = abs_max(diff1(diff1(x)))` | depth-3 | fail | solve |
| `d3_signchg_nz_d1 = sign_changes(nz(diff1(x)))` | depth-3 | fail | solve |
| `d3_tv_absx0 = sum(abs_diff1(x)) + abs(x[0])` | depth-3 | fail | solve |
| `d2_max_diff1 = max(diff1(x))` | depth-2 control | solve (NO3) | solve |
| `d2_sum_prefix = sum(prefix_sum(x))` | depth-2 control | solve (NO3) | solve |
| `d1_max = max(x)` | depth-1 control | solve | solve |
| `random` labels | negative control | never | never |

Task inputs: sequential int lists, train/test lengths 6-12, hidden 8-16, the standard
7 adversarial inputs. Budget 1000 ops, fixed per-task search RNG. A task instance is
`(recipe, seed)`; dev = seeds 9201-9203; held-out = 12 fresh beacon seeds.

**Validity established on dev (non-sealed):**

| bundle | d3 | d2 | d1 | rand |
|---|---:|---:|---:|---:|
| ALL10 | 1.00 | 1.00 | 1.00 | 0.00 |
| `{three_stage}` only | **1.00** | 0.00 | 0.00 | 0.00 |
| ALL10 − three_stage | **0.00** | 1.00 | 1.00 | 0.00 |
| COMP-1 LODO (5) | 0.00 | 0.83 | 0.67 | 0.00 |

The three-stage lever is **causally necessary and sufficient** for the depth-3 subset
(removal drops d3 by 1.00) and is **not a general solver** (it does not solve the depth-2/1
controls). This satisfies Phase B's causal requirement.

## 3. Development-salt forward selection

LODO on the dev family (leave-one-out delta < −0.02) = `{io_signature_prior,
stage1_beam_abstraction, three_stage_pipeline_synth, two_stage_compositional_synth}`.

* **FWD from LODO:** adds `fail_fast` (gain +0.50); final bundle 5 levers; **11 candidate
  evaluations** (units), 1 forward step.
* **FWD from empty:** adds `three_stage` (+0.25), then `two_stage` (+0.25); final bundle
  `{three_stage, two_stage}`; **27 units**. It cannot add `beam` profitably alone — a
  genuine complementarity trap — and stops at 2 levers.

## 4. Frozen held-out confirmation (12 fresh seeds, 120 rows)

Frozen manifest: `FROZEN_HELDOUT_MANIFEST.json`, family-spec SHA-256 `b8844e1508cc2bd2…`.
No tuning after exposure.

| arm | levers | d3 solve | d2 solve | mean ops |
|---|---:|---:|---:|---:|
| **ALL10 (static)** | 10 | **1.000** | **1.000** | **767.2** |
| FWD from LODO | 5 | 1.000 | 1.000 | 908.2 |
| FWD from empty | 2 | 1.000 | 0.000 | 880.9 |
| LODO | 4 | 1.000 | 0.000 | 984.1 |
| ONLY3 | 1 | 1.000 | 0.000 | 823.7 |
| NO3 | 9 | 0.028 | 1.000 | 756.7 |
| RAND (5) | 5 | 0.000 | 0.000 | 500.0 |
| DEPTH2_ONLY | 2 | 0.000 | 0.000 | 940.0 |
| CM (nonrecursive) | 0 | 0.000 | — | 5,135.1 |

**Strict recovery of the FWD bundle** (removal drops d3 ≥0.02 or raises ops ≥10% at equal
solve): only `el_three_stage_pipeline_synth` is recovered (Δd3 = −1.00). `fail_fast`
(ops ratio 1.084), `io_signature_prior` (1.037), `beam` (0.723), and `two_stage` (0.729)
are **not** strictly recovered.

**H2 (mission prediction): ❌.**
* all 10 levers in the final bundle: **false** (5/10);
* every lever strictly recovered: **false** (1/5);
* cost ≤ 6 units: **false** (11);
* depth-3 solve ≥ 0.90: **true**.
**H2b (exploratory): ✅** FWD reaches the ALL10 depth-3 ceiling with 5 levers — but at
**+18.4 % ops** (908.2 vs 767.2), and it is not an advantage under the mission's rule that
merely matching static does not demonstrate recursive value.

## 5. Architecture decision — Outcome B

Static ALL10 and FWD both solve the depth-3 and depth-2 subsets completely. Static ALL10
uses **10 levers and 767.2 ops**; FWD uses **5 levers and 908.2 ops**; FWD-from-empty
solves only depth-3; NO3 solves only depth-2. Static all-lever is the only arm that is
both complete and lowest-cost among complete arms, and it pays no selection cost.

> **Static all-lever execution is the strongest demonstrated architecture in this
> experimental family. Recursive selection has no demonstrated value under the tested
> conditions.**

The composition-exposing family *does* let forward selection recover the depth-3
complement (H2's solve clause), which COMP-1 could not. But recovery is not the same as an
advantage: the selector recovers one causally necessary lever, cannot recover the other
nine causally, costs 11 evaluations, and its bundle is 18 % more expensive than static.
H2 fails exactly as preregistered; H2b is reported and explicitly not counted as a win.

## 6. Parallel priority — primitive invention: NOT TESTED

The COMP-2 lever is a fixed catalog member, not a new primitive. A genuine invention claim
requires a capability-gap analysis, an operationally new primitive, a redundancy test
against equivalent catalog combinations, and held-out evaluation. Improvising that after
the COMP-2 result would be post-hoc. Status: **NOT_TESTED** in this cycle. The closest
existing evidence is KSR-116K (narrow positive: +0.0775/+0.0783 vs the original rule;
−0.0085 vs an informed Bayes baseline) and KSR-116 (negative on cumulative discovery).

## 7. Parallel priority — third-order RSI: FAIL (existing evidence, not rerun)

No new third-order run was performed. The existing, adequately powered tests are negative:
Level-3 Q1−Q0 **+0.0104**, 95 % CI [−0.002, +0.023], Holm p=0.076; adaptive trigger
0.8712/0.8788 vs best fixed 0.8788/0.8939 at **3.6-3.8×** compute. Both CIs exclude the
0.03 SESOI. Status: **FAIL**. A rerun of the same mechanism cannot reverse it.

## 8. Reproduction package

* Zero-CAIN statistics verifier: `python3 verify_comp2_offline.py` (recomputes every arm
  mean, the frozen seed/bundle manifest, the H2/H2b flags and the verdict; `VERIFY_LOG.txt`
  PASS).
* Engine rerun (internal, requires the CAIN tree): `python3 cain/meta_evo_v10/comp2_depth3.py dev`
  then `... run` (the dev stage is deterministic; the held-out seeds are in the prereg).
* Raw rows: `COMP2_RESULTS.json` (120), dev: `COMP2_DEV.json`, frozen manifest:
  `FROZEN_HELDOUT_MANIFEST.json`.
* This is an internal rerun/offline verification, **not** an unaffiliated external
  replication. External replications: **0**.

## 9. Evidence ledger

| item | state |
|---|---|
| COMP-2 forensic baseline | PASS (COMP-1 + Gate-K reconstructed; discrepancies recorded) |
| Composition-exposing family validity | PASS (3stage necessary and sufficient on d3; controls separate) |
| Development-salt results | PASS (non-sealed, disclosed) |
| Frozen held-out manifest | PASS (`b8844e1508cc2bd2…`) |
| H2 all-10 recovery at ≤6 units | **FAIL** (5/10 recovered nominally, 1/5 strictly; 11 units) |
| H2b ceiling with fewer levers | PASS but **not an advantage** (+18.4 % ops) |
| Static vs recursive architecture | **Outcome B: static all-lever strongest** |
| Primitive invention | NOT_TESTED |
| Third-order RSI | FAIL (existing adequately powered negative) |
| Independent external reproduction | BLOCKED (0) |

## 10. Public disclosure draft

> On a newly constructed family where three task classes require genuine depth-3
> composition (verified by ablation: removing the three-stage lever drops depth-3 solve
> from 1.00 to 0.00), forward selection recovered the three-stage lever and matched the
> static all-lever ceiling on the depth-3 subset. It did **not** recover all ten levers
> causally (only one of its five chosen levers passed the held-out ablation), exceeded the
> six-unit budget (11 candidate evaluations), and used 18 % more operations than static
> all-lever execution. Static all-lever execution remains the strongest demonstrated
> architecture in this family; recursive selection has no demonstrated advantage under
> these conditions. The result is internal, constructed-family evidence with zero external
> replications; it does not promote AGI, RSI, or Level E.

## Final mission answer

**Static all-lever execution remains the strongest demonstrated architecture in this
family. Recursive forward selection can recover the depth-3 complement when the discovery
set exposes it, but it does not recover all ten levers causally, exceeds the preregistered
six-unit budget, and does not beat static all-lever execution on capability or cost.**
