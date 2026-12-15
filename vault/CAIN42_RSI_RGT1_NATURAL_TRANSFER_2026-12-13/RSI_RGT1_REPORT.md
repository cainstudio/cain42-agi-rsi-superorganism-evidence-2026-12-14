# RSI-RGT-1 — residual probe selection transfers to a natural DSL family

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-RGT-1-NATURAL-TRANSFER` · **Prereg SHA-256:** `d0a0c0e710a2d490…` (RFC-3161 verified, frozen before execution, drand-derived seeds)
**Verdict:** **`NATURAL_TRANSFER_SUPPORTED`** (T1 ✅ T2 ✅ T3 ✅ T4 ✅ T6 ✅; registered falsification target T5 ❌ as predicted) · **External replications: 0** · **Model calls: 0** · wall 319 s

## Why
RGD-3 (83b02eeb7) showed residual disagreement selection works on a **constructed** behaviour table
(HO-62 family C, synthetic length bands). Its stated next objective was transfer to a natural family,
where the version space is the real enumerator's and nothing about the error region is constructed.

## Setting
Family A (HO-22/29/55 generator: depth-4 chains over all ops and reducers, 2,411 atoms × 11 reducers,
real `attempt_dsl` search, budget 3,200). Full family-A tasks carry 23 labelled checks and produced
almost no wrong accepts in a pilot (no headroom), so the regime is **label-scarce**: each task keeps
K visible examples (K=2 primary, K=3 replication) and the labelled battery is the only deployed check.
400 fresh tasks per K, 4 replay search orders each. Wrong accept = search accepts a program that is
false on a held-out scoring set (ground + fresh inputs, disjoint from the selection pool).

## Result (total wrong accepts over 400 tasks × 4 orders; lower is better)
| arm | labels | K=2 wrong | K=2 solved | K=3 wrong | K=3 solved | selection ops/task |
|---|---:|---:|---:|---:|---:|---:|
| S8 | 8 | 456 | 730 | 390 | 760 | 0 |
| S8 + RAND8 | 16 | 192 | 850 | 181 | 854 | 0 |
| S8 + COMP8 (RESID's short/long mix, random within) | 16 | 178 | 857 | 162 | 863 | 0 |
| S8 + DISAG8 (unconditioned disagreement) | 16 | 153 | 883 | 123 | 884 | ~8.5–10.2k |
| **S8 + RESID8 (residual disagreement)** | 16 | **104** | **893** | **86** | **896** | ~5.5–5.6k |
| S8 + RAND24 | 32 | 60 | 902 | 57 | 899 | 0 |

* **T1 ✅** K2 RESID vs RAND8: 66/29 discordant tasks, p = 9.3e-5 (−46 % wrong accepts).
* **T2 ✅** vs unconditioned disagreement: 48/27, p = 0.010 — conditioning on the deployed battery matters here too.
* **T3 ✅** vs composition-matched random: 60/26, p = 1.6e-4 — instance-level ranking, not the short/long mix.
* **T4 ✅** no harm: RESID solves more (893 vs 850; 44/22, p = 0.005).
* **T6 ✅** K3 replication: 65/24, p = 8.1e-6; T2/T3 also hold at K3 (p = 0.011, 4.1e-5).
* **T5 ❌ (registered falsification target):** RGD-3's "beats twice the labels" does **not** transfer.
  32 random labels beat 16 selected ones at both K (14/45, 14/34 discordant).

## What this means
1. The RGD-3 mechanism is not an artifact of the constructed table: on a natural enumerator with
   real inputs, conditioning disagreement on the deployed battery roughly halves wrong accepts at a
   fixed label count, and beats both unconditioned disagreement and a composition-matched control.
2. Its value is narrower than RGD-3 suggested: **a selected label is worth less than two random
   labels** here. RGD-3's stronger claim was specific to the constructed regime.
3. **Compute:** selection costs ~5.5k function evaluations per task (one budgeted fit enumeration
   plus scoring) against ~7.2k replay ops per order. It buys labels and wrong accepts, not compute.

## Disclosures
* The regime (K=2/3, hidden checks removed) was chosen after a pilot showed no headroom on full
  tasks; COMP8 was added after the first pilot. Both disclosed in the prereg. Pilot seeds were
  non-sealed (1..40 and 1+7919·i); sealed seeds are drand-derived.
* The selector enumerates the same catalogue the replay search uses (different order); no truth
  labels are used beyond S8. Its advantage is specific to a search drawing from that version space.
* One family, one host, one team. The verifier is record-level (recomputes totals, tests, flags and
  verdict from 4,800 rows; checks label counts, selection-op accounting, the seed rule and the
  prereg binding); it does not re-run the search. External replications: 0.
* Concurrent work: another session is running RGD-4 (selection cost / sequential conditioning);
  RGT-1 does not overlap its arms.

## Next objective
Find the operating point where selection beats **compute-matched** random labelling: give RAND the
~5.5k selection ops as extra labels-equivalent search budget, or measure the exchange rate between a
label and an op; and test family B (budget 51,200), where the version space is larger.

## Evidence
`RSI_RGT1_PREREGISTRATION.json/.tsq/.tsr` · `RSI_RGT1_RESULTS.json` · `verify_rgt1_offline.py` (zero
CAIN imports; `VERIFY_LOG.txt`) · code `cain/rgt1/run.py`.
