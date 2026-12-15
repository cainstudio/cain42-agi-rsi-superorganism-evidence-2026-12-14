# RSI-TIER-1 — the cost-aware tier inherits the scaled search: held-out bands at 28.5 labels, declared path unchanged

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-TIER-1-SCALED-TIER` · **Prereg SHA-256:** `17f1bc710249ba12…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`TIER_SCALED_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 24,192 · Primitive applications: 9,472,896**

## 1. Why this study

BOUND-4 built a cost-aware tier: exact 4-label cover for declared families, witness synthesis on
cover silence. It used AUDIT-3's fixed-bound synthesis, paying **31.75 labels** on held-out
bands. AUDIT-4 showed the magnitude search range is a cost driver and cut 4–7 labels by scaling
to the witness. This study composes the two: does the scaled search transfer into the tier with
no change in solve, refusal or boundaries?

## 2. Mechanism — `cain/meta_evo_v10/tiered_scaled.py`

Identical tier logic and status mapping to BOUND-4:

```
exact 4-label cover -> detected? -> refit/abstain (declared path)
                    -> silent?   -> AUDIT-4 SCALED synthesis
                                    commit band | refuse union | commit base (head)
```

Only the synthesis call changes: `scaled_axis.evaluate(arm="SCALED")` instead of
`multi_axis.evaluate(arm="MULTI")`.

## 3. Design — frozen before test seeds

12 fresh drand seeds × 16 tasks × 21 families (14 declared OBS families, 4 held-out axis cells,
union, coincident, head-only) = 4,032 tasks. Arms: `TIER_FIXED`, `TIER_SCALED`, `COVER`,
`SYNTH_FIXED`, `SYNTH_SCALED`, `NORMAL`. Primary: held-out AXIS solve ≥ 0.95, false ≤ 0.05;
magnitude paired label reduction ≥ 2.5 (strict ≥ 90 %); declared path unchanged; union refused;
coincident/head boundaries.

## 4. Results

| group | TIER_FIXED solve / labels | **TIER_SCALED solve / labels** |
|---|---:|---:|
| held-out AXIS (4 cells) | 1.000 / 31.75 | **1.000 / 28.50** |
| declared nonempty | detect 1.000 / 2.583 | detect 1.000 / **2.583** |
| UNION | 0.000 / 10.0 | 0.000 / 10.0 |
| COINCIDENT | 0.000 / 23.0 | 0.000 / **25.0** |
| HEAD_ONLY | 1.000 / 23.0 | 1.000 / **25.0** |

Per axis cell (solve / labels): `LEN20_38` 1.000 / 23→23; `MAG20_38` 1.000 / **36→29**;
`LEN60_72` 1.000 / 29→29; `MAG60_72` 1.000 / **39→33**.

- **H1 ✅** TIER_SCALED AXIS 1.000, false 0/768 (CP95 0.0049).
- **H2 ✅** magnitude paired mean reduction **6.50 labels**, strictly lower on **100 %** of 384
  magnitude tasks.
- **H3 ✅** declared nonempty detect 1.000, labels **2.583 = COVER** (no synthesis), solve 0
  (detection only, as BOUND-4).
- **H4 ✅** UNION refused: solve 0, false 0; `COVER` alone false-commits 100 %.
- **H5 ✅** COINCIDENT false 1.000 (the f=0 boundary is unchanged).
- **H6 ✅** HEAD_ONLY solve 1.000, false 0.
- **H7 ✅** AXIS 28.5 ≤ 32; head 25 ≤ 26.

## 5. The trade-off, stated

Scaling the synthesis saves **7 / 6 labels** on the two magnitude cells and nothing on length
(length search is already 200). It costs **+2 labels on no-error tasks** (head/coincident 23→25)
because AUDIT-4's magnitude ladder extends to 257/513 and probes two more points before
concluding no witness. The no-error overhead is real and is the next target; it is not hidden.

## 6. What genuinely changed

1. **The scaled search composes into the tier with no change in solve, refusal or boundaries.**
   Held-out band solve stays 1.000/0 at 28.5 labels (was 31.75).
2. **The declared path is untouched at 2.583 labels** — synthesis runs only on cover silence.
3. **The no-error overhead is isolated (+2 labels)** — a concrete gating target rather than a
   vague efficiency claim.
4. **The union and coincidence boundaries survive the composition.**

## 7. Verification and compute

- Replay verifier: **4,032 rows / 24,192 arm-evaluations, 0 mismatches**. The tier mapping is
  independently reimplemented; the sealed components (cover DP, fixed synthesis, scaled
  synthesis) are imported read-only. Internal replay, not external replication.
- **9,472,896** charged primitive applications; 119.2 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 8. Limits

- Constructed OBS families; one host; one team; **0 external replications**.
- Declared families are detected, not solved (solve 0); this study does not change that.
- The no-error overhead (+2 labels) is a real cost; gating is not solved here.
- The tier uses prior B and the frozen OBS ontology; a different ontology could move costs.
- The f=0 boundary is unchanged; no observable method can solve it.

## 9. Architecture update

The tier now carries the scaled search:

```
declared: 4-label cover -> detect (2.583 labels)
undeclared: cover silence -> scaled witness synthesis (28.5 labels, 1.000 solve)
union: refuse; head: base commit; coincident: false (information boundary)
```

The cost-aware tier's headline is now **2.58 declared / 28.5 undeclared labels**, with an
explicit +2 no-error overhead.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 10. Exact next objective

**RSI-TIER-2 — no-error gating inside the scaled tier.** The +2-label overhead on head/coincident
is the measured target.

1. **Label-free gate:** use the cover's residual belief (or visible-support statistics) to decide
   whether the scaled synthesis audit is worth running; primary head/coincident labels ≤ 6 while
   band solve stays ≥ 0.90.
2. **Declared detection-to-solve:** after cover detection on a declared band/tail, use the
   witness synthesis to solve it (overlaps the concurrent BOUND-5 proposal; this study would
   isolate the tier composition and cost).
3. **Hard controls:** coincident unsolved, union refused, head correct, every gate audited for
   overlap with the observable ladders.
