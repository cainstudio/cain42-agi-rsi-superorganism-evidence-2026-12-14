# RSI-BOUND-3 — no-error certification costs four labels under the declared ontology

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-BOUND-3-NO-ERROR-CERTIFICATION-BOUND`
**Prereg SHA-256:** `109bdb7396941e9f327b0d26…` (RFC-3161 frozen before the computation) · **Kind:** deterministic exact set cover, no seeds
**Verdict:** **`NO_ERROR_CERTIFICATION_BOUND_ESTABLISHED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications: 0 · Model calls: 0 · Labels: 0 (deterministic combinatorial computation)**

---

## 1. Why this study

BOUND-2 added a stop option to the exact belief-state cover and closed the no-error label gap
(mixture B: 2.000 labels vs DP4B 2.867, detection 1.000). But its H7 target failed: the stop rate
on head-only and coincident tasks was **0.00**, and head tasks still used **4.0 labels**. Was that
a policy flaw, or the information-theoretic price of certifying no-error?

## 2. Mechanism

A probe sequence certifies no-error iff it returns no detection **and** its union of hit patterns
covers every nonempty declared divergence candidate. Otherwise a nonempty candidate could be the
truth and would have been missed. The minimum number of probe patterns whose union covers all
nonempty candidates is therefore the exact no-error certification number **κ**.

The computation is deterministic and exhaustive over the 32 unique hit patterns of the frozen
OBS-1 ontology (14 families; 12 nonempty).

## 3. Result

| quantity | value |
|---|---:|
| declared families | 14 |
| nonempty candidates | 12 |
| unique hit patterns | 32 |
| minimum cover of size 1 | **none** |
| minimum cover of size 2 | **none** |
| minimum cover of size 3 | **none** |
| minimum cover of size 4 | **yes** |
| **κ** | **4** |

A minimal 4-pattern cover:

| pattern | hits |
|---|---|
| `0b111111111` | all 9 tails (`TAIL_LEN_*`, `TAIL_MAG_*`) |
| `0b1000000000` | `BAND_LEN_40_56` |
| `0b10000000011` | `TAIL_LEN_40`, `TAIL_LEN_64`, `BAND_LEN_80_96` |
| `0b100000000111` | `TAIL_LEN_40`, `TAIL_LEN_64`, `TAIL_LEN_96`, `BAND_LEN_110_124` |

- **H1 ✅** κ = 4.
- **H2 ✅** no cover of size 1, 2 or 3 exists (exhaustive).
- **H3 ✅** a 4-pattern cover exists and its union is the full nonempty set.
- **H4 ✅** BOUND-2’s sealed head-only `STOP_B` result is **4.0 labels, stop rate 0.00,
  false 0.000, solve 1.000** — exactly the bound.
- **H5 ✅** the BOUND-2 H7 target (stop rate ≥ 0.50 on head-only at <4 labels) is **unattainable**
  under the declared ontology. The 4-label cost is not a policy flaw.

## 4. What changed

1. **The no-error lower bound is exact:** κ = 4. No observable policy can certify a head-only
   task in fewer than four probes under this ontology.
2. **BOUND-2’s H7 failure is explained, not excused:** the stop action improves the plan on
   divergent tasks, but head certification is information-limited to 4 labels.
3. **The label gain is allocation, not early stopping** — now a proved attribution.
4. **The next object is a head-specific observable signal or cost-aware synthesis**, not another
   stop-rule sweep. The concurrent AUDIT-2 already solves undeclared bands at ~17 labels; a
   cost-aware tier could use the 4-label cover first and the ~17-label synthesis only when the
   cover does not detect.

## 5. Honest limits

- The bound is relative to the declared OBS-1 ontology and its 32 unique hit patterns. A richer
  ontology (a universal probe hitting all candidates in one label) would lower κ; none is
  declared here.
- The computation is deterministic and exhaustive; no fresh seeds apply. Replay determinism and
  sealing are not scientific truth.
- One host, one team, **0 external replications**.

## 6. Architecture update and next objective

The cover is optimal for the declared ontology: 4 labels certify no-error; declared tails detect
in 1, bands in 2–3. The architecture should not chase a lower head label count without changing
the observable set.

**RSI-BOUND-4 — cost-aware tiered solving.** Use the 4-label exact cover for declared families;
if no detection, invoke AUDIT-2’s witness-band synthesis (~17 labels) for undeclared bands; commit
the synthesized program when confirmed, abstain on coincident. Primary: held-out band solve ≥0.90
at false ≤0.05, declared detection unchanged (1.000), head false ≤0.01, coincident unchanged, and
mixture-B labels ≤ cover + synthesis cost only when the band is present. This combines the
label-optimal cover with the newly demonstrated solver instead of relaxing the no-error bound.

## 7. Evidence

`BOUND3_PREREGISTRATION.json` + `.tsq`/`.tsr` · `BOUND3_FREEZE.json` · `BOUND3_RESULTS.json`
(exact cover, checks, BOUND-2 consistency) · `bound3_cover.py` · `verify_bound3_offline.py` +
`VERIFY_LOG.txt` (**BOUND3 VERIFIED**, independent set-cover recomputation) ·
`MERKLE_MANIFEST.json` + internal Ed25519 signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.
