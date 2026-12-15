# RSI-HO-15 — COLD-START DISCOVERY OF A REPRESENTATION LEVER (downgraded by HO-16)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-15-META-DISCOVERS-REPRESENTATION`
**Preregistration SHA-256:** `a16331863c79a6dd…`
**Verdict as preregistered:** `META_DISCOVERS_REPRESENTATION`
**Status after adversarial follow-up (HO-16):** **QUALIFIED — the effect is
largely attributable to a hand-authored lever bundle.** Read §5 before citing §3.

---

## 1. Question

The concurrent composition study showed that the lever pair
`{el_stage1_beam_abstraction, el_two_stage_compositional_synth}` lifts two-stage
composition solve from 0.000 to ~0.615. It *hand-set* those levers.

The recursive-self-improvement question is whether the cold-start meta-loop,
with **every lever OFF**, can discover that representation from task evidence
alone. If yes, the system autonomously discovers a mechanism it was not given.
If no, representation discovery remains a human prior.

## 2. Design (frozen before data)

24 fresh seeds. Adaptation on 12 dev composition probes; evaluation on 12
**disjoint held-out composition pairs** never used for adaptation.

| Arm | Mechanism |
|---|---|
| A_DISCOVER | all levers OFF, 3 generations of the L4 meta-loop |
| B_PAIR | both levers pre-enabled, 0 generations (upper bound) |
| B_BEAM | beam only |
| B_TWOSTAGE | two-stage only |
| C_ABLATED | exactly A, but the two-stage lever removed from the catalogue in-process |
| CM | compute-matched nonrecursive control (760 ops/task) |

H1: held(A) ≥ 0.70·held(B_PAIR). H2: held(A) − held(C) ≥ +0.15. H3: both levers
active in ≥70 % of A seeds. H4: held(A) − held(CM) ≥ +0.05.

## 3. Results (as preregistered)

| Arm | held-out solve | eval ops | meta ops | beam rate | two-stage rate |
|---|---:|---:|---:|---:|---:|
| **A_DISCOVER** | **0.8750** | 3,794 | 19,063 | 1.00 | 1.00 |
| B_PAIR | 0.7778 | 5,694 | 0 | 1.00 | 1.00 |
| B_BEAM | 0.0000 | 216 | 0 | 1.00 | — |
| B_TWOSTAGE | 0.2396 | 723 | 0 | — | 1.00 |
| **C_ABLATED** | **0.0000** | 1,008 | 10,047 | 0.00 | 0.00 |
| CM | 0.4757 | 6,844 | 0 | — | — |

* H1 **PASS**: ratio A/B_PAIR = **1.125**
* H2 **PASS**: A − C = **+0.875** (95 % CI +0.812 to +0.938)
* H3 **PASS**: both levers active in **24/24** seeds
* H4 **PASS**: A − CM = **+0.399** (95 % CI +0.304 to +0.494)

Taken at face value: the cold-start loop discovered the representation, the
ablation is causal (removing the lever → 0.000), and the discovered mechanism
beats the compute-matched nonrecursive control by +0.399 on unseen pairs.

## 4. Immediate adversarial test (HO-16)

The pair used by A is also **one entry in the hand-authored
`AGNOSTIC_SYNERGY_BUNDLES` list**. So the loop may simply have selected a
pre-packaged bundle a human wrote down.

RSI-HO-16 re-ran the same design with the bundle list **cleared**, leaving only
the generic arity-2/3 and singleton proposals:

| Arm | held-out solve | beam rate | two-stage rate |
|---|---:|---:|---:|
| A_CONTROL (bundles) | 0.8056 | 1.00 | 1.00 |
| **D_NO_BUNDLES** | **0.3368** | **0.38** | **0.38** |
| C_ABLATED | 0.0000 | 0.00 | 0.00 |

Verdict: **`DISCOVERY_DEPENDS_ON_HAND_BUNDLE`** (R1 ratio 0.418 < 0.70).

## 5. Correct interpretation

The honest, downgraded claim is:

> The cold-start meta-loop **can** discover the composition representation, but
> only in **38 % of runs** when it must assemble the pair from primitive
> proposals. With a hand-authored two-lever bundle on the menu it succeeds in
> **100 %** of runs. The difference (0.806 vs 0.337 held-out) is the measured
> contribution of the human prior.

This is **menu selection with partial discovery**, not autonomous mechanism
invention. It is still a real result — partial discovery at 0.337 against a
causal floor of 0.000 — but it does not support "CAIN-42 invents its own
representations".

## 6. Why this matters for the programme

The binding limitation is now precise and measurable: **the proposal space is
hand-authored**. Discovery quality is bounded by which multi-lever bundles a
human wrote into `AGNOSTIC_SYNERGY_BUNDLES`. The exact next objective is
therefore to replace the hand-authored bundle list with a *learned* bundle
generator (see HO-16 §6), and to measure whether learned bundles reach the
hand-authored success rate without the human prior.

## 7. Limitations

* Held-out means disjoint *pairings* of the same primitive catalogues, not
  unseen primitives.
* 24 seeds; the family is constructed by the same programme (see the standing
  "no external task generator" limitation).
* Discovery is not free: A spends ~19 k meta ops per seed before evaluation.
* External replication: **0**.

## 8. Measured compute

| Arm | runs | meta ops (mean/seed) | eval ops (mean/seed) |
|---|---:|---:|---:|
| A / C | 48 | 19,063 / 10,047 | ~3,800 / ~1,000 |
| B_* / CM | 72 | 0 | 216–6,844 |

## 9. Evidence index

* `RSI_HO15_PREREGISTRATION.json` / `.tsr`
* `RSI_HO15_RESULTS.json` — all raw rows and lever sets
* `cain/ho10_power/phase_ho15_discovery.py`
* `CAIN42_RSI_HO16_BUNDLE_ABLATION_2026-12-12/` — the falsification
