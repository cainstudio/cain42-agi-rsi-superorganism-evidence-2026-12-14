# RSI-GATE-1 — two-layer gate: provenance and code layers pass; the semantic floor check is key-dependent

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-GATE-1-TWO-LAYER` · **Prereg SHA-256:** `…` (RFC-3161 frozen before the package/injection scan)
**Verdict:** **`PARTIAL`** — H1 ✅ H2 ✅ H3 ❌ H4 ✅ H5 ❌
**External replications: 0 · Model calls: 0**

---

## 1. Why this study

PACKAGE-1 left two false positives (BOUND-1 module drift; PREFLIGHT-1’s non-task negative
control) and a provenance ambiguity: a prereg code hash can differ from the current module
because the package was invalidated **or** because a later study extended the module. This cycle
tests a two-layer gate:

* **Package layer:** use the package’s sealed `PUBLICATION_LOG.code_hashes`, flag unsealed packages,
  scope the negative-control check to task studies, and keep the impossible-floor/seed checks.
* **Code layer:** the PREFLIGHT-1 mutation auditor.
* **Combined gate:** BLOCK if either layer finds anything.

## 2. Results

### 2.1 Historical invalid — H1 ✅

| package | findings |
|---|---|
| `OBS1_ATT1` | `NO_PUBLICATION_LOG`, `CODE_HASH_DRIFT:observability_limit.py` |
| `POL1_ATT1` | `NO_PUBLICATION_LOG`, `IMPOSSIBLE_FLOOR:H2:0.85>0.6` |
| `AUDIT1_ATT1` | `NO_PUBLICATION_LOG`, `CODE_HASH_DRIFT:ontology_audit.py` |

All three historical invalid packages are flagged. The sealed-log check removes the BOUND-1
false positive; the scoped negative-control check removes the PREFLIGHT-1 false positive.

### 2.2 Valid packages — H2 ✅

0/7 findings on `OBS1_ATT2`, `POL1_ATT2`, `AUDIT1_ATT2`, `AUDIT2`, `BOUND1`, `AUDIT3`,
`PREFLIGHT1`. PACKAGE-1’s 2/7 raw false alarms are gone.

### 2.3 Injected package defects — H3 ❌

| injected variant | findings | blocked? |
|---|---|---:|
| clean | — | PASS |
| `stale_hash` | `PREREG_LOG_HASH_MISMATCH:probe_policy.py` | ✅ |
| `no_log` | `NO_PUBLICATION_LOG` | ✅ |
| `seed_overlap` | `SEED_OVERLAP` | ✅ |
| **`floor`** | **—** | **❌ MISSED** |

The `floor` variant changes POL-1 attempt 2’s H2 to `test-A detection >= 0.95` (full mixture,
40 % no-error, maximum 0.60). It should be blocked. It is not, because the floor check only
inspects mixture keys `test_A` / `test-A` / `A`; attempt 2 renamed the full mixture to **`cost_A`**
(and uses `div_A` for the conditional mixture). The check is **key-dependent**.

The historical `POL1_ATT1` was caught because attempt 1 used `test_A`. The semantic layer has a
real renaming-coverage gap.

### 2.4 Code layer — H4 ✅

All four design mutations (`RNG_INDEPENDENCE`, `STATE_WIDTH`, `METRIC_DENOMINATOR`, `ARM_KEY`)
are blocked; the clean reference passes.

### 2.5 Combined gate — H5 ❌

7/8 defect pairs are blocked; the `floor` pair passes because the package layer misses it. The
clean package + clean code passes correctly.

## 3. What genuinely changed

1. **Provenance is fixed.** The sealed publication log removes the BOUND-1 drift false positive;
   unsealed packages are flagged directly.
2. **The context check is fixed.** PREFLIGHT-1 is exempt as a non-task study.
3. **The semantic floor layer is not robust.** It assumes the historical mixture key name;
   renaming the key defeats it. This is a genuine coverage failure, not a hypothesis error.

## 4. Honest limits

The injected defect is derived from a real package and a real renaming; the floor check is
textual and key-based. The historical code bugs were fixed in place, so the two drift signals are
post-hoc provenance, not live bug detections. Seven valid packages; one host; **0 external
replications**. The study does **not** validate the two-layer gate as complete.

## 5. Exact next objective

Make the floor check **key-agnostic** and re-test:

1. Inspect every mixture dict; identify the **full-mixture** one by the presence of
   `coincident`/`head` (or require an explicit `primary_mixture`/`denominator` field). Do not
   depend on the key name.
2. Parse the hypothesis floor; if the text lacks `divergent`/`conditional`, compare it to
   `1 − no_error_mass` of the full mixture.
3. Re-run on the three historical invalid packages, seven valid packages, and a **fresh** injected
   defect set (floor, stale hash, no log, seed overlap, wrong denominator). Primary: 5/5 injected
   defects blocked, 3/3 historical flagged, 0/7 valid false alarms.
4. Only then integrate the two-layer gate into the prereg workflow.

## 6. Evidence

`GATE1_PREREGISTRATION.json/.tsq/.tsr` · `GATE1_RESULTS.json` · `GATE1_STATS.json` ·
`run_gate1.py` · `verify_gate1_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` +
Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/package_audit_v2.py`, `cain/meta_evo_v10/preflight_audit.py`,
`cain/meta_evo_v10/preflight_mutants.py`, `cain/meta_evo_v10/preflight_reference.py`.
