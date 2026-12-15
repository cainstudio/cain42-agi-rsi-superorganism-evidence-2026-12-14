# RSI-HO-55 — online self-repair transfers to fresh tasks and to a second family

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-HO-55-FRESH-TRANSFER` · **Prereg SHA-256:** `62d8439ada74ab0f…` (RFC-3161 verified, frozen before execution)
**Verdict:** **`TRANSFER_SUPPORTED` · `CONTENT_SPECIFIC`** (R1 ✅ R2 ✅ R3 ✅ R4 ✅) · **External replications: 0**

## Why
HO-53/54 showed the effect on **one** fixed set of 96 family-B tasks. HO-55 asks whether it survives
**new tasks** (fresh drand-beacon seeds) and **a different family**.

## Pilot disclosure (before freezing; non-sealed seeds 1..12, BASE only)
A new family C was tried in **two** vocabularies; both had **0/24 accepted-but-wrong programs**, i.e.
nothing for self-repair to fix. A test there would be vacuous, so C was abandoned without further
tuning and the pre-existing **family A** (HO-22/29 generator, budget 3,200, 3/24 accepted-but-wrong)
was used instead. Full record: `RSI_HO55_PILOT.txt`. Hypotheses and thresholds were not changed.
This means the claim is scoped to families **where the base acceptance battery is fallible**.

## Result (stream of 96 tasks per family, arms BASE / ONLINE / RANDACC)
| family | BASE 2nd half | ONLINE 2nd half | RANDACC 2nd half | ONLINE−BASE (CI) | ONLINE−RANDACC | ops | harvested |
|---|---:|---:|---:|---|---:|---:|---:|
| B (fresh tasks) | 0.854 | **0.958** | 0.875 | **+0.104** [0.021, 0.188] | +0.083 | 1.065× | 41 |
| A (other family) | 0.417 | **0.500** | 0.417 | **+0.083** [0.021, 0.167] | +0.083 | 1.078× | 39 |

* **R1 ✅** fresh family-B tasks: +10.4 pp, CI excludes 0.
* **R2 ✅** family A: +8.3 pp, CI excludes 0.
* **R3 ✅** pooled ONLINE − volume-matched random: **+0.083**, CI **[0.031, 0.146]**.
* **R4 ✅** cost 1.065× / 1.078×.

My preregistered prediction expected R2 might fail for lack of harvest; it passed.

## What this establishes
The online self-repair mechanism — an evaluator that adds its own detected counterexamples to its
acceptance battery — now has: a positive result (HO-53), robustness to order with a content control
(HO-54), and transfer to fresh tasks and a second family with the same control (HO-55). On family A,
volume-matched random inputs add **exactly nothing** (0.417 → 0.417), so the gain there is entirely
the counterexample content.

## Honest weaknesses
* Both CI lower bounds are **0.021 ≈ one task in 48**. The effect is consistent across three studies,
  but each single study is only modestly powered.
* Scoped to families with a fallible base battery; on two piloted vocabularies the battery was already
  exact and there was nothing to repair.
* Delayed ground-truth feedback is assumed throughout.
* First-order self-repair of one component (the acceptance battery). The system did not redesign its
  own search or improvement process; this is **not** strong RSI. Status unchanged.
* Same team, same host; **external replications: 0**.

## Compute
52.6 s wall (2 processes, one per family; streams are order-dependent); 576 runs; ops ≤ 1.08×.

## Next objective — HO-56 (second order)
The open question is whether self-repair **compounds**: does a battery learned on one family give a
head start on another family (cross-family carry-over), and does an evaluator that also learns *which*
harvested inputs to keep (pruning by later usefulness) beat keep-everything at a fixed memory cap?
Preregister: carry-over arm vs empty-start arm on family A after a family-B stream; pruned vs unpruned
at cap 40.

## Evidence
`RSI_HO55_PREREGISTRATION.json/.tsq/.tsr` · `RSI_HO55_PILOT.txt` · `RSI_HO55_RESULTS.json` (576 rows) ·
`verify_ho55_offline.py` (zero CAIN imports, PASS) · `VERIFY_LOG.txt` · code
`cain/ho10_power/phase_ho55_fresh_transfer.py`, `family_a.py`, `family_c.py` (abandoned family, kept as record)
