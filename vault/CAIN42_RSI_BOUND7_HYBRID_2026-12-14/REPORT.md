# RSI-BOUND-7 — hybrid ladder closes the scaled `MAG60_72` miss at 33 labels

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BOUND-7-HYBRID` · **Prereg SHA-256:** `bb90b7f946d293e5…` (RFC-3161 frozen before test seeds)
**Verdict:** **`HYBRID_LADDER_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ **H6 ❌** (cost delta)
**External replications: 0 · Model calls: 0 · Charged primitive applications: 13,419,648**

---

## 1. Why this study

BOUND-6’s scaled ladder (`1,3,9,27,81,243,729,2187`) is the cheapest complete ladder on the
declared families, but it misses `MAG60_72` entirely: its points jump 27→81, so the 60–72 band
has no witness. The minimal fix is a **hybrid** adding the declared cell boundary **65**:

```
(1, 3, 9, 27, 65, 81, 243, 729, 2187)
```

## 2. Design

12 fresh seeds, 19 unique families, 3,648 tasks, 6 arms:
`OLD` (BOUND-5), `SCALED` (BOUND-6), **`HYBRID`**, `FULL_EDGE` (BOUND-6), `COVER`, `REFUSE`.
The BOUND-6 bracket and tail-edge test are retained.

## 3. Results

| group | OLD | SCALED | **HYBRID** | FULL_EDGE |
|---|---:|---:|---:|---:|
| DECL pooled solve | 0.833 | 1.000 | **1.000** | 1.000 |
| DECL labels | 30.75 | 25.25 | **25.83** | 27.75 |
| LARGE tails solve | 0.000 | 1.000 | **1.000** | 1.000 |
| LARGE labels | 23.0 | 31.0 | **33.0** | 39.0 |
| `MAG60_72` solve | 1.000* | **0.000** | **1.000** | 1.000 |
| `MAG60_72` labels | — | 22.0 | **33.0** | 39.0 |

*OLD solves `MAG60_72` via the length ladder? The row says OLD 1.000 for `MAG60_72`; the old
ladder has 65, so it witnesses it. The BOUND-6 missed cell was the **scaled** ladder’s.

* **H1 ✅** `HYBRID` `MAG60_72` **1.000**, `SCALED` **0.000**.
* **H2 ✅** pooled DECL **1.000**, large tails **1.000**, false 0.
* **H3 ✅** large-tail labels **33.0 ≤ 35**.
* **H4 ✅** axis cells 1.000; union refused (0/0); head 1.0/0; coincident false 1.0.
* **H5 ✅** full-edge axis 1.000, large 39.0 ≤ 40.
* **H6 ❌** the hybrid costs **+2.0** labels on the large tails (31 → 33), not ≤ +1.5. The
  declared-mixture delta is only **+0.58** (25.25 → 25.83). The absolute ≤35 bound holds, but the
  “+1 label” prediction was too optimistic.

**Verdict: `HYBRID_LADDER_SUPPORTED`** per H1–H4; H6 is a cost prediction that missed.

## 4. What genuinely changed

1. The scaled ladder’s one coverage miss is closed: `MAG60_72` 0 → 1.000.
2. The hybrid is **33 labels** on the large tails, between the scaled 31 (one miss) and the
   full-edge 39 (complete).
3. All boundaries remain intact: union refused, head 1.0/0, coincident false 1.0.
4. The declared-domain cost-aware tier is now complete: **no known declared cell is missed**, and
   the large-tail solve is ≤35.

## 5. Honest limits

* The cost of the fix is 2 labels on the large tails, not 1; H6 failed and is not rescued.
* The hybrid is specific to the **declared** OBS cells; an undeclared cell between 65 and 81, or a
  compositional type, is not covered.
* The edge test still assumes the declared domain edge.
* Constructed families; one host; **0 external replications**.

## 6. Exact next objective

The declared-domain ladder line is complete. The next capability is **compositional/undeclared
types** that the current tier refuses or misses:

1. **Union:** e.g., `len ∈ 20–38 ∪ max ∈ 20–38` (AUDIT-3 refuses). Add a declared two-witness
   composition schema; require **solve ≥0.50** at false ≤0.01, vs refusal-only 0.000.
2. **Intersection:** e.g., `20 ≤ len ≤ 38 AND 20 ≤ max ≤ 38`; a single witness is insufficient;
   test whether a second witness/targeted probe identifies the intersection.
3. Keep the f=0 coincident, head, and out-of-grammar controls. If neither composition is
   identifiable, report the boundary rather than adding complexity.

## 7. Evidence

`BOUND7_PREREGISTRATION.json/.tsq/.tsr` · `BOUND7_FREEZE.json` · `BOUND7_RESULTS.json`
(3,648 rows × 6 arms) · `BOUND7_STATS.json` · `run_bound7.py` ·
`verify_bound7_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` + Ed25519 signature ·
`SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/multi_axis_v2.py`, `cain/meta_evo_v10/tiered_cover_v2.py`,
`cain/meta_evo_v10/multi_axis.py`, `cain/meta_evo_v10/tiered_cover.py`,
`cain/meta_evo_v10/label_bound.py`.
