# RSI-PACKAGE-1 — package-level prereg audit detects 3/3 historical invalid attempts, with a provenance/scope boundary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-PACKAGE-1-PREREG-AUDIT` · **Prereg SHA-256:** `…` (RFC-3161 frozen before the package scan)
**Verdict:** **`PACKAGE_AUDIT_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ (scope report)
**External replications: 0 · Model calls: 0 · Packages audited: 10**

---

## 1. Why this study

The code-level preflight gate (RSI-PREFLIGHT-1) catches code defects, but two historical
invalidations were **package/metric** defects: POL-1 attempt 1 declared a test-A detection floor
that was impossible given 40 % no-error mass, and OBS-1/AUDIT-1 attempt 1 left stale code hashes
after their modules were fixed. Can a package-level audit of the preserved preregistrations detect
the historical invalid attempts without false-alarming on sealed valid packages?

## 2. Mechanism

`cain/meta_evo_v10/package_audit.py` checks a preregistration package for:

| check | meaning |
|---|---|
| `CODE_HASH_MISMATCH` | the prereg’s code hash differs from the current module (stale/fixed) |
| `SEED_OVERLAP` | test and dev seed sets intersect |
| `IMPOSSIBLE_FLOOR` | a full-mixture detection floor exceeds `1 − no-error mass` |
| `NO_NEGATIVE_CONTROL` | no coincident/head control is mentioned |

The audit is deterministic and reads only the preserved package files.

## 3. Design

* **Historical invalid (3):** OBS-1 attempt 1, POL-1 attempt 1, AUDIT-1 attempt 1.
* **Valid task packages (6):** OBS-1 a2, POL-1 a2, AUDIT-1 a2, AUDIT-2, BOUND-1, AUDIT-3.
* **Valid other (1):** PREFLIGHT-1 (non-task mutation benchmark).
* Primary: 3/3 historical detected with the expected finding; 0 semantic false alarms on the 6
  valid task packages; the valid a2 counterparts clean.

## 4. Results

| package | finding | interpretation |
|---|---|---|
| `OBS1_ATT1` | `CODE_HASH_MISMATCH:observability_limit.py` | the RNG bug was fixed in the module; the prereg hash is stale |
| `POL1_ATT1` | `IMPOSSIBLE_FLOOR:H2:0.85>0.6` | test-A detection floor 0.85 with 40 % no-error; true semantic detection |
| `AUDIT1_ATT1` | `CODE_HASH_MISMATCH:ontology_audit.py` | the state-width bug was fixed; the prereg hash is stale |
| `OBS1_ATT2` | — | clean |
| `POL1_ATT2` | — | clean (endpoint is now divergent-conditional) |
| `AUDIT1_ATT2` | — | clean |
| `AUDIT2` | — | clean |
| `BOUND1` | `CODE_HASH_MISMATCH:label_bound.py` | **module drift**, not invalidity: BOUND-2 extended the module |
| `AUDIT3` | — | clean |
| `PREFLIGHT1` | `NO_NEGATIVE_CONTROL` | **not applicable**: non-task mutation benchmark |

* **H1 ✅** 3/3 historical invalid packages flagged with the expected finding.
* **H2 ✅** 0/6 semantic false alarms on valid task packages.
* **H3 ✅** OBS-1 a2, POL-1 a2 and AUDIT-1 a2 are clean.
* **H4 ✅** the two context findings are reported and explained.

**Verdict: `PACKAGE_AUDIT_SUPPORTED`**, scoped as above.

## 5. What genuinely changed

1. The **impossible-floor** check is a real semantic detector: it catches the POL-1 attempt-1
   metric flaw directly from the preregistration, without running the code.
2. The **code-hash drift** check identifies the two historical code-bug packages after the fact,
   but it is a **provenance** signal, not a validity verdict.
3. The raw specificity is not perfect: BOUND-1 is valid but drifts because a later study extended
   the module; PREFLIGHT-1 is valid but lacks a task negative control. The scoped semantic
   specificity is **6/6**; the raw finding rate on valid packages is **2/7**.
4. The audit needs **scoping and a package-internal hash source**, not a threshold change.

## 6. Honest limits

* The historical code bugs were fixed in place; the original buggy code is not preserved. The
  `CODE_HASH_MISMATCH` detections are therefore **post-hoc drift signals**, not live preflight
  detections of the original bug.
* The POL-1 floor check is textual/heuristic (`test-A detection >= X`, mixture weights); a
  differently worded prereg could evade it.
* The negative-control check is context-dependent; it is not applicable to non-task studies.
* Six valid task packages; one host; **0 external replications**.

## 7. Exact next objective

Build the **two-layer gate** and integrate it before freezing:

1. **Package-internal hash check:** compare the prereg code hash to the package’s sealed
   `PUBLICATION_LOG.code_hashes`, not the evolving current module. This distinguishes “invalidated
   at the time” from “module extended later” (BOUND-1).
2. **Scope the negative-control check** to task studies, or require an explicit
   `negative_control` field; non-task studies are exempt.
3. **Combine** the package audit with the code preflight (RSI-PREFLIGHT-1); a study is blocked if
   either layer fails.
4. Primary: 3/3 historical invalid packages flagged, 0/7 raw false alarms on the valid packages,
   and the gate blocks a newly injected package-level defect before freeze.

This is a verification-infrastructure cycle, not another task study; it directly targets the
invalidation modes that cost four confirmatory attempts.

## 8. Evidence

`PACKAGE1_PREREGISTRATION.json/.tsq/.tsr` · `PACKAGE1_RESULTS.json` · `PACKAGE1_STATS.json` ·
`run_package1.py` · `verify_package1_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` +
Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/package_audit.py`.
