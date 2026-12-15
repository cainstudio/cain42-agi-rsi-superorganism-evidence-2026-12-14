# RSI-BOUND-4 — cost-aware tier: 4-label cover first, witness synthesis on cover silence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BOUND-4-TIERED-COVER` · **Prereg SHA-256:** `a2b7e7acf573843b…` (RFC-3161 frozen before test seeds)
**Verdict:** **`TIERED_COVER_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 7,141,248**

---

## 1. Why this study

BOUND-3 proved the declared ontology needs **4 labels** to certify no-error; AUDIT-3 showed the
audit witness constructs length and magnitude bands at **19–35 labels**. The next capability is a
**cost-aware tier**: use the 4-label cover for declared families, and invoke synthesis only when
the cover is silent.

## 2. Mechanism

```
cover = exact 4-label DP (prior B)
if cover detects: return its refit/abstain result
else: multi_axis.MULTI synthesis
      commit_inferred -> commit the band
      axis_ambiguous / refuse -> abstain (out-of-class union)
      no_witness -> commit base (head-only; coincident remains false)
```

Both tiers are charged; no work is hidden behind a nominal label count.

## 3. Design

12 fresh drand seeds; 4,032 tasks: 14 declared OBS families, 4 held-out axis cells
(`LEN20_38`, `MAG20_38`, `LEN60_72`, `MAG60_72`), `UNION20_38`, `COINCIDENT`, `HEAD_ONLY`.
Arms: `TIER`, `COVER`, `SYNTH`, `REFUSE`, `NORMAL`. **7,141,248 charged ops**, 0 model calls,
0 external replications.

## 4. Results

| group | TIER solve | TIER false | TIER labels | COVER labels | SYNTH labels |
|---|---:|---:|---:|---:|---:|
| **held-out AXIS** | **1.0000** | **0** | 31.75 | 4.00 | 27.75 |
| declared nonempty | 0.0000 (detect 1.000) | 0 | **2.58** | 2.58 | 28.17 |
| UNION | 0.0000 | 0 | 10.00 | 4.00 | 6.00 |
| COINCIDENT | 0.0000 | **1.000** | 23.00 | 4.00 | 19.00 |
| HEAD_ONLY | **1.0000** | 0 | 23.00 | 4.00 | 19.00 |

- **H1 ✅** held-out bands solve 1.000, false 0 (CP95 upper 0.0049).
- **H2 ✅** declared nonempty detection 1.000, false 0 at **2.58 labels** — the cover path is
  unchanged.
- **H3 ✅** out-of-class UNION refused (solve 0, false 0); the cover alone false-commits 100 %.
- **H4 ✅** HEAD_ONLY solve 1.000, false 0.
- **H5 ✅** COINCIDENT false 1.000 (the f=0 boundary is unchanged).
- **H6 ✅** axis labels 31.75 ≤ 40; declared labels 2.58 ≤ 5.
- **H7 ✅** declared labels equal the cover (no synthesis on declared).

Per axis `TIER`: length 20–38 and magnitude 20–38 and both 60–72 cells all solve 1.000.

## 5. What genuinely changed — and the costs

1. **The tier solves the undeclared bands** (both axes, both ranges) at 1.000 with 0 false, while
   keeping the declared cover at 2.58 labels. This is the BOUND-2/3 + AUDIT-2/3 integration.
2. **Out-of-class unions are refused**, not mis-synthesized; the cover alone false-commits 100 %.
3. **Declared families are detected, not solved.** The cover path refits/abstains on these OBS
   tasks (solve 0); the tier's declared claim is detection only. The next improvement is to use
   synthesis after detection on declared bands, not only after silence.
4. **Head and coincident pay 23 labels** — the synthesis audit runs on cover silence and cannot
   distinguish head from coincidence. The tier is cost-aware for declared families, not for
   no-error/coincident tasks.

## 6. Honest limits

- Constructed OBS families; one host; one team; **0 external replications**.
- The verifier imports the frozen OBS/BOUND/AUDIT modules and independently reimplements the tier
  logic; internal replay, not external replication.
- Declared solve is 0; only detection is claimed there.
- Head/coincident synthesis cost (23 labels) is a real overhead; a gating signal is not available.
- The f=0 boundary is unchanged.

## 7. Architecture update and next objective

The synthesis object now has a **cost-aware tier**:

```
declared divergence: 4-label cover -> detect/refit (2.58 labels)
undeclared band: cover silence -> witness synthesis (31.75 labels, 1.000 solve)
union: synthesis refuses (0 false)
head/coincident: base commit (head correct; coincident unsolvable)
```

**RSI-BOUND-5 — detection-to-solve and synthesis gating.** (a) After cover detection on a
declared band/tail, use the witness synthesis to **solve** it, not merely abstain; primary
declared solve ≥ 0.90 at false ≤ 0.01 and labels ≤ 20. (b) Add a cost-aware gate for head/
coincident: only run synthesis when the cover’s residual belief or the visible support suggests a
band; primary head labels ≤ 6 while band solve stays ≥ 0.90. The f=0 boundary remains.

## 8. Evidence

`BOUND4_PREREGISTRATION.json` + `.tsq`/`.tsr` · `BOUND4_FREEZE.json` · `BOUND4_DEV.json` ·
`BOUND4_RESULTS.json` (4,032 rows × 5 arms, group aggregates) · `run_bound4.py` ·
`verify_bound4_offline.py` + `VERIFY_LOG.txt` (**BOUND4 VERIFIED**, 4,032-row replay) ·
`MERKLE_MANIFEST.json` + internal Ed25519 signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.
Mechanism: `cain/meta_evo_v10/tiered_cover.py`.
