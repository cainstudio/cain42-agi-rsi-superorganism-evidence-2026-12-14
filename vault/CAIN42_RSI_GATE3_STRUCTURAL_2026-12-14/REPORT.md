# RSI-GATE-3 — structural diversity: the two-layer gate generalizes across three package schemas

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-GATE-3-STRUCTURAL` · **Prereg SHA-256:** `…` (RFC-3161 frozen before the injection scan)
**Verdict:** **`GATE_STRUCTURAL_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅
**External replications: 0 · Model calls: 0**

---

## 1. Why this study

GATE-2 validated the key-agnostic gate on one base package (POL-1 attempt 2). The remaining
question was structural: does the gate generalize across different preregistrations — an ontology
study (BOUND-1), a two-region audit (AUDIT-2), and a task-family study (OBS-1 a2)?

## 2. Design

* **Three bases:** BOUND-1, AUDIT-2, OBS-1 a2 (sealed prereg + publication log).
* **Five injected defects per base:** impossible floor (full mixture, 0.95 > 0.6), stale prereg
  hash, missing publication log, dev/test seed overlap, duplicate test seeds.
* **15 injected variants; 3 clean copies.**
* **Historical invalid (3):** OBS-1 a1, POL-1 a1, AUDIT-1 a1.
* **Valid (7):** the sealed packages from GATE-2; plus the 3 clean base copies = 10 valid checks.
* **Code layer:** 4 design mutations + clean reference.
* Combined gate blocks if either layer finds anything.

## 3. Results

**Historical — H1 ✅ (3/3):** all three flagged (`NO_PUBLICATION_LOG`; POL-1 also impossible floor;
OBS-1/AUDIT-1 also code drift).

**Valid — H2 ✅ (0/10):** 0 findings on the 7 sealed packages and the 3 clean base copies.

**Injected — H3 ✅ (15/15):**

| base | floor | stale hash | no log | seed overlap | duplicate seeds |
|---|---:|---:|---:|---:|---:|
| BOUND-1 | ✅ | ✅ | ✅ | ✅ | ✅ |
| AUDIT-2 | ✅ | ✅ | ✅ | ✅ | ✅ |
| OBS-1 a2 | ✅ | ✅ | ✅ | ✅ | ✅ |

Clean copies: 3/3 PASS.

**Code — H4 ✅:** 4/4 design mutations blocked; clean reference passes.

**Combined — H5 ✅:** 19/19 defect pairs blocked; clean package + clean code PASS.

**Verdict: `GATE_STRUCTURAL_SUPPORTED`.**

## 4. What genuinely changed

1. The key-agnostic floor detector works across **three different package schemas**, not just the
   POL-1 package.
2. The provenance and semantic checks remain clean on all 10 valid checks (0 false alarms).
3. The code and package layers are independent; the combined gate blocks every injected defect and
   passes only clean package + clean code.
4. The verification line is now ready for **gate-before-freeze** integration.

## 5. Honest limits

* The floor defect is a synthetic addition to bases that did not originally declare a full mixture;
  the stale/no-log/seed defects are generic package defects.
* The five defect **types** are the same across bases; structural diversity is in the package
  schemas, not in the defect grammar.
* The historical code bugs were fixed in place; the drift signals are post-hoc provenance.
* The floor check remains textual/heuristic; semantic errors outside the five types are not caught.
* Ten valid checks; one host; **0 external replications**.

## 6. Exact next objective

Integrate the validated gate into the research workflow and return to task-domain evolution:

1. **Gate-before-freeze:** every new prereg runs the package + code layers before the RFC-3161
   stamp. A failure blocks the run; the gate output is stored in the prereg.
2. **Prospective test:** apply the workflow to the next study, with one injected defect and one
   clean control; require BLOCK/PASS and the output in the sealed record.
3. **Return to task-domain:** the next capability cycle should target the BOUND-5 pooled 0.833
   tail gap or an uncontested audit/schema direction, using the gate prospectively.

This completes the verification-infrastructure line; further gate variants would be polishing
unless a new defect type appears.

## 7. Evidence

`GATE3_PREREGISTRATION.json/.tsq/.tsr` · `GATE3_RESULTS.json` · `GATE3_STATS.json` ·
`run_gate3.py` · `verify_gate3_offline.py` + `VERIFY_LOG.txt` · `MERKLE_MANIFEST.json` +
Ed25519 signature · `SHA256SUMS.txt`.
Code: `cain/meta_evo_v10/package_audit_v3.py`, `cain/meta_evo_v10/preflight_audit.py`,
`cain/meta_evo_v10/preflight_mutants.py`, `cain/meta_evo_v10/preflight_reference.py`.
