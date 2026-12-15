# RSI-BOUND-5 — detection-to-solve: witness synthesis solves declared bands and most tails

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BOUND-5-DETECT-SYNTH` · **Prereg SHA-256:** `cae5aa1b760fbb92…` (RFC-3161 frozen before test seeds)
**Verdict:** **`DETECTION_TO_SOLVE_SUPPORTED`** (scoped: bands + tail safety) — H1–H6 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 10,054,656**

---

## 1. Why this study

BOUND-4 detected declared divergences but did not solve them (the cover refits/abstains). This
study runs AUDIT-3 `MULTI` synthesis **after a cover detection** and measures the trade:
declared interior bands should become solvable; declared tails may be mis-synthesized as bands,
which is the safety guardrail.

## 2. Mechanism

```
cover = exact 4-label DP (prior B)
if cover detects:
    synth = MULTI
    commit the synthesized band if inferred; else fall back to the cover result
else: BOUND-4 silence path (synthesis / union refusal / base)
```

## 3. Design

12 fresh seeds; 4,032 tasks: declared bands (3), declared tails (9), held-out length/magnitude
bands (4 cells), union, coincident, head. **10,054,656 charged ops**, 0 model calls, 0 external.

## 4. Results

| group | DETECT_SYNTH solve | false | abstain | labels |
|---|---:|---:|---:|---:|
| **declared bands** | **1.0000** | 0 | 0 | 29.33 |
| **declared tails** | **0.7778** | **0** | 0.222 | 31.22 |
| held-out AXIS | 1.0000 | 0 | 0 | 31.75 |
| UNION | 0.0000 | **0** | 1.000 | 10.00 |
| COINCIDENT | 0.0000 | **1.000** | 0 | 23.00 |
| HEAD_ONLY | **1.0000** | 0 | 0 | 23.00 |

- **H1 ✅** declared bands solve 1.000, false 0.
- **H2 ✅** declared tails false 0 (the band synthesis was safe on all tails; 22.2 % abstain).
- **H3 ✅** held-out axis solve 1.000.
- **H4 ✅** union refused (false 0).
- **H5 ✅** head solve 1.000/false 0; coincident false 1.000 (f=0 boundary).
- **H6 ✅** labels: axis 31.75 ≤40; bands 29.33 ≤40.

**Scoped negative:** pooled declared solve is **0.833** (bands 1.000, tails 0.778), below the
original BOUND-5 objective of ≥0.90. The frozen gates covered band solve and tail safety, not
pooled tail solve. The 22.2 % tail abstentions are the next target.

## 5. What genuinely changed

1. **Detection-to-solve works for declared bands**: 0 → 1.000 solve at 29.33 labels, with no
   false commits.
2. **Tails are mostly solvable as bands** (0.778, 0 false); the band synthesis extends to the
   domain edge. The remaining 22.2 % abstain, so the pooled 0.90 objective is not met.
3. **Safety holds**: no tail false commits; union refused; head/coincident boundaries unchanged.
4. **The cost is explicit**: ~30 labels for declared solve versus 2.58 for detection only.

## 6. Limits

- Constructed OBS families; one host; one team; **0 external replications**.
- The verifier imports the frozen OBS/BOUND/AUDIT modules and independently reimplements the
  detection-to-solve logic; internal replay, not external replication.
- Pooled declared solve 0.833 < 0.90; the verdict is scoped to bands + tail safety.
- Head/coincident still pay 23 labels on cover silence; f=0 unchanged.

## 7. Next objective

**RSI-BOUND-6 — close the tail-abstention gap and gate the synthesis cost.** (a) Diagnose the
22.2 % tail abstentions (band boundary at the domain edge, axis cross-probe, or label budget) and
target pooled declared solve ≥0.90 at false ≤0.01. (b) Add a cost-aware gate so head/coincident
do not pay 23 labels when the cover is silent; head labels ≤6 while band solve ≥0.90. The f=0
boundary remains.

## 8. Evidence

`BOUND5_PREREGISTRATION.json` + `.tsq`/`.tsr` · `BOUND5_FREEZE.json` · `BOUND5_DEV.json` ·
`BOUND5_RESULTS.json` (4,032 rows × 6 arms) · `run_bound5.py` · `verify_bound5_offline.py` +
`VERIFY_LOG.txt` (**BOUND5 VERIFIED**) · Merkle manifest + internal Ed25519 signature ·
`SHA256SUMS.txt` · `PUBLICATION_LOG.json`. Mechanism: `cain/meta_evo_v10/tiered_cover.py`.
