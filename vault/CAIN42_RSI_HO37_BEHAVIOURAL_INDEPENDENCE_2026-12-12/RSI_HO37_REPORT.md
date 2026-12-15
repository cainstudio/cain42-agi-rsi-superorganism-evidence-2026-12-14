# RSI-HO-37 — BEHAVIOURAL INDEPENDENCE: THE "ATTACK VOID" HYPOTHESIS FAILS ITS OWN TEST

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-37-BEHAVIOURAL-INDEPENDENCE`
**Preregistration SHA-256:** recorded in results (timestamped before analysis)
**RFC-3161 timestamp:** verified
**Verdict:** **`ADJACENCY_LEAKS`**
**Integrity:** results and exploratory addendum published; frozen verdict unchanged by the addendum

---

## 1. Hypothesis under test

HO-35/36 treated "seeds shifted by one" as a leakage threat and closed it with an
authority-signed allocation. But in this generator the task *function* is drawn
from the seed, so adjacent seeds may produce unrelated tasks — in which case the
attack is void and the trusted signer is unnecessary.

268 original seeds, three tasks each: `s`, `s+1` (adjacent), `s+100003` (far
baseline). Fingerprint = the true function's values on a fixed 20-input battery.

Preregistered: V1 adjacent collision ≤5 %; V2 the bootstrap CI of
`mean similarity(adjacent) − far` **within ±0.05**; V3 adjacent near-duplicate
rate (≥0.95) ≤5 %.

## 2. Frozen result

| Quantity | Value |
|---|---:|
| adjacent fingerprint collision rate | **1.12 %** |
| far fingerprint collision rate | **1.12 %** |
| mean similarity, adjacent | **0.2265** |
| mean similarity, far | **0.1804** |
| difference (95 % bootstrap CI) | **+0.0461 [+0.0129, +0.0797]** |
| adjacent near-duplicate rate (≥0.95) | 1.12 % |

* **V1 PASS** — adjacency does not create duplicates; collision rates are identical.
* **V2 FAIL** — the CI upper bound (0.0797) exceeds the preregistered 0.05.
* **V3 PASS**.
* **Verdict: `ADJACENCY_LEAKS`.**

## 3. An implementation error I caught before publishing

The first run computed V2 as `CI_upper ≥ −0.05`, the wrong direction, which
falsely returned PASS. The preregistered rule requires the whole CI inside
±0.05. I fixed the test to the frozen criterion and re-ran; the verdict above is
from the corrected implementation. Recording it because a verdict-changing bug
found after seeing the numbers must be disclosed, not quietly patched.

## 4. Exploratory addendum (labelled)

`RSI_HO37_ADDENDUM_PERMUTATION.json`:

* paired sign-permutation test, 20,000 shuffles: **p = 0.0085** two-sided;
* excluding the 3 collision pairs, the difference persists at **+0.0411**
  (adjacent 0.2177 vs far 0.1766).

So the small similarity advantage is statistically detectable and not merely an
artifact of identical pairs. It is nevertheless **~0.8 probe out of 20** — far
too small to call the attack "real leakage" and far too large to call it "void".

## 5. Honest interpretation

* **The attack-void hypothesis is not supported.** Adjacent seeds are slightly
  more behaviourally similar than far seeds.
* **The effect is small and its cause is unknown.** Collision rates are equal, so
  this is not duplication; it may be a property of the function space (collapsing
  reducers) rather than of seed adjacency, and 268 pairs is modest power.
* **The conservative default stands:** keep the authority-signed allocation. It
  costs nothing scientifically and does not depend on resolving this question.
* I decline to upgrade this into "adjacency leaks" as a strong claim; the frozen
  label is what the rule returns, not a licence to overstate.

## 6. Honest limits

* n = 268 pairs; similarities are discrete over 20 probes.
* Fingerprints cover only the true function on a fixed battery, not data draws.
* The generator's layout is a deterministic function of the seed; a different
  generator may behave differently.
* External replications: **0**.

## 7. Exact next objective — HO-38

**High-power, reducer-stratified replication.** 5,000 pairs; stratify the
similarity difference by reducer (11 levels) to test whether the effect is a
generator artifact of collapsing reducers rather than seed adjacency. Acceptance:
the difference survives stratification with a CI excluding zero **within at least
8 of 11 reducers**, or the effect is declared a reducible artifact and the
behavioural-independence route is dropped.

Only if adjacency is shown to be behaviourally inert at high power may the signed
allocation be retired.

## 8. Evidence index

* `RSI_HO37_PREREGISTRATION.json` / `.tsr`
* `RSI_HO37_RESULTS.json` — 268 pairs with per-pair similarities
* `RSI_HO37_ADDENDUM_PERMUTATION.json` — exploratory permutation test
* `cain/ho10_power/phase_ho37_behavioural_independence.py`
