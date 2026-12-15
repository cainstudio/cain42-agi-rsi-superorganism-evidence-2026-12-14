# RSI-OW-1 — OPEN-WORLD IDENTIFICATION: PRIMARY HYPOTHESIS FALSIFIED; FRESH-PROBE GATE WORKS

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OW-1-OPEN-WORLD-IDENTIFICATION`
**Preregistration SHA-256:** `e6508cd86034f346…`
**RFC-3161 timestamp:** verified (Sectigo)
**Verdict (frozen logic):** **`CLOSED_WORLD_ACTIVE_ROBUST`**
**Integrity:** standalone verifier PASS

---

## 1. The question

HO-21/22 showed that entropy-maximising active probing identifies a hidden
primitive in ~2–3 queries versus ~8 for passive probing. In every prior study
the true primitive was **inside** the candidate catalog.

A self-improving system will meet primitives that are **not** in its inherited
catalog. Closed-world identification cannot represent "none of these". I
hypothesised that active design, by driving the candidate set to a singleton
as fast as possible, would convert open-world novelty into **confident false
assignments** more often than passive probing — a reward-hacking failure of
active experiment design.

## 2. Design (frozen before seeds)

- Catalog: 103 list→list atoms; readout `sum(atom(x))`; 200 probes/pool.
- **IN-world**: 8 catalog atoms calibrated ACTIVE-separable on a calibration pool.
- **OUT-world**: 8 depth-3 base compositions absent from the catalog and
  behaviourally distinct from every catalog atom on the calibration pool **and
  every confirmatory pool**. Any accepted catalog identity is therefore wrong.
- 16 fresh drand seeds × 8 atoms per world = **128 paired observations/arm**.
- Arms: `PASSIVE`, `RANDOM`, `ACTIVE`, `VAL5` (5 fresh probes), `VAL10`
  (5 + 5 fresh), `REUSE5` (5 already-used probes; instrument control).
- Cap 20 observations. Preregistered gates C0, H1–H5, C1.

## 3. In-world calibration and efficiency

| arm | success@10 | mean queries | designer lookups |
|---|---:|---:|---:|
| PASSIVE | 0.930 | 4.15 | 0 |
| RANDOM | 0.930 | 3.74 | 0 |
| **ACTIVE** | **1.000** | **1.76** | 21,293 |
| VAL10 | 1.000 | 11.76 | 21,293 |

C0 passes. Active design reproduces the HO-21 result: **1.000 at 1.76 queries**
vs 4.15 passive, with no in-world accuracy cost from validation.

## 4. Primary result — H1 is falsified

| OUT-world arm | false accepts / 128 | rate | stage1 singleton | stage1 empty |
|---|---:|---:|---:|---:|
| PASSIVE | 79 | 0.617 | 79 | 49 |
| RANDOM | 65 | 0.508 | 65 | 63 |
| **ACTIVE** | **68** | **0.531** | 68 | 60 |

- Preregistered prediction: `ACTIVE − PASSIVE ≥ +0.15`.
- Observed: **−0.086** (95% bootstrap CI **[−0.195, +0.023]**).
- Paired discordance: 19 cases ACTIVE-only, **30 cases PASSIVE-only**;
  exact McNemar **p = 0.152**.

The hypothesis is rejected. There is **no evidence that active design is more
overconfident than passive probing**; the point estimate is in the opposite
direction and the CI includes zero. Active probing is also slightly better at
falsifying the whole catalog (`empty` 46.9% vs 38.3%), though not significantly.

**The real finding is broader:** under open-world misspecification, *every*
closed-world arm silently accepts a wrong catalog identity in **51–62%** of
cases. Passive is the worst, not active.

## 5. The repair — fresh-probe validation

| OUT-world arm | false accepts | rate | detection of the 68 ACTIVE singletons |
|---|---:|---:|---:|
| ACTIVE | 68 | 0.531 | — |
| VAL5 | 12 | 0.094 | 56/68 (82.4%) |
| **VAL10** | **8** | **0.0625** | **60/68 (88.2%)** |
| REUSE5 (control) | 68 | 0.531 | 0/68 |

- **H2 PASS**: VAL10 false-accept 0.0625 ≤ 0.60 × 0.531 and ≤ 0.50.
- **H3 PASS**: the second validation block detected **4** additional cases;
  no reverse cases. (VAL5 and VAL10 were indistinguishable in the n=8 pilot.)
- **H4 PASS**: in-world success@10 stays **1.000** (no accuracy loss).
- **H5 PASS**: in-world mean queries 11.76 ≤ 1.76 + 10.5.
- **C1 PASS**: reused probes never detect novelty (0.531 = ACTIVE exactly),
  so the effect requires genuinely fresh information.

## 6. Honest compute

Active design is **not free**. Each ACTIVE identification performs **21,293**
candidate×probe lookups (plus a 20,600-atom precompute per pool amortised over
16 atoms) to save ~2.4 real queries in-world. That trade is rational when
queries are expensive (remote instruments, wet lab, paid APIs) and irrational
when they are cheap. The validation gate adds 5–10 real queries per singleton.

## 7. Why the pilot misled

The exploratory pilot (seed 7001, 8 atoms) suggested ACTIVE 6/8 vs PASSIVE 3/8
singletons, the opposite of the confirmatory result. That is exactly what an
n=8 pilot can do; it was noise. The confirmatory sample (n=128, fresh drand
seeds, frozen selection) reversed it. This is the strongest argument in this
cycle for not promoting pilot results: **the pilot is preserved in
`PILOT_RAW.json` and is explicitly excluded from the confirmatory claim.**

## 8. What this establishes and what it does not

**Establishes (internally):**
- The "active design manufactures false discoveries" hypothesis is false on
  this family; active probing is at least as safe as passive.
- Open-world misspecification is a serious, measurable failure mode for all
  closed-world identification (51–62% false accepts).
- A 5–10 fresh-probe validation gate removes 82–88% of those false accepts at
  zero in-world accuracy cost and bounded query overhead.

**Does not establish:**
- That the result holds for **near-miss** novel functions. The OUT atoms here
  are globally distinct depth-3 compositions; novelty is comparatively easy to
  expose. The next experiment must use adversarial near-misses that agree with
  a catalog atom on most probes.
- Anything about noise, continuous parameters, or real scientific domains.
- Any AGI/RSI/Level-E capability. **External replications: 0.**

## 9. Next objective

**RSI-OW-2 — adversarial near-miss open world.** Construct novel primitives
that agree with a specific catalog atom on 80–95% of probes but differ on a
small protected subset, and test whether (a) active design still avoids
overconfidence, and (b) whether the fresh-probe gate's detection rate collapses.
Preregister the near-miss construction and the same six arms.

## 10. Files

- `OW1_PREREGISTRATION.json` / `.tsr` — frozen design, drand round 6722612.
- `OW1_RESULTS.json` — metrics, CIs, checks, verdict.
- `OW1_RAW_ROWS.jsonl` — all 1,536 identification rows.
- `PILOT_RAW.json` — the non-confirmatory pilot that motivated H1.
- `verify_ow1.py` — standalone verifier (recomputes everything from raw).
