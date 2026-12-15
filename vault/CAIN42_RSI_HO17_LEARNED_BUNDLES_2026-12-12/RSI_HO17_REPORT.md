# RSI-HO-17 — A PRIOR-FREE PAIRWISE SCREEN REPLACES THE HAND-AUTHORED BUNDLE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-17-LEARNED-BUNDLES`
**Preregistration SHA-256:** `570f76ba78249eee…`
**RFC-3161 timestamp:** verified
**Verdict:** **`LEARNED_BUNDLES_REPLACE_PRIOR`**
**Integrity:** standalone verifier PASS; screening compute corrected in an additive record.

---

## 1. The gap this closes

HO-16 showed that cold-start representation discovery collapses without the
hand-authored lever bundle (0.806 → 0.337), and diagnosed why: `beam` alone
solves 0.00 and `two_stage` alone 0.24, while the **pair** solves ~0.7. A greedy
policy over single-lever evidence cannot see a synergistic pair.

This study asks whether the hand prior can be replaced by an explicit,
prior-free search over the same primitive space: screen **all 45 lever pairs**
on a small dev probe set, propose the top pairs, then run the unchanged
cold-start loop.

## 2. Design (frozen before data)

16 fresh seeds. Screen: 12 dev probes, 850 ops/task, 45 pairs + baseline.
Adaptation: 3 generations from all-levers-OFF. Evaluation: 12 disjoint held-out
composition pairs.

| Arm | Proposal space |
|---|---|
| A_HAND | the original hand-authored bundle list |
| **L_PAIRSEARCH** | top-3 pairs by measured dev solve — **no human pair list** |
| L_RANDOMPAIR | 3 random pairs (control) |
| D_NONE | no bundles |

P1: held(L_PAIRSEARCH) ≥ 0.70·held(A_HAND).
P2: held(L_PAIRSEARCH) − held(L_RANDOMPAIR) ≥ +0.15.

## 3. Results

| Arm | held-out solve | beam rate | two-stage rate | meta ops | screen ops | total ops/seed |
|---|---:|---:|---:|---:|---:|---:|
| A_HAND | **0.7656** | 1.00 | 1.00 | 18,959 | 0 | ~22,750 |
| **L_PAIRSEARCH** | **0.7448** | 1.00 | 1.00 | 18,534 | **21,493** | ~44,000 |
| L_RANDOMPAIR | 0.3385 | 0.38 | 0.38 | 8,099 | 0 | ~13,000 |
| D_NONE | 0.3958 | 0.44 | 0.44 | 8,746 | 0 | ~14,000 |

* **Screen accuracy: the top-ranked pair was `{beam, two_stage}` in 16/16
  seeds** (0.833 dev solve vs 0.333 for the runner-up) — despite neither lever
  helping alone.
* P1 **PASS**: ratio 0.7448 / 0.7656 = **0.973**
* P2 **PASS**: L_PAIRSEARCH − L_RANDOMPAIR = **+0.406** (95 % CI +0.146 to +0.667)

**Verdict: `LEARNED_BUNDLES_REPLACE_PRIOR`.**

## 4. What this genuinely improves

The hand-authored bundle is a **human prior encoded in the proposal space**. A
generic 45-pair screen recovers the same synergistic pair in every seed and
preserves **97.3 %** of the hand-authored capability. The human pair list can be
removed from the architecture without material capability loss.

This is a real, if modest, architectural simplification: the system now finds
the representation pair from its own probe evidence rather than being handed it.

## 5. What it costs (corrected accounting)

The screening is **not free**: 21,493 measured ops per seed, roughly equal to the
meta-loop itself. Total cost is ~2.1× the hand-authored arm for the same
capability. This was omitted from the arm totals in the main results file and is
restored in `RSI_HO17_SCREEN_OPS.json` (additive; raw results unaltered).

So the correct claim is: **prior removal at equal capability for 2.1× compute.**
A cheaper screen (sequential elimination over pairs rather than exhaustive) is
the obvious next optimization and was **not** tested here.

## 6. Relation to HO-15/16

| Study | Claim | Status |
|---|---|---|
| HO-15 | cold-start loop discovers the representation | **qualified**: true with the hand bundle (24/24), partial without (9/24) |
| HO-16 | discovery depends on the hand bundle | supported, causal |
| **HO-17** | a generic pair screen replaces the hand bundle | **supported** at 0.973 capability, 2.1× compute |

The three together give a precise and honest picture: the *policy* over the
proposal space was the binding limitation, and an explicit pairwise synergy
search fixes it; what remains is the compute cost of that search.

## 7. Limitations

* Constructed family; held-out means disjoint *pairings* of the same catalogues.
* 16 seeds; the pair screen is deterministic per seed (no screening noise model).
* Exhaustive 45-pair screen only; no cheaper search was tested.
* External replication: **0**.

## 8. Evidence index

* `RSI_HO17_PREREGISTRATION.json` / `.tsr`
* `RSI_HO17_RESULTS.json` — raw rows incl. each seed's screened pair ranking
* `RSI_HO17_SCREEN_OPS.json` — measured screening cost (correction)
* `screen_ops_correction.py`, `verify_ho17_offline.py`
* `cain/ho10_power/phase_ho17_learned_bundles.py`
