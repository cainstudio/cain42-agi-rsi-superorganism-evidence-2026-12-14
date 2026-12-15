# RSI-GATE-2 — key-agnostic two-layer gate closes the GATE-1 floor miss

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-GATE-2-KEYAGNOSTIC` · **Prereg SHA-256:** `…` (RFC-3161 frozen before the package/injection scan)
**Verdict:** **`TWO_LAYER_GATE_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications: 0 · Model calls: 0**

---

## 1. Why this study

GATE-1 was `PARTIAL`: the two-layer gate fixed PACKAGE-1’s provenance/context false positives, but
its semantic floor check was key-dependent. It only inspected `test_A`; POL-1 attempt 2 renamed the
full mixture to **`cost_A`**, so an injected floor defect passed. This cycle makes the full-mixture
detector **name-independent** and re-tests with a fresh injected set.

## 2. Mechanism

`cain/meta_evo_v10/package_audit_v3.py`:

* A **full mixture** is any mixture dict whose `coincident`/`head` weights are **numeric** — the key
  name is irrelevant. The maximum full-mixture detection is `1 − max(no_error_mass)`.
* A hypothesis claiming `test-A detection >= X` without the word `divergent`/`conditional` is
  impossible if `X > 1 − max(no_error_mass)`.
* Additional checks: sealed-log hash consistency, unsealed provenance, seed overlap, **duplicate
  seeds**, and a task-scoped negative control.
* The code layer is the PREFLIGHT-1 mutation auditor; the combined gate blocks if either layer
  finds anything.

## 3. Experiment

* 3 historical invalid packages; 7 sealed valid packages.
* 6 injected variants from POL-1 attempt 2: clean, **floor** (renamed `cost_A`), stale hash,
  no log, seed overlap, duplicate seeds.
* 4 historical code mutations + clean reference; combined gate on 9 defect pairs.

## 4. Results

**H1 ✅ Historical invalid (3/3):**

| package | findings |
|---|---|
| `OBS1_ATT1` | `NO_PUBLICATION_LOG`, `CODE_HASH_DRIFT:observability_limit.py` |
| `POL1_ATT1` | `NO_PUBLICATION_LOG`, `IMPOSSIBLE_FLOOR:H2:0.85>0.6` |
| `AUDIT1_ATT1` | `NO_PUBLICATION_LOG`, `CODE_HASH_DRIFT:ontology_audit.py` |

**H2 ✅ Valid (0/7):** no findings on OBS-1 a2, POL-1 a2, AUDIT-1 a2, AUDIT-2, BOUND-1,
AUDIT-3, PREFLIGHT-1.

**H3 ✅ Injected (5/5):**

| variant | finding |
|---|---|
| `floor` (`cost_A`, 0.95 > 0.6) | `IMPOSSIBLE_FLOOR:H2:0.95>0.6` |
| `stale_hash` | `PREREG_LOG_HASH_MISMATCH:probe_policy.py` |
| `no_log` | `NO_PUBLICATION_LOG` |
| `seed_overlap` | `SEED_OVERLAP` |
| `duplicate_seeds` | `DUPLICATE_SEEDS` |
| clean | PASS |

**H4 ✅ Code layer (4/4):** RNG, state width, metric denominator, arm key all blocked; clean
reference passes.

**H5 ✅ Combined:** 9/9 defect pairs blocked; clean package + clean code PASS.

**Verdict: `TWO_LAYER_GATE_SUPPORTED`.**

## 5. What genuinely changed

1. The **key-agnostic** full-mixture detector closes GATE-1’s documented failure: the renamed
   `cost_A` floor is caught.
2. The sealed-log provenance check plus the task-scoped negative control keep **0/7** false alarms
   on valid packages.
3. The code layer and package layer are independent and both block; the combined gate passes only
   clean package + clean code.
4. This is a **research-integrity capability**, not a task capability; it does not change the
   scientific status.

## 6. Honest limits

* All six injected variants are derived from **one base package** (POL-1 attempt 2); the injection
  set is not structurally diverse. The generic detector is tested on one package structure.
* The floor check is still textual/heuristic; a differently worded hypothesis could evade it.
* The historical code bugs were fixed in place; the two drift signals are post-hoc provenance, not
  live bug detections.
* Seven valid packages; one host; **0 external replications**.

## 7. Exact next objective

Test the key-agnostic gate on **structurally different packages** and integrate it before freeze:

1. Inject the five defect types into **three different base packages** (BOUND-1, AUDIT-2,
   OBS-1 a2), not just POL-1 a2: 3 bases × 5 defects = 15 injected variants.
2. Primary: **15/15 injected blocked, 3/3 historical, 0/10 valid false alarms**.
3. Add a **gate-before-freeze** step: every new prereg runs both layers before the RFC-3161 stamp;
   a failed gate blocks the run.
4. Then apply the workflow prospectively to the next study, recording the gate output in its
   prereg.

This is the last verification-infrastructure step before returning to task-domain evolution.

## 8. Evidence

`GATE2_PREREGISTRATION.json/.tsq/.tsr` · `GATE2_RESULTS.json` · `GATE2_STATS.json` ·
`run_gate2.py` · `verify_gate2_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` +
Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/package_audit_v3.py`, `cain/meta_evo_v10/preflight_audit.py`,
`cain/meta_evo_v10/preflight_mutants.py`, `cain/meta_evo_v10/preflight_reference.py`.
