# RSI-RGD-3 — residual disagreement selects the probes that matter, per task, without labels

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-RGD-3-PER-TASK-REGION` · **Prereg SHA-256:** `fc8cf0ee4528bc66…` (RFC-3161 verified, frozen before execution, fresh drand seeds)
**Verdict:** **`RESIDUAL_SELECTION_SUPPORTED`** (B1 ✅ B2 ✅ B4 ✅ B5 ✅) · **External replications: 0** · **Model calls: 0**

## Why
RGD-2: a population-level learned region added to the deployed short battery cuts real wrong
accepts when tasks share an error band, but in a MIXED population it was only marginally better than
random (p = 0.067), while a told per-task band was far better. HO-62 had shown that disagreement
selection over *all* version-space fits collapses onto short inputs and fails (1.8 %).

## Mechanism
For each task, take the search's version-space fits (agree on the visible checks), keep only those
that **also agree with the target on the 8 deployed short probes** (labels already known), and rank
every remaining unlabelled universe input — **length-blind, shorts included** — by the number of
distinct outputs those residual fits produce. Add the top 8. No extra labels; 16 probes total.

## Result (200 tasks per regime × 4 search orders; total wrong accepts, lower is better)
| arm (16 probes unless noted) | MIXED | MIDBAND | LONGBAND |
|---|---:|---:|---:|
| S8 + RAND8 | 389 | 259 | 596 |
| S8 + REGION8 (RGD-2 population learner) | 355 | 152 | 533 |
| S8 + BAND8 (told the task's band) | 300 | 186 | 532 |
| S8 + RAND24 (32 labels) | 312 | 128 | 523 |
| S8 + RESIDM8 (same composition as RESID, random) | 361 | 185 | 568 |
| S8 + RESIDB8 (inferred band, random within) | 337 | 146 | 575 |
| **S8 + RESID8 (residual ranking)** | **251** | **120** | **433** |
| S8 + RESIDNS8 (same, shorts excluded — a length hint) | 245 | 110 | 434 |

* **B1 ✅** MIXED RESID vs REGION 50/6, p = 5.1e-10. **B2 ✅** vs RAND 65/8, p = 1.6e-12.
* **B4 ✅** 251 ≤ 1.15 × 300 (it beats the told band). **B5 ✅** vs composition-matched random 51/8, p = 4.5e-9.
* Beats the told band in every regime: 44/18, 49/13, 57/15 discordant tasks.
* **D1 (my prediction was wrong):** I predicted RESID ≈ 32 random labels. It is *better* in MIXED
  (39/14, p = 4.0e-4) and LONGBAND (50/14, p = 3.5e-6); parity in MIDBAND (33/31).
* **D2:** the length-blind version matches the short-excluded version (MIXED 5/4); without being told,
  it adds only ~1.6 extra short probes. HO-62's collapse onto shorts does not happen once ranking is
  conditioned on the deployed battery.
* **D3:** band choice is weak (inference accuracy 0.68 / 0.95 / 0.33; RESIDB ≈ REGION). The gain is
  **instance-level selection**, not band inference.

## What this means
1. **Conditioning on the deployed battery fixes disagreement selection.** HO-62's selector failed
   because unconditioned disagreement concentrates on inputs the existing battery already covers;
   ranking over the *residual* version space finds the inputs that separate the candidates that
   would actually be accepted.
2. **It is worth more than labels.** At 16 labels it beats 32 random labels in two of three regimes.
3. **It costs compute.** Selection costs 4,018–7,927 ops per task (one budgeted search, the short
   filter and the scoring) against 16–32 label-ops for a fixed battery (≈250–500×). Consistent with
   HO-63: this mechanism saves **labels and wrong accepts**, not compute. Whether it pays depends on
   the price of a label and of a wrong accept.
4. The RGD line now reads: population band learning (RGD-1/2) → per-task residual selection (RGD-3),
   each step tested against the previous mechanism, random, a compute/label-rich control and the told
   oracle.

## Disclosures
* The selector searches the same version space the replay search draws from (different order). That
  is what active probe selection is — no truth labels are used — but its advantage is specific to a
  search whose accepted programs come from that version space.
* Constructed family-C table and regimes (HO-62 precompute); length bins/bands are a construction;
  one host, one team; wall 365 s + precompute. The primary arm was changed after pilot 1 from
  "non-short only" to length-blind, and RAND24 was added — both disclosed in the prereg.
* The verifier is record-level: it recomputes every total, test, band accuracy, flag and the verdict
  from 4,800 rows and checks label counts and selection-op accounting; it cannot regenerate the
  behaviour table. External replications: 0.

## Next objective
**Transfer and cost:** (a) test residual selection on a natural family (HO-55 family A/B generators,
not the constructed table) where the version space is sampled by the real synthesizer; (b) a cheap
variant (early-stopped fit collection, as HO-63) to find the compute at which residual selection
still beats RAND24 — the operating point where it pays in compute, not only labels.

## Evidence
`RSI_RGD3_PREREGISTRATION.json/.tsq/.tsr` · `RSI_RGD3_RESULTS.json` · `verify_rgd3_offline.py` (zero CAIN
imports; `VERIFY_LOG.txt` ALL PASS) · code `cain/rgd3/run.py` (+ `cain/rgd2/run.py`, `cain/rgd1/run.py`).
