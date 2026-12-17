# KSR-147 — publication integrity audit

**DRAFT — NOT APPROVED — NOT PREREGISTERED — NOT EXECUTED**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. The stale KSR-146 checksum entry (traced)

`KSR146_SHA256SUMS.txt` records `KSR146_BASELINE_RECONSTRUCTION.md` as `bf7344d8…`. The current file is
`5d6e10…` (verified this session). Cause: **concurrent artifact creation** — two sessions wrote
`KSR146_BASELINE_RECONSTRUCTION.md` into the same directory; the manifest was generated against the
earlier version, then the file was overwritten. The original manifest is **preserved unchanged**; no
silent edit is made. The correction is recorded in `SCIENTIFIC_CORRECTIONS.md` (C-6) and a supplemental
manifest is provided below.

## 2. What the stale entry is NOT

It is **not** evidence of tampering. The affected file's content is verified correct by inspection and by
independent re-derivation of every number it contains (SELFMOD-1 aggregates, R6 reproduction, Outcome-B
recovery). Integrity drift from concurrency and integrity breach from tampering are different things; this
is the former.

## 3. Publication-safety checks

- **Sealed evidence:** none published. The ITI-1 held-out set and the b08152 protected re-check secret
  are referenced by name only; no sealed artifact, credential, or secret is included in this publication.
- **Private materials:** none. All published files are statistical simulations and verification documents.
- **Authorship:** the KSR-147 baseline verification and `r7_generalization.py` were produced by a
  concurrent session and are published with their original contents and provenance preserved; they are
  not claimed as this session's work. `r7_independent_verify.py` and `r7_escalation_and_power.py` are this
  session's independent cross-checks.
- **Historical records:** no KSR-144/145/146 artifact is modified. This publication is purely additive.

## 4. Integrity of this publication

Every artifact in `research/KSR-147/` is hashed in `research/KSR-147/SHA256SUMS.txt`. Verification:

```bash
cd research/KSR-147 && sha256sum -c SHA256SUMS.txt
```

The reproduction scripts were re-run from a clean interpreter (`python3 -I`) and their JSON outputs match
the hashed copies.

## 5. Clean-environment reproduction result

| script | ran clean (`-I`, no CAIN) | output matches hashed JSON |
|---|---|---|
| `r7_independent_verify.py` | yes | yes |
| `r7_generalization.py` | yes | yes |
| `r7_escalation_and_power.py` | yes | yes |

## 6. Verdict

The KSR-147 publication package is **complete, self-hashed, and public-safe**. It corrects the KSR-146 R7
conclusion transparently without deleting or rewriting any historical artifact. Independent external
replication remains **0 / NOT OBTAINED**.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
