# Namespace, concurrency and relocation disclosure

This directory was re-namespaced on 2026-12-12 after a filesystem collision with
other concurrently running research loops in the same repository.

## What happened

- At least three independent research loops were writing to
  `/root/cain-studio-platform` at the same time.
- Two of them independently chose the directory name
  `CAIN42_RSI_HO9_2026-12-12`; another chose `CAIN42_RSI_HO10_2026-12-12`.
- The fine-oracle study documented the collision in
  `CAIN42_RSI_HO9_2026-12-12/INTEGRITY_INCIDENT_HO9.json` (incident
  `INC-2026-12-12-HO9-COLLISION`). Its preregistration is preserved in git
  commit `d409ce2bb` with SHA-256
  `59580735c683aef704442e06abf4992e1210cd1c5df421d4f582f6ab54591a90`.
- This study's own preregistration was written to the same HO-9 path at
  07:23:51Z, after that incident, and therefore replaced the working-tree copy
  of the recovered fine-oracle preregistration. The git copy is intact. This
  is disclosed rather than concealed.
- To stop further collisions, this study's artifacts were moved to
  `CAIN42_RSI_HO12_IDENT_HO9_2026-12-12/` and
  `CAIN42_RSI_HO12_IDENT_HO10_2026-12-12/`. All file bytes, preregistration
  hashes, and RFC 3161 tokens are unchanged by the move.

## Frozen study labels

The scientific labels inside the preregistrations remain
`RSI-HO-9-SUBSTRATE-IDENTIFIABILITY` and
`RSI-HO-10-CORRECTED-CONFIRMATION`. They are not renamed, because renaming
would alter timestamped bytes. `HO12` is only the filesystem namespace.

## Re-execution

`reproduce_ho9.py` / `reproduce_ho10.py` run the frozen study into a
`reproduced/` subdirectory without overwriting the canonical evidence. The
original module `OUT` constants still point at the historical paths; the
wrappers patch them at runtime. The frozen code hash check remains in force.

## Foreign files

Files with the `STRUCTURAL_FLOOR_*` prefix and the `INTEGRITY_INCIDENT_HO9.json`
/ `RSI_HO9_FINE_ORACLE_REPORT.md` / `verify_ho9_fine.py` names belong to other
loops. They were not modified or deleted. They are excluded from this study's
seal.
