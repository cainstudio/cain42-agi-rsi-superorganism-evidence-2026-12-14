# RSI-HO-18 — THE SYNERGY-SCREEN COST/ACCURACY FRONTIER

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-18-SCREEN-FRONTIER`
**Preregistration SHA-256:** `2c7eb56967901f05…`
**RFC-3161 timestamp:** verified
**Verdict:** **`CHEAP_SCREEN_SUPPORTED`** (config S3)

---

## 1. Question

HO-17 replaced the hand-authored lever bundle with an exhaustive 45-pair screen
and preserved 97.3 % of capability — at 21,493 measured ops per seed (~2.1× the
hand arm). A first attempt at a very cheap successive-halving screen failed to
identify the pair at all, so the real question is **where the accuracy/cost
frontier lies**, not whether "cheap" works.

## 2. Design (frozen before data)

Exhaustive pair screening at four resolutions, then the unchanged cold-start
loop (3 generations, all levers initially OFF) using each resolution's best
three pairs as bundles. 16 fresh seeds; evaluation on 12 disjoint held-out
composition pairs.

| Config | probes | budget |
|---|---:|---:|
| S1 | 2 | 300 |
| S2 | 4 | 850 |
| S3 | 6 | 850 |
| S4 | 12 | 850 (HO-17 reference) |

A_HAND (no screen) and D_NONE (no bundles) are controls.

## 3. Result — the frontier

| Config | pair accuracy | screen ops | cost vs S4 | held-out solve | capability vs hand |
|---|---:|---:|---:|---:|---:|
| S1 | 0.000 | 3,060 | 0.142 | 0.2656 | 0.352 |
| S2 | 0.250 | 7,271 | 0.338 | 0.4896 | 0.648 |
| **S3** | **0.875** | **10,486** | **0.488** | **0.7344** | **0.972** |
| S4 | 1.000 | 21,487 | 1.000 | 0.7812 | 1.034 |
| A_HAND | — | 0 | — | 0.7552 | 1.000 |
| D_NONE | — | 0 | — | 0.3646 | 0.483 |

**S3 satisfies all three preregistered conditions**: accuracy 14/16 ≥ 14/16,
cost 0.488 ≤ 0.50, capability 0.972 ≥ 0.70.

**Verdict: `CHEAP_SCREEN_SUPPORTED`.**

## 4. What this means

1. **The frontier has a knee at ~6 probes.** Below it the screen is noise: with
   2 probes / 300 ops the pair is never identified (accuracy 0.000) and the
   downstream loop collapses to 0.266 — *worse* than no screen at all (D_NONE
   0.365), because it proposes confidently wrong bundles.
2. **Half the screen cost is available for ~3 % capability.** S3 costs 10,486 ops
   instead of 21,487 and loses 0.047 held-out solve. Total compute for
   prior-free operation falls from **2.11×** the hand arm (HO-17) to **1.44×**.
3. **Accuracy translates monotonically into capability** (0.00 → 0.25 → 0.88 →
   1.00 accuracy maps to 0.27 → 0.49 → 0.73 → 0.78 solve). This is a clean
   dose–response and confirms the pair is the causal carrier.

## 5. Honest accounting

* The screen is still **not free**: prior removal costs 1.44× the hand-authored
  arm at equal capability. It is a *methodological* simplification, not a
  compute win.
* **Flagged candidates** (rejected by the independent evaluator on hidden data):
  1 in A_HAND, 1 in S3, 1 in S4, 0 in S2/D_NONE, 3 in S1. These are detection
  events, not accepted false solutions; the count is reported rather than
  asserting "zero false positives".
* 16 seeds; one constructed family; held-out means disjoint pairings of the same
  catalogues.

## 6. Relation to HO-15/16/17

The four studies now give a single coherent causal account:

| Result | Evidence |
|---|---|
| The composition pair is causal | ablation → 0.000 (HO-15) |
| Discovery is unreliable without a hand bundle | 9/24 vs 24/24 (HO-16) |
| A prior-free pair screen replaces the bundle | 0.973 capability (HO-17) |
| The screen's cost can be halved at the knee | 0.488 cost, 0.972 capability (HO-18) |

The remaining limitation is that the screen is **still 1.44× the hand arm** and
the family is self-constructed. Both are stated in the next objective.

## 7. Next objective — HO-19

1. **Amortize the screen across a stream.** The screen is paid once per
   deployment; measure the full-lifecycle ratio at N ∈ {1, 10, 100} tasks. If the
   prior-free mechanism is only viable for N ≥ some threshold, say so exactly.
2. **Cross-family generality.** Use one fixed S3 screen on a second family whose
   required pair is *different*. Acceptance: the same rule identifies the
   correct pair in ≥ 12/16 on the second family without being told which family
   it is. If it fails, the screen is family-specific and the system still needs
   to be told the problem type — a precise negative.

## 8. Evidence index

* `RSI_HO18_PREREGISTRATION.json` / `.tsr`
* `RSI_HO18_RESULTS.json` — all 96 arm-seed rows incl. screened pair and score
* `verify_ho18_offline.py`
* `cain/ho10_power/phase_ho18_screen_frontier.py`
