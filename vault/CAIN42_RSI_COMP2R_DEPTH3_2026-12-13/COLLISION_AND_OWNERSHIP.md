# Collision and ownership note

The directory `CAIN42_RSI_COMP2_DEPTH3_2026-12-13/` was used concurrently by two
sessions. To keep the evidence separate:

* **This study (COMP-2R)** keeps its own files: `COMP2_DEV.json`,
  `COMP2_PREREGISTRATION.*`, `COMP2_RESULTS.json`, `COMP2_REPORT.md`,
  `FROZEN_HELDOUT_MANIFEST.json`, `verify_comp2_offline.py`, `VERIFY_LOG.txt` and this
  note. Prereg SHA `c6c3849f71f9…`.
* The **concurrent study** (`comp2_composition_exposing.py`, prereg `ea12f76e…`) owns
  `COMP2_FORENSIC.*`, `COMP2_EVIDENCE_LEDGER.json`,
  `COMP2_PUBLIC_DISCLOSURE_DRAFT.md`, `PARALLEL_PRIORITIES_STATUS.md` and `REPRO_KIT/`.
  Those files were moved, unchanged, to
  `CAIN42_RSI_COMP2_COMPOSITION_EXPOSING_2026-12-13/`.

No file of the concurrent study was edited or deleted. The two studies use different
forward-selection rules and different dev/held-out salts; their numbers are not
interchangeable. This study's report and verifier cover only the files listed above.
