# PGI-4R — independent threshold-DSL replication of PGI-4

**This directory is not the canonical PGI-4.**

The canonical PGI-4 (`RSI-PGI-4-LONG-BAND`, hybrid construction, verdict
`RULE_DISCOVERS_BAND`) was sealed by a concurrent session at commit `e49aecf21` and is
restored in `CAIN42_RSI_PGI4_LONG_BAND_2026-12-13/`.

This directory is an **independent replication with a different construction**: a
160-program threshold DSL in which every wrong program is the identity on all short and mid
inputs and differs only above length 16/48–80. It was frozen at 2026-12-13T12:26Z, before
the directory collision was detected; its internal `study_id` is therefore
`RSI-PGI-4-LONG-BAND`. The directory is marked **4R** to avoid claiming the canonical
study. The question tested is the same: does the frozen PGI-3 harvest-length rule move to
the long band?

Result (480 fresh tasks; details in `RSI_PGI4_REPORT.md`):

* induced prior mean length **60.0** (imported family-C prior 14.1);
* LEN rejection **0.9741** vs MID 0.000, IMPORT_C 0.804, RAND 0.917, LONG 0.969;
* all preregistered gates pass; verdict `LONG_BAND_INDUCED`;
* zero-CAIN verifier PASS; Merkle seal regenerated for this directory.

This is a replication by construction, not a second claim on the same evidence. The
canonical study's files are not modified by this note.
